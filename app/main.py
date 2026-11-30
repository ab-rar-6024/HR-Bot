import hashlib
import io
import logging
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import httpx
from fastapi import BackgroundTasks, Depends, FastAPI, File, Form, Header, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response as RawResponse

from . import config
from .db import connect, dumps, init_db
from .evidence import vault
from .fieldproof import exif_check, pdf_audit, phash
from .gate import model, verdict
from .meet.pages import STYLE as GLASS_STYLE, render_sidebar
from .meet.routes import router as meet_router
from .review.ui import PAGE

log = logging.getLogger("verifyops")
MAX_BYTES = 15 * 1024 * 1024
WEBHOOK_ALLOW = {h.strip() for h in os.getenv("VERIFYOPS_WEBHOOK_HOSTS", "").split(",") if h.strip()}

app = FastAPI(title="ProofyX VerifyOps", version="0.1.0")
app.include_router(meet_router)

# Modern SVG shield favicon
_FAVICON_SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <path fill="#2E4156" stroke="#C0C8CA" stroke-width="6" stroke-linejoin="round" d="M50 10L16 24V48C16 70 30.5 87.5 50 94C69.5 87.5 84 70 84 48V24L50 10Z"/>
  <path fill="none" stroke="#D4D8DD" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" d="M35 50L45 60L66 39"/>
</svg>"""

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return RawResponse(content=_FAVICON_SVG, media_type="image/svg+xml")


_LOGIN_BG_SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1A2D42"/>
      <stop offset="50%" stop-color="#243548"/>
      <stop offset="100%" stop-color="#1A2D42"/>
    </linearGradient>
  </defs>
  <rect width="1600" height="900" fill="url(#g)"/>
  <g stroke="#C0C8CA" stroke-opacity="0.14" stroke-width="1.5" fill="none">
    <path d="M0 700 Q 400 550 800 680 T 1600 620"/>
    <path d="M0 760 Q 450 610 850 730 T 1600 690"/>
    <path d="M0 200 Q 500 320 900 180 T 1600 260"/>
    <line x1="180" y1="120" x2="360" y2="240"/>
    <line x1="360" y1="240" x2="220" y2="410"/>
    <line x1="1420" y1="180" x2="1240" y2="320"/>
    <line x1="1240" y1="320" x2="1380" y2="520"/>
  </g>
  <g fill="#ffffff" fill-opacity="0.25">
    <circle cx="180" cy="120" r="4"/>
    <circle cx="360" cy="240" r="5"/>
    <circle cx="220" cy="410" r="3"/>
    <circle cx="1420" cy="180" r="4"/>
    <circle cx="1240" cy="320" r="5"/>
    <circle cx="1380" cy="520" r="3"/>
  </g>
</svg>"""


@app.get("/login-bg.jpg", include_in_schema=False)
def login_bg():
    return RawResponse(content=_LOGIN_BG_SVG, media_type="image/svg+xml")


@app.get("/hero-img.jpg", include_in_schema=False)
def hero_img():
    import base64
    from .meet.assets import HERO_IMG_B64
    return RawResponse(content=base64.b64decode(HERO_IMG_B64), media_type="image/jpeg")


@app.get("/about-img.jpg", include_in_schema=False)
def about_img():
    import base64
    from .meet.assets import ABOUT_IMG_B64
    return RawResponse(content=base64.b64decode(ABOUT_IMG_B64), media_type="image/jpeg")


_tunnel_proc = None


def _load_dotenv():
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.is_file():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _start_tunnel():
    global _tunnel_proc
    if os.getenv("VERIFYOPS_NO_TUNNEL") or _tunnel_proc is not None:
        return
    cf = shutil.which("cloudflared") or r"C:\Program Files (x86)\cloudflared\cloudflared.exe"
    if not Path(cf).is_file():
        return
    _tunnel_proc = subprocess.Popen(
        [cf, "tunnel", "--url", "http://localhost:8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    def _watch():
        found = False
        for line in _tunnel_proc.stdout:
            if not found:
                m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
                if m:
                    found = True
                    url = m.group(0)
                    os.environ["VERIFYOPS_PUBLIC_URL"] = url
                    print(f"\n[ProofyX] Public HTTPS URL: {url}\n", flush=True)

    threading.Thread(target=_watch, daemon=True).start()


@app.on_event("startup")
def _startup():
    if "pytest" not in sys.modules:
        _load_dotenv()
        _start_tunnel()
    init_db()
    vault.public_key_pem()  # create signing key on first boot


@app.on_event("shutdown")
def _shutdown():
    global _tunnel_proc
    if _tunnel_proc is not None:
        _tunnel_proc.terminate()
        _tunnel_proc = None


def auth(x_api_key: str = Header(default="")):
    if not any(secrets.compare_digest(x_api_key, k) for k in config.API_KEYS):
        raise HTTPException(401, "Invalid or missing X-API-Key")


def _sniff(data: bytes) -> str:
    if data[:5] == b"%PDF-":
        return "pdf"
    if data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n" or data[:4] == b"RIFF" or data[:2] == b"BM":
        return "image"
    raise HTTPException(415, "Unsupported file type (JPEG, PNG, WEBP, BMP, PDF only)")


def _fire_webhook(url: str, body: dict):
    try:
        httpx.post(url, json=body, timeout=10)
    except Exception as e:
        log.warning("webhook to %s failed: %s", url, e)


@app.get("/health")
def health():
    return {"status": "ok", "ml_model_loaded": model.detector.available, "models": model.detector.loaded()}


@app.post("/api/v1/verify", dependencies=[Depends(auth)])
def verify(
    bg: BackgroundTasks,
    file: UploadFile = File(...),
    entity_id: str | None = Form(None, description="Vehicle / invoice / employee id this file supports"),
    dealer_id: str | None = Form(None),
    activation_time: str | None = Form(None, description="ISO-8601 time of IoT device activation ping"),
    activation_lat: float | None = Form(None),
    activation_lon: float | None = Form(None),
    webhook_url: str | None = Form(None),
    issue_certificate: bool = Form(True),
    image_type: str = Form("auto", description="auto | photo | face | document"),
):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File exceeds 15 MB")
    if not data:
        raise HTTPException(400, "Empty file")
    kind = _sniff(data)
    vid = str(uuid.uuid4())
    sha = hashlib.sha256(data).hexdigest()
    flags: list[dict] = []
    analysis: dict = {"kind": kind}
    heat_path = None
    fake_prob = ela_score = None

    # Exact-bytes replay is the cheapest duplicate check and works for PDFs too.
    with connect() as c:
        same = c.execute("SELECT id, created_utc FROM verifications WHERE sha256=? LIMIT 1", (sha,)).fetchone()
    if same:
        flags.append({"code": "DUPLICATE_FILE", "severity": "high",
                      "detail": f"Byte-identical file already verified ({same['id']} at {same['created_utc']})."})

    if kind == "image":
        try:
            ph, dh = phash.hashes(data)
        except Exception as e:
            raise HTTPException(422, f"Cannot decode image: {e}")
        dups = phash.find_duplicates(ph, dh, exclude_id=vid)
        if dups:
            analysis["duplicate_matches"] = dups
            flags.append({"code": "DUPLICATE_IMAGE", "severity": "high",
                          "detail": f"Visually matches {len(dups)} earlier submission(s); closest was for entity "
                                    f"{dups[0]['entity_id']} (pHash distance {dups[0]['phash_distance']})."})
        activation = None
        if activation_time or activation_lat is not None:
            activation = {"time": activation_time, "lat": activation_lat, "lon": activation_lon}
        exif, ex_flags = exif_check.validate(data, activation)
        flags += ex_flags
        analysis["exif"] = exif
        scores = model.detector.predict(data, image_type if image_type in ("auto", "photo", "face", "document") else "auto")
        fake_prob = max(scores.values()) if scores else None  # any model raising the alarm counts
        ela_score, heat = model.ela(data)
        heat_path = config.HEATMAP_DIR / f"{vid}.jpg"
        model.overlay(data, heat).save(heat_path, quality=88)
        analysis.update(model_fake_probability=fake_prob, model_scores=scores, ela_score=round(ela_score, 3),
                        ml_model_loaded=model.detector.available, models_loaded=model.detector.loaded())
        phash.register(vid, ph, dh, entity_id, dealer_id)
    else:
        rep = pdf_audit.audit(data)
        flags += rep["flags"]
        analysis.update(pages=rep["pages"], metadata=rep.get("metadata"), hidden_samples=rep.get("hidden_samples"),
                        model_fake_probability=None, ela_score=None, ml_model_loaded=False)

    v = verdict.fuse(fake_prob, ela_score, flags)
    result = {
        "id": vid, "filename": file.filename, "sha256": sha, **v,
        "forensic_flags": flags, "analysis": analysis,
        "context": {"entity_id": entity_id, "dealer_id": dealer_id},
        "gradcam_heatmap_url": f"/api/v1/verifications/{vid}/heatmap" if heat_path else None,
        "heatmap_kind": "ela_overlay" if heat_path else None,
        "created_utc": datetime.now(timezone.utc).isoformat(),
    }
    status = "pending" if v["recommended_action"] in ("REVIEW", "BLOCK") else "none"
    with connect() as c:
        c.execute("INSERT INTO verifications VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (vid, result["created_utc"], file.filename, kind, sha, dumps(result["context"]), v["trust_score"],
                   v["confidence_band"], v["recommended_action"], dumps(flags), dumps(result),
                   str(heat_path) if heat_path else None, status, None))
    if issue_certificate:
        cert = vault.issue(result, str(heat_path) if heat_path else None)
        result["certificate_url"] = f"/api/v1/verifications/{vid}/certificate"
        result["certificate_sha256"] = cert["certificate_sha256"]
    if webhook_url:
        host = urlparse(webhook_url).hostname or ""
        if host in WEBHOOK_ALLOW:  # allow-list prevents the API being used as an SSRF proxy
            bg.add_task(_fire_webhook, webhook_url, result)
        else:
            result["webhook_skipped"] = "host not in VERIFYOPS_WEBHOOK_HOSTS"
    return result


def _get(vid: str):
    with connect() as c:
        r = c.execute("SELECT * FROM verifications WHERE id=?", (vid,)).fetchone()
    if not r:
        raise HTTPException(404, "Not found")
    return r


@app.get("/api/v1/verifications/{vid}", dependencies=[Depends(auth)])
def get_verification(vid: str):
    import json
    return json.loads(_get(vid)["result"])


@app.get("/api/v1/verifications/{vid}/heatmap", dependencies=[Depends(auth)])
def heatmap(vid: str):
    r = _get(vid)
    if not r["heatmap_path"]:
        raise HTTPException(404, "No heatmap for this file type")
    return FileResponse(r["heatmap_path"], media_type="image/jpeg")


@app.get("/api/v1/verifications/{vid}/certificate", dependencies=[Depends(auth)])
def certificate(vid: str, format: str = "pdf"):
    _get(vid)
    p = config.CERT_DIR / f"{vid}.{'json' if format == 'json' else 'pdf'}"
    if not p.exists():
        raise HTTPException(404, "No certificate issued")
    return FileResponse(p, media_type="application/json" if format == "json" else "application/pdf")


@app.get("/api/v1/evidence/public-key")
def public_key():
    return JSONResponse({"algorithm": "Ed25519", "public_key_pem": vault.public_key_pem()})


@app.get("/api/v1/evidence/verify-chain", dependencies=[Depends(auth)])
def verify_chain():
    """Re-check every stored certificate: signature valid and hash chain unbroken."""
    import json
    with connect() as c:
        rows = c.execute("SELECT * FROM certificates ORDER BY created_utc, rowid").fetchall()
    prev, problems = None, []
    for r in rows:
        jp = config.CERT_DIR / f"{r['verification_id']}.json"
        try:
            doc = json.loads(jp.read_text())
        except Exception:
            problems.append({"id": r["verification_id"], "problem": "certificate file missing/corrupt"})
            prev = r["cert_sha256"]
            continue
        body = {"payload": doc["payload"], "signature_ed25519": doc["signature_ed25519"]}
        if hashlib.sha256(vault.canonical(body)).hexdigest() != r["cert_sha256"]:
            problems.append({"id": r["verification_id"], "problem": "content hash mismatch (file altered)"})
        if not vault.verify_signature(doc["payload"], doc["signature_ed25519"]):
            problems.append({"id": r["verification_id"], "problem": "bad signature"})
        if r["prev_cert_sha256"] != prev:
            problems.append({"id": r["verification_id"], "problem": "chain link broken"})
        prev = r["cert_sha256"]
    return {"certificates_checked": len(rows), "intact": not problems, "problems": problems}


VERIFY_PAGE = f"""<!doctype html><html lang="en"><head><title>ML Deepfake Gate - ProofyX VerifyOps</title>{GLASS_STYLE}</head><body>
<div class="app-layout">
 {render_sidebar(active_page="verify")}
 <div class="main-content">
  <div class="topbar">
   <div style="font-weight:700;font-size:16px;color:var(--fg)">ML Deepfake &amp; Forensic Gate</div>
   <div style="display:flex;align-items:center;gap:10px">
    <span class="pill b">Phase 3 Live Models</span>
    <span id="modelsStatus" class="mut" style="font-size:12.5px">Checking /health...</span>
   </div>
  </div>
  <div class="content-body">
   <div style="margin-bottom:20px">
    <h1>Multi-Modal Tamper &amp; Deepfake Analysis</h1>
    <p class="mut">Run deep learning ONNX models (face manipulation, scene synthesis, document tampering) with FieldProof metadata and perceptual hash checks.</p>
   </div>

   <div class="card">
    <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:16px">
     <h2 style="margin:0">Loaded Deepfake Detectors</h2>
     <div id="models"></div>
    </div>
    <form id="vf">
     <div class="row">
      <div>
       <label for="ak">API Authorization Key</label>
       <input id="ak" type="password" value="dev-key" required>
      </div>
      <div>
       <label for="it">Detection Pipeline Mode</label>
       <select id="it">
        <option value="auto">Auto (Scene + Face Detection)</option>
        <option value="face">Face Deepfake Model (DenseNet/ResNet)</option>
        <option value="photo">Scene / Generative AI Image Model</option>
        <option value="document">Document Forensic Tamper Model</option>
       </select>
      </div>
     </div>
     <div class="row" style="margin-top:12px">
      <div>
       <label for="f">Upload Subject File (JPEG, PNG, WEBP, BMP, PDF)</label>
       <input id="f" type="file" accept="image/*,.pdf" required>
      </div>
      <div>
       <label for="eid">Target Entity ID (Optional)</label>
       <input id="eid" placeholder="e.g. CAND-4091 or INV-821">
      </div>
     </div>
     <p id="ve" class="err" role="alert"></p>
     <div style="margin-top:18px;display:flex;justify-content:flex-end">
      <button id="vb" type="submit">Run Forensic Verification</button>
     </div>
    </form>
   </div>

   <div id="res" class="card" hidden>
    <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:16px;padding-bottom:12px;border-bottom:1px solid var(--bd)">
     <h2 style="margin:0">Analysis Outcome</h2>
     <div style="display:flex;align-items:center;gap:8px">
      <span id="vAction" class="pill"></span>
      <span id="vScore" class="pill b"></span>
     </div>
    </div>
    <div class="row">
     <div>
      <div style="font-weight:600;font-size:13px;color:var(--fg);margin-bottom:8px">Model Scores (P(fake))</div>
      <pre id="vModels" style="background:var(--surface-sub);padding:12px;border-radius:8px;border:1px solid var(--bd);overflow:auto;margin:0;font-size:12.5px;color:var(--pri)"></pre>
      <div style="font-weight:600;font-size:13px;color:var(--fg);margin:16px 0 8px">Forensic Flags</div>
      <div id="vFlags"></div>
     </div>
     <div>
      <div style="font-weight:600;font-size:13px;color:var(--fg);margin-bottom:8px">Forensic Grad-CAM Heatmap</div>
      <div style="text-align:center">
       <img id="vHeat" style="max-width:100%;border-radius:8px;border:1px solid var(--bd)" hidden>
       <div id="vNoHeat" class="mut" style="background:var(--surface-sub);border:1px dashed var(--bd);padding:32px;border-radius:8px" hidden>No visual heatmap generated for this document.</div>
      </div>
     </div>
    </div>
   </div>
  </div>
 </div>
</div>
<script>
const $=id=>document.getElementById(id);
(async()=>{{
 try{{
  const h=await fetch('/health').then(r=>r.json());
  $('modelsStatus').textContent=h.models.length?h.models.length+' models ready':'Fallback heuristic mode';
  $('models').innerHTML=h.models.length?h.models.map(m=>`<span class="pill g" style="margin-left:6px">${{m}}.onnx</span>`).join(''):'<span class="pill r">No ONNX models loaded</span>';
 }}catch(e){{
  $('modelsStatus').textContent='Offline';
  $('models').textContent='Failed to connect to /health';
 }}
}})();
$('vf').addEventListener('submit',async ev=>{{
 ev.preventDefault();$('ve').textContent='';$('vb').disabled=true;$('res').hidden=true;
 try{{
  const fd=new FormData();fd.set('file',$('f').files[0]);fd.set('image_type',$('it').value);
  if($('eid').value)fd.set('entity_id',$('eid').value);
  const r=await fetch('/api/v1/verify',{{method:'POST',headers:{{'X-API-Key':$('ak').value}},body:fd}});
  const d=await r.json();
  if(!r.ok)throw new Error(d.detail||('HTTP '+r.status));
  $('res').hidden=false;
  const act=d.recommended_action||'';
  $('vAction').textContent=act;$('vAction').className='pill '+(act==='PASS'?'g':act==='BLOCK'?'r':'a');
  $('vScore').textContent='Trust Score: '+d.trust_score+' ('+d.confidence_band+')';
  const ms=(d.analysis&&d.analysis.model_scores)||{{}};
  $('vModels').textContent=Object.keys(ms).length?JSON.stringify(ms,null,2):'No applicable ML model ran';
  $('vFlags').innerHTML=(d.forensic_flags||[]).length?d.forensic_flags.map(x=>`<div style="margin-bottom:6px"><span class="pill ${{x.severity==='high'?'r':'a'}}">${{x.code}}</span> <span class="mut" style="font-size:12.5px">${{x.detail}}</span></div>`).join(''):'<span class="mut" style="font-size:13px">No forensic flags triggered</span>';
  if(d.gradcam_heatmap_url){{
   const hr=await fetch(d.gradcam_heatmap_url,{{headers:{{'X-API-Key':$('ak').value}}}});
   if(hr.ok){{$('vHeat').src=URL.createObjectURL(await hr.blob());$('vHeat').hidden=false;$('vNoHeat').hidden=true}}
  }}else{{$('vHeat').hidden=true;$('vNoHeat').hidden=false}}
 }}catch(e){{$('ve').textContent=e.message}}finally{{$('vb').disabled=false}}
}});
function logout(){{
 fetch('/api/logout',{{method:'POST',credentials:'same-origin'}}).then(()=>location.href='/login');
}}
</script></body></html>"""


# ---------- Review queue & About Us ----------
ABOUT_PAGE = f"""<!doctype html><html lang="en"><head><title>About Us - ProofyX VerifyOps</title>{GLASS_STYLE}</head><body>
<div class="app-layout">
 {render_sidebar(active_page="about")}
 <div class="main-content">
  <div class="topbar">
   <div style="font-weight:700;font-size:16px;color:var(--fg)">Platform Overview &amp; Architecture</div>
   <div style="display:flex;align-items:center;gap:10px">
    <span class="pill b">Enterprise Security Suite</span>
   </div>
  </div>
  <div class="content-body">
   <div style="margin-bottom:24px">
    <h1>About ProofyX VerifyOps</h1>
    <p class="mut">An enterprise biometric security, tamper detection, and anti-deepfake interview verification suite designed for high-assurance hiring and identity certification.</p>
   </div>

   <div class="card" style="margin-bottom:20px;border-left:4px solid var(--pri)">
    <h2 style="margin-bottom:8px">Part of the AI Authenticity Checker Ecosystem</h2>
    <p class="mut" style="margin-bottom:14px">
     This <b>HR Bot (ProofyX VerifyOps)</b> is a specialized child module of the <b>AI Authenticity Checker</b> software platform, extending its core deepfake and media-forensic capabilities into live enterprise recruitment and candidate verification.
    </p>
    <div style="display:flex;gap:12px;flex-wrap:wrap">
     <a href="https://proofyx.vercel.app/" target="_blank" rel="noopener noreferrer" style="display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border-radius:8px;background:var(--pri);color:#1A2D42;font-weight:600;font-size:13px">Visit ProofyX Web App</a>
     <a href="https://github.com/ab-rar-6024/ai-authenticity-checker" target="_blank" rel="noopener noreferrer" style="display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border-radius:8px;background:var(--surface-sub);border:1px solid var(--bd);color:var(--fg);font-weight:600;font-size:13px">GitHub: AI Authenticity Checker</a>
    </div>
   </div>

   <div class="card" style="margin-bottom:20px">
    <h2 style="margin-bottom:12px">Project Creators</h2>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px">
     <div style="padding:12px 14px;border-radius:8px;background:var(--surface-sub);border:1px solid var(--bd)">
      <div style="font-weight:700;color:var(--fg)">Muhammed Sayeedur Rahman</div>
      <div class="mut" style="font-size:12px">CEO</div>
     </div>
     <div style="padding:12px 14px;border-radius:8px;background:var(--surface-sub);border:1px solid var(--bd)">
      <div style="font-weight:700;color:var(--fg)">Mohamed Abrar</div>
      <div class="mut" style="font-size:12px">Creator &amp; Developer</div>
     </div>
     <div style="padding:12px 14px;border-radius:8px;background:var(--surface-sub);border:1px solid var(--bd)">
      <div style="font-weight:700;color:var(--fg)">Mohamed Shahid</div>
      <div class="mut" style="font-size:12px">Creator &amp; Developer</div>
     </div>
     <div style="padding:12px 14px;border-radius:8px;background:var(--surface-sub);border:1px solid var(--bd)">
      <div style="font-weight:700;color:var(--fg)">Mohamed Kalith</div>
      <div class="mut" style="font-size:12px">Creator &amp; Developer</div>
     </div>
    </div>
   </div>

   <div class="row" style="margin-bottom:20px">
    <div class="card" style="margin-bottom:0">
     <h2 style="font-size:18px;margin-bottom:8px">Real-Time Interview Shield</h2>
     <p class="mut">Continuous live facial landmark telemetry, synthetic audio spectrographic frequency analysis (120–3800 Hz band), and pupil gaze tracking to detect AI digital avatars and virtual cameras in live recruitment sessions.</p>
    </div>
    <div class="card" style="margin-bottom:0">
     <h2 style="font-size:18px;margin-bottom:8px">Multi-Modal ONNX Pipeline</h2>
     <p class="mut">On-device neural inference utilizing DenseNet and ResNet deepfake classifiers combined with Error Level Analysis (ELA) and Grad-CAM visual explainability heatmaps for verifiable transparency.</p>
    </div>
   </div>

   <div class="row" style="margin-bottom:20px">
    <div class="card" style="margin-bottom:0">
     <h2 style="font-size:18px;margin-bottom:8px">Cryptographic Evidence Vault</h2>
     <p class="mut">Every verification outcome is sealed with an Ed25519 digital signature and chained through SHA-256 Merkle-style audit logs, producing tamper-evident digital certificates ready for regulatory and compliance review.</p>
    </div>
    <div class="card" style="margin-bottom:0">
     <h2 style="font-size:18px;margin-bottom:8px">Sandboxed Candidate Integrity</h2>
     <p class="mut">Restricted in-app web browser sandbox preventing unauthorized remote assistance, background tab switching detection, clipboard monitoring, and strict meeting expiration guarantees.</p>
    </div>
   </div>

   <div class="card">
    <h2>Technology &amp; Standards Compliance</h2>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:12px">
     <span class="pill b">FastAPI Async Core</span>
     <span class="pill b">ONNX Runtime</span>
     <span class="pill b">MediaPipe FaceLandmarker</span>
     <span class="pill b">TensorFlow.js WebAssembly</span>
     <span class="pill b">Ed25519 Cryptography</span>
     <span class="pill b">WebRTC &amp; Canvas Stream</span>
     <span class="pill b">SQLite WAL Journal</span>
    </div>
   </div>
  </div>
 </div>
</div>
<script>
function logout(){{
 fetch('/api/logout',{{method:'POST',credentials:'same-origin'}}).then(()=>location.href='/login');
}}
</script></body></html>"""

@app.get("/about", response_class=HTMLResponse)
def about_page():
    return ABOUT_PAGE


@app.get("/verify", response_class=HTMLResponse)
def verify_page():
    return VERIFY_PAGE


@app.get("/review", response_class=HTMLResponse)
def review_page():
    return PAGE


@app.get("/api/v1/review/queue", dependencies=[Depends(auth)])
def queue(limit: int = 50):
    import json
    with connect() as c:
        rows = c.execute("SELECT result FROM verifications WHERE review_status='pending' "
                         "ORDER BY CASE action WHEN 'BLOCK' THEN 0 ELSE 1 END, created_utc LIMIT ?", (limit,)).fetchall()
    return [json.loads(r["result"]) for r in rows]


@app.post("/api/v1/review/{vid}", dependencies=[Depends(auth)])
def label(vid: str, decision: str = Form(...), reviewer: str = Form("unknown")):
    if decision not in ("fraud", "authentic"):
        raise HTTPException(422, "decision must be 'fraud' or 'authentic'")
    _get(vid)
    now = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.execute("UPDATE verifications SET review_status=?, reviewed_utc=? WHERE id=?", (decision, now, vid))
        c.execute("INSERT INTO labels VALUES (?,?,?,?)", (vid, decision, reviewer, now))
    return {"id": vid, "review_status": decision}


@app.get("/api/v1/review/export-labels", dependencies=[Depends(auth)])
def export_labels():
    """Labeled data for the active-learning loop (Phase 4): file hash + label + model score."""
    import json
    with connect() as c:
        rows = c.execute("SELECT v.id, v.sha256, v.kind, v.result, l.label, l.created_utc FROM labels l "
                         "JOIN verifications v ON v.id=l.verification_id").fetchall()
    return [{"id": r["id"], "sha256": r["sha256"], "kind": r["kind"], "label": r["label"],
             "model_fake_probability": json.loads(r["result"])["analysis"].get("model_fake_probability"),
             "labeled_utc": r["created_utc"]} for r in rows]


@app.get("/api/v1/stats", dependencies=[Depends(auth)])
def stats():
    with connect() as c:
        rows = c.execute("SELECT action, COUNT(*) n FROM verifications GROUP BY action").fetchall()
    total = sum(r["n"] for r in rows) or 1
    return {"total": sum(r["n"] for r in rows),
            "by_action": {r["action"]: r["n"] for r in rows},
            "escalation_rate_pct": round(100 * sum(r["n"] for r in rows if r["action"] != "PASS") / total, 2)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000)
