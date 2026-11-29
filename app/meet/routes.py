import json
import logging
import os
import secrets
import smtplib
import uuid
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, Response, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from pydantic import BaseModel, EmailStr, Field

from ..db import connect
from ..gate import model as gate_model
from . import auth, pages

log = logging.getLogger("verifyops.meet")
router = APIRouter()

PUBLIC_URL = os.getenv("VERIFYOPS_PUBLIC_URL", "http://localhost:8000").rstrip("/")
ICE = [s.strip() for s in os.getenv("VERIFYOPS_ICE", "stun:stun.l.google.com:19302").split(",") if s.strip()]
TURN_USER, TURN_PASS = os.getenv("VERIFYOPS_TURN_USER"), os.getenv("VERIFYOPS_TURN_PASS")
JOIN_EARLY_MIN, JOIN_LATE_MIN = 15, 60


def now():
    return datetime.now(timezone.utc)


def log_event(mid: str, uid: str | None, name: str, detail: str = ""):
    with connect() as c:
        c.execute("INSERT INTO meeting_events VALUES (?,?,?,?,?)", (mid, uid, name, detail[:500], now().isoformat()))


# ---------- pages ----------
@router.get("/", response_class=HTMLResponse)
def root(request: Request):
    u = auth.user_from_token(request.cookies.get(auth.COOKIE))
    if not u:
        return RedirectResponse("/login")
    return RedirectResponse("/hr" if u["role"] == "hr" else "/my")


@router.get("/login", response_class=HTMLResponse)
def login_page():
    return pages.LOGIN


@router.post("/api/hr-register")
async def hr_register(
    request: Request,
    name: str = Form(...),
    company: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    proof: UploadFile = File(...),
):
    email_clean = email.strip().lower()
    if not name.strip() or not company.strip() or not email_clean or len(password) < 6:
        raise HTTPException(400, "All fields are required and password must be at least 6 characters.")
    with connect() as c:
        existing = c.execute("SELECT id FROM users WHERE email=?", (email_clean,)).fetchone()
        if existing:
            raise HTTPException(409, "An account with this email already exists.")

    data = await proof.read()
    if not data or len(data) > 10 * 1024 * 1024:
        raise HTTPException(400, "Valid proof document (max 10 MB) is required.")

    req_id = str(uuid.uuid4())
    token = secrets.token_urlsafe(32)
    proof_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "hr_proofs")
    os.makedirs(proof_dir, exist_ok=True)
    safe_fn = os.path.basename(proof.filename or "proof.bin").replace(" ", "_")
    proof_path = os.path.join(proof_dir, f"{req_id}_{safe_fn}")
    with open(proof_path, "wb") as f:
        f.write(data)

    pw_hash = auth.hash_pw(password)
    now = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.execute(
            "INSERT INTO hr_requests (id, name, company, email, pw_hash, proof_path, approval_token, status, created_utc) VALUES (?,?,?,?,?,?,?,?,?)",
            (req_id, name.strip(), company.strip(), email_clean, pw_hash, proof_path, token, "pending", now),
        )

    origin = (
        os.getenv("VERIFYOPS_PUBLIC_URL", "").rstrip("/")
        or request.headers.get("origin", "").rstrip("/")
        or (
            f"{request.headers.get('x-forwarded-proto', 'https')}://{request.headers.get('x-forwarded-host')}"
            if request.headers.get("x-forwarded-host")
            else str(request.base_url).rstrip("/")
        )
    )
    approve_url = f"{origin}/api/hr-approve/{token}"
    admin_email = os.getenv("ADMIN_EMAIL") or os.getenv("VERIFYOPS_SMTP_USER") or os.getenv("SMTP_USER") or "abrar@proofyx.local"
    _send_mail(
        admin_email,
        f"[ProofyX VerifyOps] New HR Registration Request: {name.strip()} ({company.strip()})",
        f"A new HR account request has been submitted.\n\n"
        f"Name: {name.strip()}\n"
        f"Company: {company.strip()}\n"
        f"Email: {email_clean}\n"
        f"The company proof document ({safe_fn}) is attached to this email.\n\n"
        f"Click the link below to verify and approve this HR account:\n{approve_url}\n",
        attachment=(data, safe_fn, proof.content_type or "application/octet-stream"),
    )
    return {"ok": True, "message": "Registration submitted! Pending admin verification."}


@router.get("/api/hr-proof/{token}")
def hr_proof(token: str):
    with connect() as c:
        req = c.execute("SELECT proof_path FROM hr_requests WHERE approval_token=?", (token,)).fetchone()
    if not req or not os.path.exists(req["proof_path"]):
        raise HTTPException(404, "Proof document not found")
    return FileResponse(req["proof_path"])


@router.get("/api/hr-approve/{token}", response_class=HTMLResponse)
def hr_approve_page(token: str):
    with connect() as c:
        req = c.execute("SELECT * FROM hr_requests WHERE approval_token=?", (token,)).fetchone()
    if not req:
        return HTMLResponse("<h2>Invalid or expired verification link.</h2>", status_code=404)

    proof_url = f"/api/hr-proof/{token}"
    is_pdf = req["proof_path"].lower().endswith(".pdf")
    proof_html = (
        f"<iframe src='{proof_url}' style='width:100%;height:420px;border:1px solid #526880;border-radius:8px;background:#fff'></iframe>"
        if is_pdf
        else f"<img src='{proof_url}' alt='Company Proof' style='max-width:100%;max-height:420px;border-radius:8px;border:1px solid #526880'>"
    )
    status = req["status"]
    actions_html = (
        f"<div style='display:flex;gap:12px;margin-top:20px'>"
        f"<form method='post' action='/api/hr-approve/{token}' style='flex:1'><input type='hidden' name='decision' value='accept'>"
        f"<button type='submit' style='width:100%;padding:12px;border:0;border-radius:8px;background:#4ade80;color:#1A2D42;font-weight:700;cursor:pointer;font-size:14px'>Accept &amp; Approve HR</button></form>"
        f"<form method='post' action='/api/hr-approve/{token}' style='flex:1'><input type='hidden' name='decision' value='reject'>"
        f"<button type='submit' style='width:100%;padding:12px;border:0;border-radius:8px;background:#f87171;color:#1A2D42;font-weight:700;cursor:pointer;font-size:14px'>Reject Request</button></form>"
        f"</div>"
        if status == "pending"
        else f"<div style='margin-top:16px;padding:12px;border-radius:8px;background:#243548;border:1px solid #526880;font-weight:600'>This request has already been {status}.</div>"
    )

    return HTMLResponse(f"""<!doctype html><html lang="en"><head><title>HR Verification Review - ProofyX VerifyOps</title>
<meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;background:#1A2D42;color:#ffffff;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;padding:32px 16px">
<div style="max-width:720px;margin:0 auto;background:#2E4156;border:1px solid #526880;border-radius:12px;padding:24px">
 <h1 style="margin:0 0 6px;font-size:20px">HR Account Verification Request</h1>
 <p style="margin:0 0 20px;color:#cbd5e1;font-size:13.5px">Review the applicant's details and uploaded company proof before accepting or rejecting.</p>
 <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;background:#243548;padding:16px;border-radius:8px;border:1px solid #526880;margin-bottom:20px;font-size:13.5px">
  <div><span style="color:#cbd5e1">Full Name:</span><br><strong>{req['name']}</strong></div>
  <div><span style="color:#cbd5e1">Company:</span><br><strong>{req['company']}</strong></div>
  <div><span style="color:#cbd5e1">Email ID:</span><br><strong>{req['email']}</strong></div>
  <div><span style="color:#cbd5e1">Status:</span><br><strong style="text-transform:uppercase">{status}</strong></div>
 </div>
 <div style="margin-bottom:8px;font-size:13px;font-weight:600;color:#cbd5e1">Company Proof Document</div>
 <div style="text-align:center;background:#1A2D42;padding:12px;border-radius:8px;border:1px solid #526880">{proof_html}</div>
 {actions_html}
</div></body></html>""")


@router.post("/api/hr-approve/{token}", response_class=HTMLResponse)
def hr_approve_action(token: str, request: Request, decision: str = Form(...)):
    if decision not in ("accept", "reject"):
        raise HTTPException(400, "Invalid decision")
    with connect() as c:
        req = c.execute("SELECT * FROM hr_requests WHERE approval_token=?", (token,)).fetchone()
        if not req:
            return HTMLResponse("<h2>Invalid or expired verification link.</h2>", status_code=404)
        if req["status"] != "pending":
            return HTMLResponse(f"<h2>This HR request was already {req['status']}.</h2>")
        now = datetime.now(timezone.utc).isoformat()
        new_status = "approved" if decision == "accept" else "rejected"
        c.execute("UPDATE hr_requests SET status=? WHERE id=?", (new_status, req["id"]))
        if decision == "accept":
            existing = c.execute("SELECT id FROM users WHERE email=?", (req["email"],)).fetchone()
            if not existing:
                uid = str(uuid.uuid4())
                c.execute(
                    "INSERT INTO users (id, email, name, role, pw_hash, must_change, created_utc) VALUES (?,?,?,?,?,?,?)",
                    (uid, req["email"], req["name"], "hr", req["pw_hash"], 0, now),
                )
                auth.sync_user_to_supabase(uid, req["email"], req["name"], "hr", req["pw_hash"], 0, now)

    origin = (
        os.getenv("VERIFYOPS_PUBLIC_URL", "").rstrip("/")
        or (
            f"{request.headers.get('x-forwarded-proto', 'https')}://{request.headers.get('x-forwarded-host')}"
            if request.headers.get("x-forwarded-host")
            else str(request.base_url).rstrip("/")
        )
    )
    if decision == "accept":
        _send_mail(
            req["email"],
            "[ProofyX VerifyOps] Your HR Account is Approved!",
            f"Hello {req['name']},\n\n"
            f"Your HR account for {req['company']} has been verified and approved.\n\n"
            f"Login URL: {origin}/login\n"
            f"Email: {req['email']}\n"
            f"You will be prompted to set a new password upon signing in.\n",
        )
        msg_title = "HR Account Approved"
        msg_body = f"{req['name']} ({req['email']}) from {req['company']} has been activated and notified via email."
    else:
        _send_mail(
            req["email"],
            "[ProofyX VerifyOps] HR Registration Update",
            f"Hello {req['name']},\n\n"
            f"Your HR account request for {req['company']} was not approved at this time.\n",
        )
        msg_title = "HR Request Rejected"
        msg_body = f"The HR request for {req['name']} ({req['email']}) has been rejected and the applicant has been notified."

    return HTMLResponse(
        f"<html><body style='font-family:sans-serif;background:#1A2D42;color:#fff;padding:40px;text-align:center'>"
        f"<h2>{msg_title}</h2><p style='color:#cbd5e1'>{msg_body}</p>"
        f"<a href='/hr' style='color:#ffffff;text-decoration:underline'>Go to HR Dashboard</a></body></html>"
    )


@router.get("/hr", response_class=HTMLResponse)
def hr_page(request: Request):
    u = auth.user_from_token(request.cookies.get(auth.COOKIE))
    if not u or u["role"] != "hr":
        return RedirectResponse("/login?next=/hr")
    return pages.HR


@router.get("/history", response_class=HTMLResponse)
def history_page(request: Request):
    u = auth.user_from_token(request.cookies.get(auth.COOKIE))
    if not u or u["role"] != "hr":
        return RedirectResponse("/login?next=/history")
    return pages.HISTORY


@router.get("/my", response_class=HTMLResponse)
def my_page(request: Request):
    u = auth.user_from_token(request.cookies.get(auth.COOKIE))
    if not u:
        return RedirectResponse("/login?next=/my")
    return pages.MY


@router.get("/meet/{mid}", response_class=HTMLResponse)
def room_page(mid: str, request: Request):
    u = auth.user_from_token(request.cookies.get(auth.COOKIE))
    if not u:
        return RedirectResponse(f"/login?next=/meet/{mid}")
    return pages.ROOM


# ---------- auth API ----------
class LoginIn(BaseModel):
    email: str
    password: str


class ChangePwIn(BaseModel):
    new_password: str = Field(min_length=10, max_length=128)


@router.post("/api/auth/login", dependencies=[Depends(auth.same_origin)])
def api_login(body: LoginIn, request: Request, response: Response):
    token, u = auth.login(body.email, body.password, request.client.host if request.client else "?")
    is_https = request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https"
    response.set_cookie(auth.COOKIE, token, httponly=True, samesite="none" if is_https else "lax",
                        max_age=auth.SESSION_HOURS * 3600, secure=is_https)
    return {"role": u["role"], "name": u["name"], "must_change": bool(u["must_change"])}


@router.post("/api/auth/logout", dependencies=[Depends(auth.same_origin)])
def api_logout(request: Request, response: Response):
    auth.logout(request.cookies.get(auth.COOKIE))
    response.delete_cookie(auth.COOKIE)
    return {"ok": True}


@router.post("/api/auth/change-password", dependencies=[Depends(auth.same_origin)])
def change_pw(body: ChangePwIn, u=Depends(auth.current_user)):
    with connect() as c:
        c.execute("UPDATE users SET pw_hash=?, must_change=0 WHERE id=?", (auth.hash_pw(body.new_password), u["id"]))
    return {"ok": True}


@router.get("/api/me")
def me(u=Depends(auth.current_user)):
    return {"id": u["id"], "name": u["name"], "email": u["email"], "role": u["role"], "must_change": bool(u["must_change"])}


# ---------- meetings API ----------
class MeetingIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    candidate_name: str = Field(min_length=1, max_length=120)
    candidate_email: EmailStr
    start_utc: datetime
    duration_min: int = Field(30, ge=5, le=240)


def _send_mail(to: str, subject: str, body: str, attachment: tuple[bytes, str, str] | None = None) -> bool:
    brevo_key = os.getenv("VERIFYOPS_BREVO_API_KEY")
    if brevo_key:
        try:
            import base64
            import httpx
            sender_email = os.getenv("VERIFYOPS_BREVO_FROM") or os.getenv("VERIFYOPS_SMTP_USER") or "230171601082@crescent.education"
            payload = {
                "sender": {"name": "ProofyX VerifyOps", "email": sender_email},
                "to": [{"email": to}],
                "subject": subject,
                "textContent": body,
            }
            if attachment:
                att_data, att_name, _ = attachment
                payload["attachment"] = [{"name": att_name, "content": base64.b64encode(att_data).decode("ascii")}]
            r = httpx.post(
                "https://api.brevo.com/v3/smtp/email",
                headers={"api-key": brevo_key, "Content-Type": "application/json"},
                json=payload,
                timeout=15,
            )
            if r.status_code < 300:
                return True
            log.warning("Brevo email to %s failed (%s): %s", to, r.status_code, r.text)
        except Exception as e:
            log.warning("Brevo email to %s failed: %s", to, e)
    resend_key = os.getenv("VERIFYOPS_RESEND_API_KEY")
    if resend_key:
        try:
            import base64
            import httpx
            payload = {
                "from": os.getenv("VERIFYOPS_SMTP_FROM", "ProofyX VerifyOps <onboarding@resend.dev>"),
                "to": [to],
                "subject": subject,
                "text": body,
            }
            if attachment:
                att_data, att_name, _ = attachment
                payload["attachments"] = [{"filename": att_name, "content": base64.b64encode(att_data).decode("ascii")}]
            r = httpx.post(
                "https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {resend_key}"},
                json=payload,
                timeout=15,
            )
            if r.status_code < 300:
                return True
            log.warning("Resend email to %s failed (%s): %s", to, r.status_code, r.text)
        except Exception as e:
            log.warning("Resend email to %s failed: %s", to, e)
    host = os.getenv("VERIFYOPS_SMTP_HOST")
    if not host:
        return False
    try:
        m = EmailMessage()
        m["From"], m["To"], m["Subject"] = os.getenv("VERIFYOPS_SMTP_FROM", "no-reply@localhost"), to, subject
        m.set_content(body)
        if attachment:
            att_data, att_name, att_ctype = attachment
            maintype, _, subtype = att_ctype.partition("/")
            m.add_attachment(att_data, maintype=maintype or "application", subtype=subtype or "octet-stream", filename=att_name)
        with smtplib.SMTP(host, int(os.getenv("VERIFYOPS_SMTP_PORT", 587)), timeout=15) as s:
            s.starttls()
            if os.getenv("VERIFYOPS_SMTP_USER"):
                s.login(os.environ["VERIFYOPS_SMTP_USER"], os.environ["VERIFYOPS_SMTP_PASS"])
            s.send_message(m)
        return True
    except Exception as e:
        log.warning("email to %s failed: %s", to, e)
        return False


def _public_url(request: Request | None = None) -> str:
    # 1. If candidate or HR is accessing through a live tunnel domain, prioritize the active Host header
    if request is not None:
        fwd_proto = request.headers.get("x-forwarded-proto")
        fwd_host = request.headers.get("x-forwarded-host") or request.headers.get("host")
        if fwd_host and not fwd_host.startswith(("localhost", "127.0.0.1")):
            proto = fwd_proto or request.url.scheme
            return f"{proto}://{fwd_host}".rstrip("/")
    # 2. Check dynamic runtime tunnel URL
    env_url = os.getenv("VERIFYOPS_PUBLIC_URL", "").strip().rstrip("/")
    if env_url and "localhost" not in env_url and "127.0.0.1" not in env_url:
        return env_url
    if request is not None:
        return str(request.base_url).rstrip("/")
    return PUBLIC_URL


def _row(m, with_people=True, base_url: str | None = None):
    active = sorted(ROOMS.get(m["id"], {}).keys())
    base = (base_url or PUBLIC_URL).rstrip("/")
    ended_val = m["ended_utc"] if "ended_utc" in m.keys() else None
    ended = bool(ended_val)
    d = {"id": m["id"], "title": m["title"], "start_utc": m["start_utc"], "duration_min": m["duration_min"],
         "cancelled": bool(m["cancelled"]), "ended": ended, "ended_utc": ended_val,
         "link": f"{base}/meet/{m['id']}", "active_roles": active}
    if with_people:
        d["candidate_name"], d["candidate_email"] = m["cname"], m["cemail"]
        d["hr_name"] = m["hname"]
    return d


@router.post("/api/meetings", dependencies=[Depends(auth.same_origin)])
def create_meeting(body: MeetingIn, request: Request, hr=Depends(auth.require_hr)):
    if body.start_utc.tzinfo is None:
        raise HTTPException(422, "start_utc must include a timezone")
    cand = auth.get_user_by_email(body.candidate_email)
    temp_pw = None
    if cand and cand["role"] != "candidate":
        raise HTTPException(409, "That email belongs to an HR account")
    if not cand:
        temp_pw = secrets.token_urlsafe(9)
        cid = auth.create_user(body.candidate_email, body.candidate_name, "candidate", temp_pw, must_change=True)
    else:
        cid = cand["id"]
        temp_pw = secrets.token_urlsafe(9)
        with connect() as c:
            c.execute("UPDATE users SET pw_hash=?, must_change=1 WHERE id=?", (auth.hash_pw(temp_pw), cid))
    mid = secrets.token_urlsafe(9)
    with connect() as c:
        c.execute("INSERT INTO meetings (id, title, hr_id, candidate_id, start_utc, duration_min, created_utc, cancelled, ended_utc) VALUES (?,?,?,?,?,?,?,0,NULL)",
                  (mid, body.title, hr["id"], cid, body.start_utc.astimezone(timezone.utc).isoformat(),
                   body.duration_min, now().isoformat()))
    link = f"{_public_url(request)}/meet/{mid}"
    when = body.start_utc.astimezone(timezone.utc).strftime("%d %b %Y %H:%M UTC")
    text = (f"Hello {body.candidate_name},\n\nYou are invited to: {body.title}\nWhen: {when} ({body.duration_min} min)\n"
            f"Join: {link}\n\nSign in with {body.candidate_email}.")
    if temp_pw:
        text += f"\nTemporary password: {temp_pw} (you will be asked to change it)."
    else:
        text += "\nUse your existing account password to sign in."
    text += ("\n\nThis interview requires your camera, microphone and screen sharing. You will be shown exactly what is "
             "shared and must agree before joining.")
    emailed = _send_mail(body.candidate_email, f"Interview invitation: {body.title}", text)
    log_event(mid, hr["id"], "scheduled", body.candidate_email)
    return {"id": mid, "link": link, "emailed": emailed, "temp_password": temp_pw,
            "note": None if emailed else "SMTP not configured: share the link (and temporary password) with the candidate yourself."}


@router.get("/api/meetings")
def list_meetings(request: Request, u=Depends(auth.current_user)):
    col = "hr_id" if u["role"] == "hr" else "candidate_id"
    with connect() as c:
        rows = c.execute(f"""SELECT m.*, cu.name cname, cu.email cemail, hu.name hname FROM meetings m
            JOIN users cu ON cu.id=m.candidate_id JOIN users hu ON hu.id=m.hr_id
            WHERE m.{col}=? ORDER BY m.start_utc DESC LIMIT 200""", (u["id"],)).fetchall()
    base = _public_url(request)
    return [_row(r, base_url=base) for r in rows]


@router.delete("/api/meetings/{mid}", dependencies=[Depends(auth.same_origin)])
def cancel(mid: str, hr=Depends(auth.require_hr)):
    with connect() as c:
        n = c.execute("UPDATE meetings SET cancelled=1 WHERE id=? AND hr_id=?", (mid, hr["id"])).rowcount
    if not n:
        raise HTTPException(404, "Not found")
    log_event(mid, hr["id"], "cancelled")
    return {"ok": True}


@router.post("/api/meetings/{mid}/end", dependencies=[Depends(auth.same_origin)])
async def end_meeting(mid: str, hr=Depends(auth.require_hr)):
    """Ends the meeting and immediately expires the interview link."""
    with connect() as c:
        n = c.execute("UPDATE meetings SET ended_utc=? WHERE id=? AND hr_id=?", (now().isoformat(), mid, hr["id"])).rowcount
    if not n:
        raise HTTPException(404, "Meeting not found")
    log_event(mid, hr["id"], "ended", "hr_ended_meeting")

    # If any peers are currently connected via WebSocket, inform them and disconnect
    room = ROOMS.get(mid, {})
    for role, ws in list(room.items()):
        try:
            await ws.send_json({"type": "meeting_ended", "message": "The interviewer has concluded this session. This meeting link is now expired."})
            await ws.close(code=4401)
        except Exception:
            pass
    ROOMS.pop(mid, None)
    return {"ok": True, "ended": True}


def _meeting_for(mid: str, u):
    with connect() as c:
        m = c.execute("""SELECT m.*, cu.name cname, hu.name hname FROM meetings m
            JOIN users cu ON cu.id=m.candidate_id JOIN users hu ON hu.id=m.hr_id WHERE m.id=?""", (mid,)).fetchone()
    if not m or u["id"] not in (m["hr_id"], m["candidate_id"]):
        raise HTTPException(404, "Meeting not found")  # same answer for 'not yours' and 'doesn't exist'
    return m


def _window_error(m) -> str | None:
    if m["cancelled"]:
        return "This meeting was cancelled."
    if "ended_utc" in m.keys() and m["ended_utc"]:
        return "This interview has been ended by the interviewer and the link has expired."
    start = datetime.fromisoformat(m["start_utc"])
    if now() < start - timedelta(minutes=JOIN_EARLY_MIN):
        return f"Too early. You can join from {(start - timedelta(minutes=JOIN_EARLY_MIN)).strftime('%H:%M UTC on %d %b')}."
    # Automatically expire once the duration (e.g. 30 or 90 mins) has elapsed
    if now() > start + timedelta(minutes=m["duration_min"]):
        return "This meeting link has expired as the scheduled duration has ended."
    return None


@router.get("/api/meetings/{mid}/info")
def meeting_info(mid: str, u=Depends(auth.current_user)):
    m = _meeting_for(mid, u)
    ice = [{"urls": ICE}] if ICE else []
    if TURN_USER and ICE:
        ice = [{"urls": [i for i in ICE if i.startswith("turn")], "username": TURN_USER, "credential": TURN_PASS},
               {"urls": [i for i in ICE if i.startswith("stun")]}]
    return {"id": mid, "title": m["title"], "role": u["role"], "me": u["name"],
            "other": m["cname"] if u["role"] == "hr" else m["hname"], "start_utc": m["start_utc"],
            "duration_min": m["duration_min"], "join_error": _window_error(m), "iceServers": ice,
            "must_change": bool(u["must_change"])}


# ---------- signaling ----------
ROOMS: dict[str, dict[str, WebSocket]] = {}
RELAY = {"offer", "answer", "ice", "bye"}


@router.websocket("/ws/meet/{mid}")
async def ws_meet(ws: WebSocket, mid: str):
    origin, host = ws.headers.get("origin"), ws.headers.get("host")
    if origin and origin.split("://", 1)[-1] != host:
        return await ws.close(code=4403)
    u = auth.user_from_token(ws.cookies.get(auth.COOKIE))
    try:
        m = _meeting_for(mid, u) if u else None
    except HTTPException:
        m = None
    if not m or _window_error(m):
        return await ws.close(code=4401)
    role = u["role"]
    await ws.accept()
    room = ROOMS.setdefault(mid, {})
    old = room.get(role)
    if old:  # same role reconnecting (refresh): replace the stale socket
        try:
            await old.close(code=4000)
        except Exception:
            pass
    room[role] = ws
    other = "candidate" if role == "hr" else "hr"
    log_event(mid, u["id"], "joined", role)
    await ws.send_json({"type": "peers", "present": [r for r in room if r != role]})
    if other in room:
        await room[other].send_json({"type": "peer_joined", "role": role})
    try:
        while True:
            msg = json.loads(await ws.receive_text())
            t = msg.get("type")
            if t in RELAY and other in room:
                await room[other].send_json(msg)
            elif t == "chat":
                text = str(msg.get("text", "")).strip()[:1000]
                if text and other in room:
                    await room[other].send_json({
                        "type": "chat",
                        "text": text,
                        "sender": u["name"],
                        "role": role,
                        "at": now().isoformat(),
                    })
            elif t == "permission" and role == "hr":
                allow = bool(msg.get("allow_search", False))
                log_event(mid, u["id"], "search_allowed" if allow else "search_locked")
                if "candidate" in room:
                    await room["candidate"].send_json({"type": "permission", "allow_search": allow})
            elif t == "event" and role == "candidate":
                name = str(msg.get("name", ""))[:40]
                if name in {"consent_given", "screen_started", "screen_stopped", "screen_not_entire", "camera_stopped", "tab_left", "tab_returned"}:
                    log_event(mid, u["id"], name, str(msg.get("detail", "")))
                    if "hr" in room:
                        await room["hr"].send_json({"type": "event", "name": name, "detail": msg.get("detail", ""),
                                                    "at": now().isoformat()})
    except (WebSocketDisconnect, ValueError):
        pass
    finally:
        if room.get(role) is ws:
            del room[role]
            log_event(mid, u["id"], "left", role)
            if other in room:
                try:
                    await room[other].send_json({"type": "peer_left", "role": role})
                except Exception:
                    pass
        if not room:
            ROOMS.pop(mid, None)


@router.get("/api/meetings/{mid}/events")
def events(mid: str, hr=Depends(auth.require_hr)):
    _meeting_for(mid, hr)
    with connect() as c:
        rows = c.execute("SELECT name, detail, created_utc FROM meeting_events WHERE meeting_id=? ORDER BY created_utc", (mid,)).fetchall()
    return [dict(r) for r in rows]


@router.post("/api/meetings/{mid}/verify-snapshot")
def verify_snapshot(mid: str, file: UploadFile = File(...), hr=Depends(auth.require_hr)):
    _meeting_for(mid, hr)
    data = file.file.read(5 * 1024 * 1024)
    if not data:
        raise HTTPException(400, "Empty snapshot")
    scores = gate_model.detector.predict(data, "face")
    if not scores:
        scores = gate_model.detector.predict(data, "auto")
    ela_score, _ = gate_model.ela(data)
    fake_prob = max(scores.values()) if scores else None
    detail = f"fake={round(fake_prob * 100, 1)}% ela={round(ela_score, 3)}" if fake_prob is not None else "no_model"
    log_event(mid, hr["id"], "face_check", detail)
    return {"ml_loaded": gate_model.detector.available, "models": gate_model.detector.loaded(),
            "model_scores": scores, "fake_prob": fake_prob, "ela_score": round(ela_score, 4)}


class ProctorEventIn(BaseModel):
    name: str = Field(min_length=1, max_length=40)
    detail: str = Field("", max_length=200)


@router.post("/api/meetings/{mid}/proctor-event")
def proctor_event(mid: str, body: ProctorEventIn, hr=Depends(auth.require_hr)):
    _meeting_for(mid, hr)
    log_event(mid, hr["id"], body.name, body.detail)
    return {"ok": True}


@router.get("/api/meet/search")
def in_app_search(q: str, u=Depends(auth.current_user)):
    q = q.strip()[:200]
    if not q:
        return {"query": q, "results": []}
    import html as html_mod
    import re
    import urllib.parse
    import httpx
    try:
        r = httpx.post(
            "https://html.duckduckgo.com/html/",
            data={"q": q},
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
            timeout=10,
            follow_redirects=True,
        )
        body = r.text
    except Exception as e:
        raise HTTPException(502, f"Search unavailable: {e}")
    results = []
    links = re.findall(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', body, re.S)
    snips = re.findall(r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>', body, re.S)
    strip_tags = lambda s: html_mod.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    for i, (href, title) in enumerate(links[:8]):
        if "uddg=" in href:
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
            href = qs.get("uddg", [href])[0]
        results.append({
            "title": strip_tags(title),
            "url": href,
            "snippet": strip_tags(snips[i]) if i < len(snips) else "",
        })
    return {"query": q, "results": results}


@router.get("/api/meet/proxy")
def in_app_proxy(url: str, u=Depends(auth.current_user)):
    """Safe reverse proxy for in-app browser viewer inside interview UI."""
    import urllib.parse
    import httpx
    from fastapi.responses import Response

    url = url.strip()
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HTTPException(400, "Invalid URL")

    # Disallow internal loopback or private ranges
    host = parsed.hostname or ""
    if host in ("localhost", "127.0.0.1", "0.0.0.0") or host.startswith("192.168.") or host.startswith("10."):
        raise HTTPException(403, "Private network targets not allowed")

    try:
        with httpx.Client(timeout=15.0, follow_redirects=True) as client:
            resp = client.get(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                },
            )
            content_type = resp.headers.get("content-type", "text/html")
            content = resp.content

            # If HTML, rewrite base tag so assets resolve correctly
            if "text/html" in content_type:
                base_tag = f'<base href="{url}"><script>window.addEventListener("beforeunload",function(){{}});</script>'.encode("utf-8")
                if b"<head>" in content:
                    content = content.replace(b"<head>", b"<head>" + base_tag, 1)
                elif b"<HEAD>" in content:
                    content = content.replace(b"<HEAD>", b"<HEAD>" + base_tag, 1)
                else:
                    content = base_tag + content

            response_headers = {
                "Content-Type": content_type,
                # Strip frame blockers so candidate can view in-app
                "Access-Control-Allow-Origin": "*",
            }
            return Response(content=content, status_code=resp.status_code, headers=response_headers)
    except Exception as e:
        raise HTTPException(502, f"Failed to load web page: {e}")
