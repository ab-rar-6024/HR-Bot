import html

LOGO_SVG = """<svg class="brand-logo-svg" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M50 10L16 24V48C16 70 30.5 87.5 50 94C69.5 87.5 84 70 84 48V24L50 10Z" fill="#2E4156" stroke="#C0C8CA" stroke-width="6" stroke-linejoin="round"/>
  <path d="M35 50L45 60L66 39" stroke="#D4D8DD" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

def render_sidebar(active_page="hr", user_name="HR Officer"):
    safe_name = html.escape(str(user_name or ''))
    return f"""<aside class="sidebar">
  <div class="sidebar-header">
   {LOGO_SVG}
   <div>
    <div class="sidebar-brand">ProofyX VerifyOps</div>
    <div class="mut" style="font-size:11.5px">Enterprise Portal</div>
   </div>
  </div>
  <nav class="sidebar-nav">
   <a class="nav-item {'active' if active_page=='hr' else ''}" href="/hr">Interview Sessions</a>
   <a class="nav-item {'active' if active_page=='history' else ''}" href="/history">Call History</a>
   <a class="nav-item {'active' if active_page=='verify' else ''}" href="/verify">ML Deepfake Gate</a>
   <a class="nav-item {'active' if active_page=='review' else ''}" href="/review">Review Queue</a>
   <a class="nav-item" href="/docs" target="_blank">API Documentation</a>
   <a class="nav-item {'active' if active_page=='about' else ''}" href="/about" style="margin-top:auto">About Us</a>
  </nav>
  <div class="sidebar-footer">
   <div class="user-profile-row">
    <div class="user-avatar">HR</div>
    <div style="min-width:0;flex:1">
     <div id="meName" style="font-weight:600;font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{safe_name}</div>
     <div class="mut" style="font-size:11.5px">Administrator</div>
    </div>
   </div>
   <button type="button" class="logout-btn-full" onclick="logout()">Sign Out</button>
  </div>
 </aside>"""

STYLE = """<style>
:root{
  --bg:#1A2D42;--fg:#ffffff;
  --surface:#2E4156;--surface-sub:#243548;
  --bd:#526880;--bd-focus:#ffffff;--bd2:#6b84a0;
  --pri:#ffffff;--pri-h:#e2e8f0;--pri-light:rgba(255,255,255,.16);--pri-soft:rgba(255,255,255,.08);
  --cyan:#ffffff;--cyan-dark:#D4D8DD;
  --red:#f87171;--red-light:rgba(248,113,113,.18);
  --grn:#4ade80;--grn-light:rgba(74,222,128,.18);
  --amb:#fbbf24;--amb-light:rgba(251,191,36,.18);
  --mut:#cbd5e1;--mut-light:#e2e8f0;
  --sh:0 2px 6px rgba(10,18,28,.35);
  --sh-lg:0 10px 25px rgba(10,18,28,.5);
}
*{box-sizing:border-box}
body{
  margin:0;min-height:100vh;background:var(--bg);color:var(--fg);
  font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Inter,sans-serif;
  -webkit-font-smoothing:antialiased;
}
a{color:inherit;text-decoration:none}
.app-layout{display:flex;min-height:100vh}
.sidebar{
  width:260px;background:var(--surface);border-right:1px solid var(--bd);
  display:flex;flex-direction:column;flex-shrink:0;position:sticky;top:0;height:100vh;z-index:30;
}
.sidebar-header{height:60px;padding:0 20px;border-bottom:1px solid var(--bd);display:flex;align-items:center;gap:12px}
.brand-logo-svg{width:34px;height:34px;flex-shrink:0}
.sidebar-brand{font-weight:700;font-size:15px;color:var(--pri-h);letter-spacing:-.01em}
.sidebar-nav{padding:14px 10px;flex:1;display:flex;flex-direction:column;gap:4px}
.nav-item{
  display:flex;align-items:center;gap:10px;padding:9px 14px;border-radius:8px;
  font-size:13.5px;font-weight:500;color:var(--mut);transition:all .15s;
}
.nav-item:hover{background:var(--surface-sub);color:var(--pri)}
.nav-item.active{background:var(--pri-light);color:var(--pri);font-weight:600;border:1px solid rgba(56,189,248,.3)}
.sidebar-footer{padding:16px;border-top:1px solid var(--bd);display:flex;flex-direction:column;gap:12px}
.user-profile-row{display:flex;align-items:center;gap:10px}
.user-avatar{
  width:32px;height:32px;border-radius:50%;background:var(--pri-light);border:1px solid var(--bd-focus);
  display:flex;align-items:center;justify-content:center;color:var(--pri);font-weight:700;font-size:13px;flex-shrink:0;
}
.logout-btn-full{
  width:100%;padding:8px 12px;background:var(--surface-sub);border:1px solid var(--bd);border-radius:8px;
  color:var(--red);font-size:12.5px;font-weight:600;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:6px;transition:all .15s;
}
.logout-btn-full:hover{background:var(--red-light);border-color:rgba(185,28,28,.3)}
.main-content{flex:1;min-width:0;display:flex;flex-direction:column}
.topbar{
  height:60px;background:var(--surface);border-bottom:1px solid var(--bd);
  display:flex;align-items:center;justify-content:space-between;padding:0 28px;position:sticky;top:0;z-index:20;
}
.content-body{padding:28px;max-width:1160px;width:100%}
.wrap{max-width:1120px;margin:0 auto;padding:24px 20px}
.card{
  background:var(--surface);border:1px solid var(--bd);border-radius:12px;
  padding:22px;margin-bottom:20px;box-shadow:var(--sh);
}
h1{font-size:22px;font-weight:700;margin:0 0 6px;color:var(--fg);letter-spacing:-.02em}
h2{font-size:16px;font-weight:600;margin:0 0 14px;color:var(--fg);letter-spacing:-.01em}
label{display:block;font-size:12px;font-weight:600;color:var(--mut);margin:12px 0 6px;letter-spacing:.02em}
input,select{
  width:100%;padding:10px 12px;border:1px solid var(--bd);border-radius:8px;
  background:var(--surface);color:var(--fg);font:inherit;transition:border-color .15s,box-shadow .15s;
}
input:focus,select:focus{outline:none;border-color:var(--pri);box-shadow:0 0 0 3px rgba(14,165,233,.18)}
button{
  padding:9px 16px;border:1px solid transparent;border-radius:8px;
  background:var(--pri);color:#1A2D42;font:inherit;font-weight:600;cursor:pointer;
  display:inline-flex;align-items:center;justify-content:center;gap:6px;
  transition:all .15s;box-shadow:var(--sh);
}
button:hover:not(:disabled){background:var(--pri-h);box-shadow:var(--sh-lg)}
button.sec{
  background:var(--surface);color:var(--fg);border:1px solid var(--bd);box-shadow:var(--sh);
}
button.sec:hover:not(:disabled){background:var(--surface-sub);border-color:var(--bd2)}
button.red{background:var(--red);color:#fff}
button.red:hover:not(:disabled){background:#991b1b}
button.sm{padding:6px 12px;font-size:12.5px;border-radius:6px}
button:disabled{opacity:.55;cursor:not-allowed}
.row{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:768px){.row{grid-template-columns:1fr}}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:20px}@media(max-width:768px){.kpis{grid-template-columns:1fr}}
.kpi{
  background:var(--surface);border:1px solid var(--bd);border-radius:12px;
  padding:18px 20px;box-shadow:var(--sh);
}
.kpi .v{font-size:26px;font-weight:700;margin-top:6px;color:var(--pri)}
.mut{color:var(--mut);font-size:13px}
.err{color:var(--red);font-size:13.5px;margin:10px 0 0;font-weight:500}
.ok{color:var(--grn);font-size:13.5px;margin:10px 0 0}
.notice{
  background:var(--pri-soft);border:1px solid var(--bd-focus);border-left:4px solid var(--pri);
  border-radius:8px;padding:12px 14px;margin-top:14px;font-size:13.5px;color:var(--fg);
}
.pill{
  display:inline-flex;align-items:center;gap:5px;padding:3px 10px;border-radius:99px;font-size:12px;font-weight:600;
  background:var(--surface-sub);border:1px solid var(--bd);color:var(--fg);white-space:nowrap;
}
.pill.g{background:var(--grn-light);color:var(--grn);border-color:rgba(21,128,61,.3)}
.pill.r{background:var(--red-light);color:var(--red);border-color:rgba(185,28,28,.3)}
.pill.a{background:var(--amb-light);color:var(--amb);border-color:rgba(180,83,9,.3)}
.pill.b{background:var(--pri-light);color:var(--pri);border-color:var(--bd-focus)}
table{width:100%;border-collapse:collapse}
td,th{text-align:left;padding:12px 12px;border-bottom:1px solid var(--bd);font-size:13.5px;vertical-align:middle}
th{font-size:11.5px;text-transform:uppercase;letter-spacing:.04em;color:var(--mut);font-weight:600;background:var(--surface-sub)}
tr:hover td{background:var(--surface-sub)}
code{background:var(--surface-sub);border:1px solid var(--bd);padding:2px 6px;border-radius:6px;word-break:break-all;font-size:12.5px;color:var(--pri)}
.actions{display:flex;gap:6px;justify-content:flex-end;flex-wrap:wrap}
.mob-menu-btn{display:none;padding:6px 10px;font-size:13px;background:var(--surface-sub);color:var(--fg);border:1px solid var(--bd);border-radius:6px;cursor:pointer}
@media(max-width:860px){
  .mob-menu-btn{display:inline-flex;align-items:center;gap:6px}
  .sidebar{display:none;position:fixed;left:0;top:0;bottom:0;z-index:100;box-shadow:var(--sh-lg)}
  .sidebar.open{display:flex}
  .topbar{padding:0 14px}
  .content-body{padding:16px}
}
</style>"""

JS_COMMON = """
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
window.addEventListener('DOMContentLoaded',()=>{
  const sb=document.querySelector('.sidebar'),tb=document.querySelector('.topbar');
  if(sb&&tb){
    const btn=document.createElement('button');
    btn.type='button';btn.className='mob-menu-btn';btn.textContent='Menu';
    btn.onclick=()=>sb.classList.toggle('open');
    tb.insertBefore(btn,tb.firstChild);
    document.addEventListener('click',e=>{if(sb.classList.contains('open')&&!sb.contains(e.target)&&e.target!==btn)sb.classList.remove('open')});
  }
});
async function api(path,opt={}){
  const o={credentials:'same-origin',...opt,headers:{...(opt.body?{'Content-Type':'application/json'}:{}),...(opt.headers||{})}};
  if(opt.body&&typeof opt.body!=='string')o.body=JSON.stringify(opt.body);
  const r=await fetch(path,o);let d=null;try{d=await r.json()}catch(e){}
  if(!r.ok){const m=d&&d.detail?(typeof d.detail==='string'?d.detail:JSON.stringify(d.detail)):('Error '+r.status);const e=new Error(m);e.status=r.status;throw e}
  return d}
async function logout(){try{await api('/api/auth/logout',{method:'POST'})}catch(e){}location='/login'}
const fmt=iso=>new Date(iso).toLocaleString([], {dateStyle:'medium',timeStyle:'short'});
async function copyText(txt,btn){
  try{await navigator.clipboard.writeText(txt);if(btn){const old=btn.textContent;btn.textContent='Copied!';setTimeout(()=>btn.textContent=old,1500)}}
  catch(e){prompt('Copy this:',txt)}
}
function isCompleted(m){
  if(m.cancelled || m.ended_utc) return true;
  if(m.active_roles&&m.active_roles.length) return false;
  const now=Date.now(), st=new Date(m.start_utc).getTime(), en=st+(m.duration_min+60)*60000;
  return now>en;
}
function statusBadge(m){
  if(m.cancelled) return '<span class="pill r">Cancelled</span>';
  if(m.ended_utc) return '<span class="pill">Completed</span>';
  const now=Date.now(), st=new Date(m.start_utc).getTime(), en=st+(m.duration_min+60)*60000, early=st-15*60000;
  if(m.active_roles&&m.active_roles.length) return '<span class="pill g">Live ('+esc(m.active_roles.join(', '))+')</span>';
  if(now>=early && now<=en) return '<span class="pill b">Ready to join</span>';
  if(now<early) return '<span class="pill a">Upcoming</span>';
  return '<span class="pill">Ended</span>';
}
"""

HOME = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ProofyX VerifyOps - Enterprise Anti-Deepfake Interview Platform</title>{STYLE}
<style>
:root{{
  --bg:#1D3557;--fg:#ffffff;
  --surface:#27446b;--surface-sub:#213b5e;
  --bd:#456990;--bd-focus:#B8D4EE;--bd2:#5a80a8;
  --pri:#B8D4EE;--pri-h:#FADCD5;--pri-light:rgba(184,212,238,.16);--pri-soft:rgba(184,212,238,.08);
  --blush:#FADCD5;--peri:#A8B9D9;
  --mut:#A8B9D9;--mut-light:#B8D4EE;
}}
html{{scroll-behavior:smooth}}
.site-nav{{position:sticky;top:0;z-index:50;background:rgba(29,53,87,.92);backdrop-filter:blur(12px);border-bottom:1px solid var(--bd);height:64px;display:flex;align-items:center;justify-content:space-between;padding:0 32px}}
.hero-sec{{position:relative;overflow:hidden;padding:72px 24px 56px;background:radial-gradient(ellipse 80% 50% at 50% -10%,rgba(184,212,238,.18),transparent)}}
.hero-grid{{max-width:1120px;margin:0 auto;display:grid;grid-template-columns:1.15fr .85fr;gap:36px;align-items:center}}
.hero-pill{{display:inline-flex;align-items:center;gap:8px;padding:6px 14px;border-radius:99px;background:var(--surface);border:1px solid var(--bd);color:var(--blush);font-size:12px;font-weight:600;letter-spacing:.05em;text-transform:uppercase;margin-bottom:18px}}
.hero-sec h1{{font-size:44px;line-height:1.12;margin:0 0 18px;color:var(--fg);letter-spacing:-.03em;font-weight:800}}
.hero-sec p{{font-size:16px;line-height:1.65;color:var(--peri);margin:0 0 28px}}
.hero-cta{{display:flex;gap:12px;flex-wrap:wrap}}
.hero-visual{{background:var(--surface);border:1px solid var(--bd);border-radius:16px;padding:20px;box-shadow:var(--sh-lg)}}
.sec-box{{max-width:1120px;margin:0 auto;padding:56px 24px}}
.sec-head{{text-align:center;max-width:640px;margin:0 auto 36px}}
.sec-head h2{{font-size:28px;margin:0 0 10px;color:var(--fg);letter-spacing:-.02em}}
.sec-head p{{margin:0;color:var(--peri);font-size:15px}}
.grid-3{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}}
.grid-2{{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}}
@media(max-width:860px){{.hero-grid{{grid-template-columns:1fr}}.hero-sec h1{{font-size:30px}}.grid-3,.grid-2{{grid-template-columns:1fr}}.site-nav{{padding:0 16px}}}}
.pro-card{{background:var(--surface);border:1px solid var(--bd);border-radius:14px;padding:24px;box-shadow:var(--sh)}}
.num-tag{{display:inline-block;font-size:11.5px;font-weight:700;color:#1D3557;background:var(--blush);padding:3px 10px;border-radius:6px;margin-bottom:12px;letter-spacing:.05em}}
.pro-card h3{{margin:0 0 8px;font-size:17px;color:var(--fg)}}
.pro-card p{{margin:0;color:var(--peri);font-size:13.5px;line-height:1.65}}
details.faq-item{{background:var(--surface);border:1px solid var(--bd);border-radius:10px;padding:16px 20px;margin-bottom:12px}}
details.faq-item summary{{cursor:pointer;font-weight:600;color:var(--fg);font-size:15px;list-style:none}}
details.faq-item p{{margin:10px 0 0;color:var(--peri);font-size:13.5px;line-height:1.6}}
.site-foot{{border-top:1px solid var(--bd);background:var(--surface-sub);padding:36px 24px;text-align:center;color:var(--peri);font-size:13px}}
</style></head><body>
<header class="site-nav">
 <div style="display:flex;align-items:center;gap:12px">
  {LOGO_SVG}
  <div>
   <div style="font-weight:700;font-size:16px;color:var(--fg)">ProofyX VerifyOps</div>
   <div style="font-size:11px;color:var(--peri)">Enterprise HR Verification</div>
  </div>
 </div>
 <nav style="display:flex;align-items:center;gap:20px;flex-wrap:wrap">
  <a href="#about" class="mut" style="font-size:13.5px;font-weight:500">About Us</a>
  <a href="#platform" class="mut" style="font-size:13.5px;font-weight:500">Platform</a>
  <a href="#how-to-use" class="mut" style="font-size:13.5px;font-weight:500">How to Use</a>
  <a href="#faq" class="mut" style="font-size:13.5px;font-weight:500">FAQ</a>
  <a href="/login"><button class="sm" style="padding:8px 18px">Sign In</button></a>
 </nav>
</header>

<section class="hero-sec">
 <div class="hero-grid">
  <div>
   <div class="hero-pill">AI Authenticity Checker Ecosystem</div>
   <h1>The Standard for Deepfake-Proof Live Interviews</h1>
   <p>
    Eliminate candidate impersonation, AI digital avatars, and hidden assistance. ProofyX VerifyOps delivers real-time biometric telemetry, enforced screen proctoring, and cryptographically signed audit trails.
   </p>
   <div class="hero-cta">
    <a href="/login"><button style="padding:12px 26px;font-size:14.5px">Launch Workspace</button></a>
    <a href="#how-to-use"><button class="sec" style="padding:12px 26px;font-size:14.5px">How It Works</button></a>
   </div>
  </div>
  <div class="hero-visual">
   <svg viewBox="0 0 420 260" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block">
    <rect width="420" height="260" rx="10" fill="#1D3557"/>
    <rect x="16" y="16" width="250" height="170" rx="8" fill="#27446b" stroke="#456990"/>
    <circle cx="141" cy="86" r="34" stroke="#B8D4EE" stroke-width="2" stroke-dasharray="4 4"/>
    <circle cx="141" cy="78" r="14" fill="#B8D4EE" fill-opacity="0.25" stroke="#B8D4EE" stroke-width="2"/>
    <path d="M115 124C115 110 127 102 141 102C155 102 167 110 167 124" stroke="#B8D4EE" stroke-width="2" stroke-linecap="round"/>
    <rect x="24" y="24" width="84" height="20" rx="4" fill="#1D3557" stroke="#FADCD5"/>
    <text x="34" y="38" fill="#FADCD5" font-size="10" font-family="sans-serif" font-weight="bold">LIVE SHIELD</text>
    <rect x="278" y="16" width="126" height="80" rx="8" fill="#27446b" stroke="#456990"/>
    <text x="290" y="38" fill="#B8D4EE" font-size="10" font-family="sans-serif" font-weight="bold">FACE ML</text>
    <text x="290" y="60" fill="#ffffff" font-size="16" font-family="sans-serif" font-weight="bold">99.4% Real</text>
    <text x="290" y="78" fill="#A8B9D9" font-size="10" font-family="sans-serif">Eye Gaze: Centered</text>
    <rect x="278" y="106" width="126" height="80" rx="8" fill="#27446b" stroke="#456990"/>
    <text x="290" y="128" fill="#FADCD5" font-size="10" font-family="sans-serif" font-weight="bold">PROCTORING</text>
    <text x="290" y="150" fill="#ffffff" font-size="13" font-family="sans-serif" font-weight="bold">Fullscreen Lock</text>
    <text x="290" y="168" fill="#A8B9D9" font-size="10" font-family="sans-serif">Entire Screen Active</text>
    <rect x="16" y="198" width="388" height="46" rx="8" fill="#27446b" stroke="#456990"/>
    <text x="30" y="225" fill="#B8D4EE" font-size="12" font-family="sans-serif" font-weight="bold">Ed25519 Signed Audit Vault &bull; 720p HD WebRTC Stream</text>
   </svg>
  </div>
 </div>
</section>

<section id="about" class="sec-box" style="padding-bottom:24px">
 <div class="sec-head">
  <h2>About Us</h2>
  <p>HR Bot (ProofyX VerifyOps) is a specialized child module of the AI Authenticity Checker ecosystem.</p>
 </div>
 <div class="pro-card" style="border-left:4px solid var(--blush);display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap;margin-bottom:20px">
  <div>
   <h3 style="margin:0 0 6px">Part of the AI Authenticity Checker Ecosystem</h3>
   <p style="margin:0">Extending enterprise deepfake and media-forensic capabilities into live recruitment and candidate verification.</p>
  </div>
  <div style="display:flex;gap:12px;flex-wrap:wrap">
   <a href="https://proofyx.vercel.app/" target="_blank" rel="noopener noreferrer"><button class="sm">Visit ProofyX Web App</button></a>
   <a href="https://github.com/ab-rar-6024/ai-authenticity-checker" target="_blank" rel="noopener noreferrer"><button class="sec sm">GitHub Repository</button></a>
  </div>
 </div>
 <div class="grid-3">
  <div class="pro-card"><h3>Muhammed Sayeedur Rahman</h3><p>CEO</p></div>
  <div class="pro-card"><h3>Mohamed Abrar</h3><p>Creator &amp; Developer</p></div>
  <div class="pro-card"><h3>Mohamed Shahid</h3><p>Creator &amp; Developer</p></div>
 </div>
</section>

<section id="platform" class="sec-box" style="padding-bottom:24px">
 <div class="sec-head">
  <h2>The Platform</h2>
  <p>Every layer of the interview and document pipeline is monitored and cryptographically verifiable.</p>
 </div>
 <div class="grid-2">
  <div class="pro-card">
   <span class="num-tag">01</span>
   <h3>Real-Time Interview Shield</h3>
   <p>Continuous facial landmark telemetry, voice spectrographic frequency analysis (120–3800 Hz), and pupil gaze tracking to detect AI avatars and virtual cameras.</p>
  </div>
  <div class="pro-card">
   <span class="num-tag">02</span>
   <h3>Fullscreen &amp; Tab Lockout</h3>
   <p>Automatically locks the interview room in fullscreen and triggers an immediate proctoring violation overlay if tab switching or screen-share stop occurs.</p>
  </div>
  <div class="pro-card">
   <span class="num-tag">03</span>
   <h3>Multi-Modal ONNX Deepfake Gate</h3>
   <p>Run neural deepfake classifiers across face, scene, and document uploads with Error Level Analysis (ELA) and Grad-CAM visual heatmaps.</p>
  </div>
  <div class="pro-card">
   <span class="num-tag">04</span>
   <h3>Cryptographic Evidence Vault</h3>
   <p>Every verification outcome is sealed with an Ed25519 digital signature and chained through SHA-256 audit logs for regulatory compliance.</p>
  </div>
 </div>
</section>

<section id="how-to-use" class="sec-box" style="padding-bottom:24px">
 <div class="sec-head">
  <h2>How to Use It</h2>
  <p>Three simple steps from HR onboarding to verified candidate interviews.</p>
 </div>
 <div class="grid-3">
  <div class="pro-card">
   <span class="num-tag">STEP 01</span>
   <h3>Sign In or Register HR</h3>
   <p>Click Sign In to access the HR Dashboard, or submit a New HR Registration with your company proof document for instant admin review.</p>
  </div>
  <div class="pro-card">
   <span class="num-tag">STEP 02</span>
   <h3>Schedule &amp; Invite Candidate</h3>
   <p>Create an interview session in HR Operations. The system dispatches single-session credentials and a secure room link to the candidate.</p>
  </div>
  <div class="pro-card">
   <span class="num-tag">STEP 03</span>
   <h3>Conduct &amp; Audit Live</h3>
   <p>Candidates join on a laptop with mandatory entire-screen sharing and fullscreen lock while HR monitors Face ML, Eye Tracking, and Live Chat.</p>
  </div>
 </div>
</section>

<section id="faq" class="sec-box">
 <div class="sec-head">
  <h2>Frequently Asked Questions</h2>
  <p>Common questions about security, browser requirements, and verification.</p>
 </div>
 <details class="faq-item">
  <summary>Can candidates join an interview from a mobile phone?</summary>
  <p>No. While the website and HR dashboard work on mobile, the live interview room enforces Laptop or Desktop access because entire-screen sharing and proctoring require desktop browsers.</p>
 </details>
 <details class="faq-item">
  <summary>What happens if a candidate switches tabs or stops screen sharing?</summary>
  <p>The session immediately logs a proctoring violation event to the HR feed and displays a fullscreen lockout overlay until the candidate returns to the interview.</p>
 </details>
 <details class="faq-item">
  <summary>How do new HR officers get access?</summary>
  <p>On the Sign In page, click "Create New HR Account", fill in your details, and upload a company proof document. Once approved by the admin, your account is activated.</p>
 </details>
</section>

<footer class="site-foot">
 <div style="color:var(--fg);font-weight:700;font-size:14px;margin-bottom:6px">ProofyX VerifyOps &mdash; Enterprise HR Verification Suite</div>
 <div>Created by <b>Muhammed Sayeedur Rahman</b> (CEO), <b>Mohamed Abrar</b>, and <b>Mohamed Shahid</b></div>
</footer>
</body></html>"""

LOGIN = f"""<!doctype html><html lang="en"><head><title>Sign in - ProofyX VerifyOps</title>{STYLE}</head><body style="background:var(--bg) url('/login-bg.jpg') center/cover no-repeat fixed;display:flex;align-items:center;justify-content:center;min-height:100vh">
<div style="width:100%;max-width:420px;padding:20px">
 <div style="text-align:center;margin-bottom:24px">
  <div style="display:inline-flex;align-items:center;justify-content:center;margin-bottom:12px">{LOGO_SVG}</div>
  <div style="font-size:20px;font-weight:700;color:var(--fg);letter-spacing:-.02em">ProofyX VerifyOps</div>
  <p class="mut" style="font-size:13px;margin:4px 0 0">Enterprise Candidate Evaluation Portal</p>
 </div>
 <div class="card" style="box-shadow:var(--sh-lg);border-color:var(--bd)">
  <h1 style="font-size:18px;margin-bottom:4px">Account Sign In</h1>
  <p class="mut" style="font-size:13px;margin:0 0 14px">Access your verified interview session.</p>
  <div id="joinHint" class="notice" hidden style="margin-top:0;margin-bottom:14px">You are signing in to join your scheduled interview call.</div>
  <form id="f">
   <label for="e">Work or Candidate Email</label>
   <input id="e" type="email" autocomplete="username" placeholder="you@company.com" required>
   <label for="p">Access Password</label>
   <input id="p" type="password" autocomplete="current-password" placeholder="Enter assigned password" required>
   <div id="np" hidden>
    <label for="n">Create New Password (min 10 characters)</label>
    <input id="n" type="password" autocomplete="new-password" minlength="10" placeholder="Set a secure password">
   </div>
   <p id="m" class="err" role="alert"></p>
   <button id="b" style="width:100%;margin-top:16px;padding:11px">Sign In to Workspace</button>
  </form>
  <div style="margin-top:16px;padding-top:14px;border-top:1px solid var(--bd);text-align:center">
   <button type="button" id="toggleRegBtn" class="sec sm" style="width:100%">Create New HR Account</button>
  </div>
  <form id="rf" hidden style="margin-top:14px">
   <h2 style="font-size:16px;margin-bottom:4px">New HR Registration</h2>
   <p class="mut" style="font-size:12.5px;margin:0 0 10px">Submit your details and company proof for admin approval.</p>
   <label for="rn">Full Name</label>
   <input id="rn" placeholder="e.g. Priya Sharma" required>
   <label for="rc">Company Name</label>
   <input id="rc" placeholder="e.g. Acme Corp" required>
   <label for="re">Company Email ID</label>
   <input id="re" type="email" placeholder="hr@company.com" required>
   <label for="rp">Password (min 6 characters)</label>
   <input id="rp" type="password" minlength="6" placeholder="Create password" required>
   <label for="rproof">Company Proof Document (ID / Offer / Letterhead - PDF, JPG, PNG)</label>
   <input id="rproof" type="file" accept=".pdf,image/*" required>
   <p id="rm" class="err" role="alert"></p>
   <button id="rb" type="submit" disabled style="width:100%;margin-top:14px;padding:11px">Submit HR Request</button>
  </form>
 </div>
</div>
<script>{JS_COMMON}
const next=new URLSearchParams(location.search).get('next');
const safeNext=next&&next.startsWith('/')&&!next.startsWith('//')?next:null;
if(safeNext&&safeNext.startsWith('/meet/')){{$('joinHint').hidden=false}}
let stage='login';
$('toggleRegBtn').onclick=()=>{{
 const showReg=$('rf').hidden;
 $('f').hidden=showReg;
 $('rf').hidden=!showReg;
 $('toggleRegBtn').textContent=showReg?'Back to Sign In':'Create New HR Account';
}};
function checkRegReady(){{
 const ok=$('rn').value.trim()&&$('rc').value.trim()&&$('re').value.trim()&&$('rp').value.length>=6&&$('rproof').files.length>0;
 $('rb').disabled=!ok;
}}
['rn','rc','re','rp','rproof'].forEach(id=>{{
 $(id).addEventListener('input',checkRegReady);
 $(id).addEventListener('change',checkRegReady);
}});
$('rf').addEventListener('submit',async ev=>{{
 ev.preventDefault();$('rm').textContent='';$('rb').disabled=true;
 try{{
  const fd=new FormData();
  fd.set('name',$('rn').value.trim());
  fd.set('company',$('rc').value.trim());
  fd.set('email',$('re').value.trim());
  fd.set('password',$('rp').value);
  fd.set('proof',$('rproof').files[0]);
  const r=await fetch('/api/hr-register',{{method:'POST',body:fd}});
  const d=await r.json();
  if(!r.ok)throw new Error(d.detail||('HTTP '+r.status));
  $('rm').className='ok';
  $('rm').textContent=d.message||'Submitted! Please wait for admin approval email.';
  $('rf').reset();
  checkRegReady();
 }}catch(e){{
  $('rm').className='err';
  $('rm').textContent=e.message;
  checkRegReady();
 }}
}});
$('f').addEventListener('submit',async ev=>{{ev.preventDefault();$('m').textContent='';$('b').disabled=true;
 try{{
  if(stage==='login'){{
   const r=await api('/api/auth/login',{{method:'POST',body:{{email:$('e').value,password:$('p').value}}}});
   if(r.must_change){{stage='change';$('np').hidden=false;$('n').required=true;$('b').textContent='Set password & continue';$('m').className='mut';$('m').textContent='First sign-in: please set your own password to continue.';$('n').focus();return}}
   location=safeNext||(r.role==='hr'?'/hr':'/my')
  }}else{{
   await api('/api/auth/change-password',{{method:'POST',body:{{new_password:$('n').value}}}});
   const me=await api('/api/me');location=safeNext||(me.role==='hr'?'/hr':'/my')
  }}
 }}catch(e){{$('m').className='err';$('m').textContent=e.message}}finally{{$('b').disabled=false}}}});
</script></body></html>"""

HR = f"""<!doctype html><html lang="en"><head><title>HR Operations - ProofyX VerifyOps</title>{STYLE}</head><body>
<div class="app-layout">
 {render_sidebar(active_page="hr")}

 <div class="main-content">
  <header class="topbar">
   <div style="display:flex;align-items:center;gap:12px">
    <h2 style="margin:0;font-size:15px;color:var(--fg)">Interview Dashboard</h2>
    <span class="pill b">HR Mode</span>
   </div>
   <div style="display:flex;align-items:center;gap:10px">
    <span id="tunnelStatusPill" class="pill g" style="display:none">&#9679; Live Tunnel</span>
    <button class="sec sm" onclick="load()">&#8635; Refresh</button>
   </div>
  </header>

  <main class="content-body">
   <div id="tunnelBanner" class="card" style="display:none;background:var(--pri-light);border-color:var(--bd-focus);padding:12px 16px;margin-bottom:16px;font-size:13px">
    <span style="font-weight:600;color:var(--pri)">Public Access URL:</span> <code id="activeTunnelLink"></code>
   </div>

   <div style="margin-bottom:20px">
    <h1 style="font-size:22px">Interview Operations</h1>
    <p class="mut" style="margin:4px 0 0">Schedule verified proctored meetings or launch instant evaluation rooms.</p>
   </div>

   <div class="kpis">
    <div class="kpi"><div class="mut">Live Active Sessions</div><div class="v" id="kLive">0</div></div>
    <div class="kpi"><div class="mut">Upcoming Scheduled</div><div class="v" id="kUp">0</div></div>
    <div class="kpi"><div class="mut">Total Meetings</div><div class="v" id="kTot">0</div></div>
   </div>

   <div class="card">
    <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:14px;border-bottom:1px solid var(--bd);padding-bottom:12px">
     <div>
      <h2 style="margin:0;font-size:15px">Schedule New Interview</h2>
      <div class="mut" style="font-size:12.5px">Sends automated email invitations with single-session credentials.</div>
     </div>
     <label style="display:inline-flex;align-items:center;gap:8px;margin:0;text-transform:none;font-size:13px;color:var(--fg);cursor:pointer">
      <input id="nowToggle" type="checkbox" checked style="width:auto"> Start immediately
     </label>
    </div>
    <form id="f">
     <div class="row">
      <div><label for="t">Interview Title</label><input id="t" required maxlength="120" placeholder="e.g. Senior Backend Engineer — Round 1"></div>
      <div><label for="dt">Date &amp; Time (Local)</label><input id="dt" type="datetime-local" required></div>
     </div>
     <div class="row">
      <div><label for="cn">Candidate Full Name</label><input id="cn" required maxlength="120" placeholder="e.g. Ravi Kumar"></div>
      <div><label for="ce">Candidate Email</label><input id="ce" type="email" required placeholder="ravi@example.com"></div>
     </div>
     <div class="row" style="align-items:end;margin-top:4px">
      <div><label for="du">Scheduled Duration</label><select id="du"><option value="30">30 minutes</option><option value="45">45 minutes</option><option value="60">60 minutes</option><option value="90">90 minutes</option></select></div>
      <div><button id="createBtn" style="width:100%">Create Meeting &amp; Dispatch Invite</button></div>
     </div>
     <div id="m" role="alert"></div>
    </form>
   </div>

   <div class="card">
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px">
     <div>
      <h2 style="margin:0;font-size:15px">Interview Call Registry</h2>
      <div class="mut" style="font-size:12.5px">Track real-time call states, active participants, and access links.</div>
     </div>
     <span class="mut" style="font-size:12px">&#9679; Auto-updates every 10s</span>
    </div>
    <div style="overflow-x:auto;border:1px solid var(--bd);border-radius:8px">
     <table><thead><tr><th>Schedule</th><th>Candidate</th><th>Position</th><th>Status</th><th style="text-align:right">Management</th></tr></thead><tbody id="l"></tbody></table>
    </div>
   </div>
  </main>
 </div>
</div>
<script>{JS_COMMON}
function setLocalNow(){{
  const d=new Date(Date.now()-new Date().getTimezoneOffset()*60000);
  $('dt').value=d.toISOString().slice(0,16);
}}
setLocalNow();
$('nowToggle').addEventListener('change',()=>{{if($('nowToggle').checked)setLocalNow()}});
(async()=>{{
 try{{
  const u=await api('/api/me');
  $('meName').textContent=u.name;
  if(location.hostname.includes('trycloudflare.com')){{
   $('tunnelBanner').style.display='block';
   $('activeTunnelLink').textContent=location.origin;
  }}
 }}catch(e){{}}
}})();

async function load(){{
 try{{
  const allMs=await api('/api/meetings');
  const ms=allMs.filter(m=>!isCompleted(m));
  const now=Date.now();
  let live=0,up=0;
  ms.forEach(m=>{{
   const st=new Date(m.start_utc).getTime(),en=st+(m.duration_min+60)*60000,early=st-15*60000;
   if((m.active_roles&&m.active_roles.length)||(now>=early&&now<=en))live++;
   else if(now<early)up++;
  }});
  $('kLive').textContent=live;$('kUp').textContent=up;$('kTot').textContent=allMs.length;
  $('l').innerHTML=ms.map(m=>`<tr>
   <td><strong>${{esc(fmt(m.start_utc))}}</strong><div class="mut">${{m.duration_min}} min</div></td>
   <td><strong>${{esc(m.candidate_name)}}</strong><div class="mut">${{esc(m.candidate_email)}}</div></td>
   <td>${{esc(m.title)}}</td>
   <td>${{statusBadge(m)}}</td>
   <td><div class="actions"><button class="sm" data-join="${{esc(m.id)}}">Join Now</button><button class="sec sm" data-copy="${{esc(m.link)}}">Copy Link</button><button class="sec sm red" data-cancel="${{esc(m.id)}}" style="border-color:transparent">Cancel</button></div></td>
  </tr>`).join('')||'<tr><td colspan=5 class="mut">No active or upcoming interviews. Completed calls are in <a href="/history" style="color:var(--pri);text-decoration:underline">Call History</a>.</td></tr>';
 }}catch(e){{if(e.status===401)location='/login';else $('l').innerHTML='<tr><td colspan=5 class="err">'+esc(e.message)+'</td></tr>'}}}}

$('l').addEventListener('click',async ev=>{{const b=ev.target.closest('button');if(!b)return;
 if(b.dataset.join)location='/meet/'+b.dataset.join;
 if(b.dataset.copy)copyText(b.dataset.copy,b);
 if(b.dataset.cancel&&confirm('Cancel this meeting?')){{await api('/api/meetings/'+b.dataset.cancel,{{method:'DELETE'}});load()}}}});

$('f').addEventListener('submit',async ev=>{{ev.preventDefault();const m=$('m');m.className='';m.innerHTML='';$('createBtn').disabled=true;
 if($('nowToggle').checked)setLocalNow();
 try{{
  const ce=$('ce').value,cn=$('cn').value,ti=$('t').value;
  const r=await api('/api/meetings',{{method:'POST',body:{{title:ti,candidate_name:cn,candidate_email:ce,start_utc:new Date($('dt').value).toISOString(),duration_min:+$('du').value}}}});
  const inviteText=`Interview: ${{ti}}\\nLink: ${{r.link}}\\nEmail: ${{ce}}`+(r.temp_password?`\\nTemporary Password: ${{r.temp_password}}`:'');
  m.className='notice';
  m.innerHTML=`<div><strong>Meeting ready!</strong> ${{r.emailed?'Invitation emailed to candidate.':esc(r.note||'')}}</div>
   <div style="margin-top:8px">Link: <code>${{esc(r.link)}}</code></div>`
   +(r.temp_password?`<div style="margin-top:4px">Temp password (shown once): <code>${{esc(r.temp_password)}}</code></div>`:'')
   +`<div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap">
    <button type="button" class="sm" onclick="location='/meet/${{esc(r.id)}}'">Open Room Now</button>
    <button type="button" class="sec sm" id="cpLinkBtn">Copy Link</button>
    <button type="button" class="sec sm" id="cpInvBtn">Copy Full Invite</button>
   </div>`;
  $('cpLinkBtn').onclick=()=>copyText(r.link,$('cpLinkBtn'));
  $('cpInvBtn').onclick=()=>copyText(inviteText,$('cpInvBtn'));
  ev.target.reset();$('nowToggle').checked=true;setLocalNow();load();
 }}catch(e){{m.className='err';m.textContent=e.message}}finally{{$('createBtn').disabled=false}}}});
load();setInterval(load,10000);
</script></body></html>"""

HISTORY = f"""<!doctype html><html lang="en"><head><title>Call History - ProofyX VerifyOps</title>{STYLE}</head><body>
<div class="app-layout">
 {render_sidebar(active_page="history")}

 <div class="main-content">
  <header class="topbar">
   <div>
    <h1 style="margin:0;font-size:17px">Interview Call History</h1>
    <div class="mut" style="font-size:12px">Completed, ended, and cancelled interview sessions</div>
   </div>
   <div style="display:flex;align-items:center;gap:12px">
    <a href="/hr" class="pill b" style="cursor:pointer">&#8592; Active Sessions</a>
   </div>
  </header>

  <main class="content-body">
   <div class="card">
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px">
     <div>
      <h2 style="margin:0;font-size:15px">Completed &amp; Archived Calls</h2>
      <div class="mut" style="font-size:12.5px">Historical record of finished, expired, or cancelled candidate interviews.</div>
     </div>
     <span id="hCount" class="pill">0 archived</span>
    </div>
    <div style="overflow-x:auto;border:1px solid var(--bd);border-radius:8px">
     <table><thead><tr><th>Schedule</th><th>Candidate</th><th>Position</th><th>Final Status</th></tr></thead><tbody id="hl"></tbody></table>
    </div>
   </div>
  </main>
 </div>
</div>
<script>{JS_COMMON}
(async()=>{{
 try{{
  const u=await api('/api/me');
  $('meName').textContent=u.name;
 }}catch(e){{}}
}})();

async function loadHistory(){{
 try{{
  const allMs=await api('/api/meetings');
  const hist=allMs.filter(m=>isCompleted(m));
  $('hCount').textContent=hist.length+' archived';
  $('hl').innerHTML=hist.map(m=>`<tr>
   <td><strong>${{esc(fmt(m.start_utc))}}</strong><div class="mut">${{m.duration_min}} min</div></td>
   <td><strong>${{esc(m.candidate_name)}}</strong><div class="mut">${{esc(m.candidate_email)}}</div></td>
   <td>${{esc(m.title)}}</td>
   <td>${{statusBadge(m)}}</td>
  </tr>`).join('')||'<tr><td colspan=4 class="mut">No completed or cancelled interviews yet.</td></tr>';
 }}catch(e){{if(e.status===401)location='/login';else $('hl').innerHTML='<tr><td colspan=4 class="err">'+esc(e.message)+'</td></tr>'}}
}}
loadHistory();
</script></body></html>"""

MY = f"""<!doctype html><html lang="en"><head><title>My Interviews - ProofyX VerifyOps</title>{STYLE}</head><body>
<header class="topbar">
 <div style="display:flex;align-items:center;gap:12px">
  {LOGO_SVG}
  <span style="font-weight:700;font-size:16px;color:var(--fg)">ProofyX VerifyOps</span>
  <span class="pill">Candidate</span>
 </div>
 <div style="display:flex;align-items:center;gap:12px">
  <span class="mut" id="meName"></span>
  <button class="sec sm" onclick="logout()">Sign out</button>
 </div>
</header>
<div class="wrap" style="max-width:820px">
 <div style="margin-bottom:18px"><h1>My interviews</h1><p class="mut">Your scheduled and live interview sessions.</p></div>
 <div id="list"></div>
</div>
<script>{JS_COMMON}
(async()=>{{
 try{{
  const u=await api('/api/me');
  $('meName').textContent=u.name;
  if(location.hostname.includes('trycloudflare.com')){{
   $('tunnelBanner').style.display='block';
   $('activeTunnelLink').textContent=location.origin;
  }}
 }}catch(e){{}}
}})();
async function load(){{
 try{{
  const ms=(await api('/api/meetings')).filter(m=>!m.cancelled);
  $('list').innerHTML=ms.length?ms.map(m=>`<div class="card" style="display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap">
   <div>
    <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px">
     <strong style="font-size:16px">${{esc(m.title)}}</strong>${{statusBadge(m)}}
    </div>
    <div class="mut">${{esc(fmt(m.start_utc))}} &middot; ${{m.duration_min}} min &middot; with ${{esc(m.hr_name)}}</div>
   </div>
   <a href="/meet/${{esc(m.id)}}"><button>Join Interview</button></a>
  </div>`).join(''):'<div class="card mut">No interviews scheduled yet.</div>';
 }}catch(e){{if(e.status===401)location='/login'}}
}}
load();setInterval(load,10000);
</script></body></html>"""

HISTORY = f"""<!doctype html><html lang="en"><head><title>Call History - ProofyX VerifyOps</title>{STYLE}</head><body>
<div class="app-layout">
 {render_sidebar(active_page="history")}

 <div class="main-content">
  <header class="topbar">
   <div>
    <h1 style="margin:0;font-size:17px">Interview Call History</h1>
    <div class="mut" style="font-size:12px">Completed, ended, and cancelled interview sessions</div>
   </div>
   <div style="display:flex;align-items:center;gap:12px">
    <a href="/hr" class="pill b" style="cursor:pointer">&#8592; Active Sessions</a>
   </div>
  </header>

  <main class="content-body">
   <div class="card">
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px">
     <div>
      <h2 style="margin:0;font-size:15px">Completed &amp; Archived Calls</h2>
      <div class="mut" style="font-size:12.5px">Historical record of finished, expired, or cancelled candidate interviews.</div>
     </div>
     <span id="hCount" class="pill">0 archived</span>
    </div>
    <div style="overflow-x:auto;border:1px solid var(--bd);border-radius:8px">
     <table><thead><tr><th>Schedule</th><th>Candidate</th><th>Position</th><th>Final Status</th></tr></thead><tbody id="hl"></tbody></table>
    </div>
   </div>
  </main>
 </div>
</div>
<script>{JS_COMMON}
(async()=>{{
 try{{
  const u=await api('/api/me');
  $('meName').textContent=u.name;
 }}catch(e){{}}
}})();

async function loadHistory(){{
 try{{
  const allMs=await api('/api/meetings');
  const hist=allMs.filter(m=>isCompleted(m));
  $('hCount').textContent=hist.length+' archived';
  $('hl').innerHTML=hist.map(m=>`<tr>
   <td><strong>${{esc(fmt(m.start_utc))}}</strong><div class="mut">${{m.duration_min}} min</div></td>
   <td><strong>${{esc(m.candidate_name)}}</strong><div class="mut">${{esc(m.candidate_email)}}</div></td>
   <td>${{esc(m.title)}}</td>
   <td>${{statusBadge(m)}}</td>
  </tr>`).join('')||'<tr><td colspan=4 class="mut">No completed or cancelled interviews yet.</td></tr>';
 }}catch(e){{if(e.status===401)location='/login';else $('hl').innerHTML='<tr><td colspan=4 class="err">'+esc(e.message)+'</td></tr>'}}
}}
loadHistory();
</script></body></html>"""

ROOM = f"""<!doctype html><html lang="en"><head><title>Interview Room - ProofyX VerifyOps</title>{STYLE}
<style>
.room-grid{{display:grid;grid-template-columns:1fr 340px;gap:16px;align-items:start}}
@media(max-width:960px){{.room-grid{{grid-template-columns:1fr}}}}
.stage{{background:#0f172a;border-radius:12px;overflow:hidden;border:1px solid var(--bd);position:relative;box-shadow:var(--sh)}}
video{{width:100%;background:transparent;display:block;aspect-ratio:16/9;object-fit:contain}}
.cam-box{{position:relative;border-radius:10px;overflow:hidden;border:1px solid var(--bd);background:#0f172a;margin-bottom:10px;box-shadow:var(--sh)}}
.cam-box video{{aspect-ratio:16/10;object-fit:cover}}
.cam-box canvas{{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}}
.proctor-alert{{background:var(--red-light);border:1px solid var(--red);border-radius:8px;padding:10px 12px;color:var(--red);font-weight:600;font-size:13px;margin-bottom:10px;display:none}}
.p-row{{display:flex;justify-content:space-between;align-items:center;padding:7px 0;border-bottom:1px solid var(--bd);font-size:13px}}
.p-row:last-child{{border-bottom:0}}
.lbl{{font-size:12px;font-weight:600;color:var(--mut);margin-bottom:4px;display:flex;justify-content:space-between}}
.banner{{position:sticky;top:0;z-index:30;padding:10px 16px;background:var(--red);color:#fff;font-weight:600;text-align:center;display:none;font-size:13.5px}}
.controls{{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;padding:14px;background:var(--surface);border:1px solid var(--bd);border-radius:12px;margin-top:14px;box-shadow:var(--sh)}}
.feed{{height:220px;overflow-y:auto;background:var(--surface);border:1px solid var(--bd);border-radius:8px;padding:10px;font-size:12.5px;display:flex;flex-direction:column;gap:6px}}
.msg-sys{{color:var(--mut)}}
.msg-alert{{color:var(--red);font-weight:600}}
.msg-chat{{background:var(--surface-sub);border:1px solid var(--bd);padding:7px 10px;border-radius:8px}}
.chat-row{{display:flex;gap:6px;margin-top:8px}}
ul.consent li{{margin:8px 0}}
.inapp-modal{{position:fixed;inset:0;background:rgba(15,23,42,.65);backdrop-filter:blur(4px);z-index:99;display:none;flex-direction:column;padding:16px}}
.inapp-modal[open]{{display:flex}}
.inapp-win{{display:flex;flex-direction:column;width:100%;height:100%;background:var(--surface);border:1px solid var(--bd);border-radius:12px;overflow:hidden;box-shadow:var(--sh-lg)}}
.inapp-bar{{display:flex;align-items:center;justify-content:space-between;padding:10px 14px;background:var(--surface-sub);border-bottom:1px solid var(--bd);gap:10px}}
.inapp-url{{flex:1;background:var(--surface);border:1px solid var(--bd);border-radius:6px;padding:6px 12px;font-size:12.5px;color:var(--fg);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.lockout-overlay{{position:fixed;inset:0;background:rgba(185,28,28,.95);z-index:99999;color:#fff;display:none;flex-direction:column;align-items:center;justify-content:center;padding:24px;text-align:center}}
</style></head><body>
<div id="lockoutModal" class="lockout-overlay" role="alert">
 <h1 style="font-size:24px;margin-bottom:8px;color:#fff">PROCTORING VIOLATION DETECTED</h1>
 <p style="max-width:540px;font-size:15px;line-height:1.5;margin-bottom:18px">
  You navigated away from the interview room, switched tabs, or opened unauthorized background windows.
  The interview session requires you to stay exclusively on this interview screen.
 </p>
 <button id="lockoutAckBtn" style="background:#fff;color:#b91c1c;font-weight:700;font-size:14px;padding:10px 24px">I have closed other windows - Return to Interview</button>
</div>
<div id="browserModal" class="inapp-modal" hidden>
 <div class="inapp-win">
  <div class="inapp-bar">
   <div style="font-weight:600;font-size:13.5px;display:flex;align-items:center;gap:8px">
    <span>In-App Secure Browser</span>
    <span class="pill g" style="font-size:11px">Verified Sandboxed</span>
   </div>
   <div id="inappUrlText" class="inapp-url"></div>
   <button class="sec sm" onclick="closeInAppBrowser()">Close Window</button>
  </div>
  <iframe id="inappFrame" style="flex:1;width:100%;border:none;background:#fff" sandbox="allow-scripts allow-forms allow-same-origin allow-modals"></iframe>
 </div>
</div>
<div id="banner" class="banner" role="status">Your entire screen is being shared live with the interviewer</div>
<header class="topbar">
 <div style="display:flex;align-items:center;gap:12px">
  {LOGO_SVG}
  <span id="title" style="font-weight:700;font-size:16px;color:var(--fg)">Interview Room</span>
 </div>
 <div style="display:flex;align-items:center;gap:12px">
  <span id="st" class="pill">connecting</span>
  <button class="sec sm" onclick="leave()">Leave</button>
 </div>
</header>
<div class="wrap">
 <div id="err" class="err" role="alert" style="max-width:680px;margin:0 auto 12px"></div>

 <div id="desktopOnly" class="card" style="max-width:560px;margin:28px auto;text-align:center" hidden>
  <h1>Laptop or Desktop Required</h1>
  <p class="mut" style="font-size:14px;margin:10px 0 18px">
   This interview requires live camera, microphone, and <b>entire-screen sharing</b>, which are not supported on mobile phones or in-app browsers.
   Please open this interview link on a <b>laptop or desktop computer</b> (Chrome, Edge, or Firefox).
  </p>
  <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap">
   <button type="button" id="copyDeskBtn">Copy Interview Link</button>
   <a href="/my"><button type="button" class="sec">Back to My Interviews</button></a>
  </div>
 </div>

 <div id="consent" class="card" style="max-width:680px;margin:20px auto" hidden>
  <h2>Before you join</h2>
  <p>This interview is conducted with the following, and nothing else:</p>
  <ul class="consent">
   <li><b>Camera and microphone</b>, seen and heard live by <span id="who"></span>.</li>
   <li><b>Your entire screen</b> (all windows and notifications), shown live to the interviewer so they can see how you work.</li>
   <li>The session is <b>not recorded by this page</b>. Connection events (joined, screen sharing started/stopped) are logged for the interviewer.</li>
  </ul>
  <p class="mut">Close anything private (messages, email, banking) before you start. You can stop sharing and leave at any time; the interviewer will be told sharing has stopped.</p>
  <label style="display:flex;gap:10px;align-items:flex-start;color:var(--fg);text-transform:none;font-size:14px;font-weight:500;cursor:pointer">
   <input id="agree" type="checkbox" style="width:auto;margin-top:3px">I understand and agree to share my camera, microphone and entire screen for this interview.
  </label>
  <div style="margin-top:16px;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
   <button id="join" disabled>Agree &amp; join</button>
   <span class="mut">When asked what to share, choose <b>Entire screen</b>.</span>
  </div>
 </div>

 <div id="room" hidden>
  <div class="room-grid">
   <div>
    <div class="lbl"><span id="mainlbl">Main Stage</span><span class="mut" id="mainHint"></span></div>
    <div class="stage"><video id="main" autoplay playsinline></video></div>
    <div class="controls">
     <button id="micBtn" class="sec">Mic: On</button>
     <button id="camBtn" class="sec">Camera: On</button>
     <button id="shareBtn" class="sec" hidden>Re-share Entire Screen</button>
     <button id="mlBtn" class="sec" hidden>Check Face (ML)</button>
     <button id="permBtn" class="sec" hidden>Search: Locked</button>
     <button class="red" onclick="leave()">End Call</button>
    </div>
    <div id="searchCard" class="card" style="margin-top:14px;padding:16px" hidden>
     <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:8px">
      <h2 style="margin:0;font-size:15px">In-App Web Search</h2>
      <span id="searchLockPill" class="pill a">Locked by interviewer</span>
     </div>
     <form id="searchForm" class="chat-row" style="margin-top:0">
      <input id="searchIn" placeholder="Ask interviewer for search permission first..." disabled maxlength="200">
      <button id="searchGo" class="sm" type="submit" disabled>Search</button>
     </form>
     <div id="searchRes" style="margin-top:10px;max-height:260px;overflow-y:auto;display:flex;flex-direction:column;gap:8px"></div>
    </div>
   </div>
   <div>
    <div id="remoteCamWrap" hidden>
     <div class="lbl"><span>Candidate Camera</span><span class="mut" id="proctorSt">AI loading...</span></div>
     <div id="deviceAlert" class="proctor-alert" role="alert"></div>
     <div class="cam-box"><video id="cam" autoplay playsinline></video><canvas id="camOverlay"></canvas></div>
    </div>
    <div id="proctorCard" class="card" style="padding:12px 14px;margin-bottom:10px" hidden>
     <div style="font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:var(--mut);margin-bottom:6px">Live Proctoring &amp; Accuracy</div>
     <div class="p-row"><span>Face ML (Anti-Deepfake)</span><span id="pFaceML" class="pill">--</span></div>
     <div class="p-row"><span>Eye Tracking</span><span id="pEye" class="pill">--</span></div>
     <div class="p-row"><span>Voice Activity</span><span id="pVoice" class="pill">--</span></div>
     <div class="p-row"><span>External Display / Mobile</span><span id="pDev" class="pill g">Clear</span></div>
    </div>
    <div class="card" style="padding:14px;margin-bottom:10px">
     <h2 style="font-size:14px;margin-bottom:8px">Live Chat &amp; Activity</h2>
     <div id="log" class="feed"></div>
     <form id="chatForm" class="chat-row">
      <input id="chatIn" placeholder="Send a message..." maxlength="500" autocomplete="off">
      <button class="sm" type="submit">Send</button>
     </form>
    </div>
    <div class="lbl"><span>You (Local Preview)</span></div>
    <div class="cam-box"><video id="self" autoplay playsinline muted style="transform:scaleX(-1)"></video><canvas id="selfOverlay" style="transform:scaleX(-1)"></canvas></div>
   </div>
  </div>
 </div>
</div>

<script>{JS_COMMON}
const mid=location.pathname.split('/').pop();
let info,ws,pc,local={{}},screenStream=null,leaving=false,micOn=true,camOn=true,searchAllowed=false;
const setSt=(t,c)=>{{$('st').textContent=t;$('st').className='pill '+(c||'')}};
function addFeed(txt,cls='msg-sys',ts=null){{
  const d=document.createElement('div');d.className=cls;
  const t=ts?new Date(ts).toLocaleTimeString([],{{hour:'2-digit',minute:'2-digit'}}):new Date().toLocaleTimeString([],{{hour:'2-digit',minute:'2-digit'}});
  d.textContent=t+'  '+txt;$('log').appendChild(d);$('log').scrollTop=$('log').scrollHeight;
}}
function fail(m){{$('err').textContent=m;setSt('stopped','r')}}

(async()=>{{
 try{{info=await api('/api/meetings/'+mid+'/info')}}catch(e){{if(e.status===401)location='/login?next=/meet/'+mid;else fail(e.status===404?'Meeting not found for your account.':e.message);return}}
 $('title').textContent=info.title;
 if(info.must_change){{location='/login?next=/meet/'+mid;return}}
 if(info.join_error){{fail(info.join_error);return}}
 if(info.role==='candidate'){{
  const isMobile=/Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent);
  const canScreen=Boolean(navigator.mediaDevices&&typeof navigator.mediaDevices.getDisplayMedia==='function');
  if(isMobile||!canScreen){{
   $('desktopOnly').hidden=false;
   $('copyDeskBtn').onclick=()=>copyText(location.href,$('copyDeskBtn'));
   setSt('laptop required','a');
   return;
  }}
  $('who').textContent=info.other;$('consent').hidden=false;setSt('waiting for consent','a');
 }}
 else{{
  $('room').hidden=false;$('mainlbl').textContent="Candidate's Screen";$('remoteCamWrap').hidden=false;$('proctorCard').hidden=false;
  $('mlBtn').hidden=false;$('permBtn').hidden=false;
  ensureProctorAI();
  try{{const evs=await api('/api/meetings/'+mid+'/events');evs.slice(-15).forEach(e=>addFeed(e.name+(e.detail?' ('+e.detail+')':''),'msg-sys',e.created_utc))}}catch(e){{}}
  await start();
 }}
}})();

$('agree').addEventListener('change',()=>$('join').disabled=!$('agree').checked);
$('join').addEventListener('click',()=>start());

$('micBtn').addEventListener('click',()=>{{
  if(!local.cam)return;micOn=!micOn;
  local.cam.getAudioTracks().forEach(t=>t.enabled=micOn);
  $('micBtn').textContent=micOn?'Mic: On':'Mic: Muted';
  $('micBtn').className=micOn?'sec':'red';
}});
$('camBtn').addEventListener('click',()=>{{
  if(!local.cam)return;camOn=!camOn;
  local.cam.getVideoTracks().forEach(t=>t.enabled=camOn);
  $('camBtn').textContent=camOn?'Camera: On':'Camera: Off';
  $('camBtn').className=camOn?'sec':'red';
}});
$('shareBtn').addEventListener('click',async()=>{{
  try{{await acquireScreen();$('banner').textContent='● Your entire screen is being shared live with the interviewer';$('banner').style.background='var(--red)';sendEvent('screen_started');if(pc)await offer();}}
  catch(e){{$('err').textContent=e.message}}
}});
$('chatForm').addEventListener('submit',ev=>{{
  ev.preventDefault();const v=$('chatIn').value.trim();if(!v||!ws||ws.readyState!==1)return;
  ws.send(JSON.stringify({{type:'chat',text:v}}));
  addFeed('You: '+v,'msg-chat');$('chatIn').value='';
}});
$('permBtn').addEventListener('click',()=>{{
  if(!ws||ws.readyState!==1)return;
  searchAllowed=!searchAllowed;
  ws.send(JSON.stringify({{type:'permission',allow_search:searchAllowed}}));
  $('permBtn').textContent=searchAllowed?'Search: Allowed':'Search: Locked';
  $('permBtn').className=searchAllowed?'':'sec';
  addFeed(searchAllowed?'You unlocked in-app search for candidate':'You locked in-app search for candidate','msg-sys');
}});
async function runFaceMLCheck(manual=false){{
  const v=$('cam');if(!v||!v.videoWidth){{if(manual)addFeed('Candidate camera not ready yet','msg-alert');return}}
  if(manual)$('mlBtn').disabled=true;
  try{{
   const cv=document.createElement('canvas');cv.width=v.videoWidth;cv.height=v.videoHeight;
   cv.getContext('2d').drawImage(v,0,0);
   const blob=await new Promise(res=>cv.toBlob(res,'image/jpeg',0.9));
   const fd=new FormData();fd.set('file',blob,'snapshot.jpg');
   const r=await fetch('/api/meetings/'+mid+'/verify-snapshot',{{method:'POST',credentials:'same-origin',body:fd}});
   const d=await r.json();if(!r.ok)throw new Error(d.detail||('HTTP '+r.status));
   const pct=d.fake_prob!==null?Math.round(d.fake_prob*1000)/10:null;
   if($('pFaceML')){{
    if(pct!==null){{
     $('pFaceML').textContent=pct>=50?`${{pct}}% Fake`:`${{Math.round((100-pct)*10)/10}}% Real`;
     $('pFaceML').className='pill '+(pct>=50?'r':'g');
    }}else{{
     $('pFaceML').textContent='Offline';$('pFaceML').className='pill a';
    }}
   }}
   const msg=pct!==null?`Face ML: ${{pct}}% fake (${{pct>=50?'SUSPICIOUS':'authentic'}}) · ELA ${{d.ela_score}}`:'No ML model loaded';
   if(manual||(pct!==null&&pct>=50)){{
    addFeed(msg,pct!==null&&pct>=50?'msg-alert':'msg-sys');
   }}
  }}catch(e){{if(manual)addFeed('ML check failed: '+e.message,'msg-alert')}}finally{{if(manual)$('mlBtn').disabled=false}}
}}
$('mlBtn').addEventListener('click',()=>runFaceMLCheck(true));
function openInAppBrowser(url){{
  const m=$('browserModal'),fr=$('inappFrame'),ut=$('inappUrlText');
  if(!m||!fr)return;
  ut.textContent=url;
  fr.src='/api/meet/proxy?url='+encodeURIComponent(url);
  m.setAttribute('open','');
  sendEvent('inapp_browser_opened',url.slice(0,100));
}}
function closeInAppBrowser(){{
  const m=$('browserModal'),fr=$('inappFrame');
  if(!m||!fr)return;
  m.removeAttribute('open');
  fr.src='about:blank';
  sendEvent('inapp_browser_closed');
}}

$('searchForm').addEventListener('submit',async ev=>{{
  ev.preventDefault();const q=$('searchIn').value.trim();if(!q||!searchAllowed)return;
  $('searchGo').disabled=true;$('searchRes').innerHTML='<div class="mut">Searching...</div>';
  try{{
   const d=await api('/api/meet/search?q='+encodeURIComponent(q));
   $('searchRes').innerHTML=(d.results||[]).length?d.results.map(x=>`<div class="msg-chat" style="cursor:pointer" onclick="openInAppBrowser('${{esc(x.url)}}')"><div style="font-weight:600;color:var(--brand)">${{esc(x.title)}} &nearr;</div><div class="mut" style="font-size:11.5px;word-break:break-all">${{esc(x.url)}}</div><div style="margin-top:3px">${{esc(x.snippet)}}</div><div style="margin-top:4px;font-size:11px;color:#22d3ee;font-weight:600">&#9658; Click to open inside interview UI</div></div>`).join(''):'<div class="mut">No results found.</div>';
  }}catch(e){{$('searchRes').innerHTML='<div class="err">'+esc(e.message)+'</div>'}}finally{{$('searchGo').disabled=!searchAllowed}}
}});

async function acquireScreen(){{
 for(let attempt=0;attempt<3;attempt++){{
  let s;
  try{{s=await navigator.mediaDevices.getDisplayMedia({{video:{{displaySurface:'monitor'}},audio:false}})}}
  catch(e){{throw new Error('Screen sharing is required for this interview. '+e.message)}}
  const t=s.getVideoTracks()[0],surf=(t.getSettings()||{{}}).displaySurface;
  if(surf&&surf!=='monitor'){{s.getTracks().forEach(x=>x.stop());sendEvent('screen_not_entire',surf);$('err').textContent='Please choose "Entire screen", not a window or tab, then try again.';continue}}
  if(screenStream)screenStream.getTracks().forEach(x=>x.stop());
  $('err').textContent='';screenStream=s;
  t.addEventListener('ended',()=>{{sendEvent('screen_stopped');$('banner').textContent='Screen sharing stopped. Click "Re-share Entire Screen" to continue.';$('banner').style.display='block';setSt('screen stopped','r');$('shareBtn').hidden=false;if($('lockoutModal'))$('lockoutModal').style.display='flex'}});
  return;
 }}
 throw new Error('Entire-screen sharing is required to join.');
}}

async function getMedia(){{
 try{{local.cam=await navigator.mediaDevices.getUserMedia({{video:{{width:1280,height:720}},audio:{{echoCancellation:true}}}})}}
 catch(e){{throw new Error('Camera/microphone permission is required: '+e.message)}}
 $('self').srcObject=local.cam;
 if(info.role!=='candidate')return;
 await acquireScreen();
}}

function sendEvent(name,detail){{if(ws&&ws.readyState===1)ws.send(JSON.stringify({{type:'event',name,detail:detail||''}}))}}

async function start(){{
 $('err').textContent='';$('join').disabled=true;
 try{{await getMedia()}}catch(e){{$('err').textContent=e.message;$('join').disabled=false;return}}
 if(info.role==='candidate'){{
  $('consent').hidden=true;$('room').hidden=false;$('mainlbl').textContent=info.other;
  $('banner').style.display='block';$('shareBtn').hidden=false;$('searchCard').hidden=false;
  try{{if(!document.fullscreenElement&&document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen()}}catch(e){{}}

  // Enforce closing / not switching to other tabs & windows
  document.addEventListener('visibilitychange',()=>{{
   if(leaving)return;
   if(document.hidden){{
    sendEvent('tab_left');
    $('lockoutModal').style.display='flex';
   }}else{{
    sendEvent('tab_returned');
   }}
  }});
  window.addEventListener('blur',()=>{{
   if(!leaving&&(!$('browserModal')||!$('browserModal').hasAttribute('open'))){{
    $('lockoutModal').style.display='flex';
    sendEvent('window_defocused');
   }}
  }});
  if($('lockoutAckBtn')){{
   $('lockoutAckBtn').onclick=async()=>{{
    $('lockoutModal').style.display='none';
    try{{if(typeof closeInAppBrowser==='function')closeInAppBrowser()}}catch(e){{}}
    try{{if(!document.fullscreenElement&&document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen()}}catch(e){{}}
    window.focus();
   }};
  }}
 }}
 connect()
}}

function connect(){{
 ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/ws/meet/'+mid);
 ws.onopen=()=>{{setSt('waiting for '+info.other,'a');if(info.role==='candidate'){{sendEvent('consent_given');sendEvent('screen_started')}}}};
 ws.onclose=ev=>{{if(!leaving){{
  if(ev.code===4000)fail('Opened in another tab.');
  else if(ev.code===4401||ev.code===4403)fail('Not allowed to join this meeting.');
  else{{setSt('reconnecting...','a');setTimeout(()=>{{if(!leaving)connect()}},2000)}}
 }}}};
 ws.onmessage=async ev=>{{const m=JSON.parse(ev.data);
  if(m.type==='peers'&&m.present.includes('hr')&&info.role==='candidate')offer();
  else if(m.type==='peer_joined'&&m.role==='hr'&&info.role==='candidate')offer();
  else if(m.type==='peer_joined'){{addFeed(info.other+' joined the room','msg-sys')}}
  else if(m.type==='peer_left'){{setSt('waiting for '+info.other,'a');addFeed(info.other+' left the room','msg-alert')}}
  else if(m.type==='offer'&&info.role==='hr')answer(m);
  else if(m.type==='answer'&&pc)await pc.setRemoteDescription(m.sdp);
  else if(m.type==='ice'&&pc&&m.candidate)try{{await pc.addIceCandidate(m.candidate)}}catch(e){{}}
  else if(m.type==='chat'){{addFeed(m.sender+': '+m.text,'msg-chat',m.at)}}
  else if(m.type==='permission'&&info.role==='candidate'){{
   searchAllowed=!!m.allow_search;
   $('searchIn').disabled=!searchAllowed;$('searchGo').disabled=!searchAllowed;
   $('searchIn').placeholder=searchAllowed?'Search web inside this interview room...':'Ask interviewer for search permission first...';
   $('searchLockPill').textContent=searchAllowed?'Allowed by interviewer':'Locked by interviewer';
   $('searchLockPill').className='pill '+(searchAllowed?'g':'a');
   addFeed(searchAllowed?'Interviewer enabled in-app search':'Interviewer locked in-app search','msg-sys');
  }}
  else if(m.type==='meeting_ended'){{
   alert(m.message||'This interview meeting has ended and the link has expired.');
   leave();
  }}
  else if(m.type==='event'&&info.role==='hr'){{
   const map={{consent_given:'Candidate gave consent',screen_started:'Screen sharing started',screen_stopped:'Screen sharing STOPPED',screen_not_entire:'Candidate tried to share a window/tab, not the entire screen',camera_stopped:'Camera stopped',tab_left:'Candidate switched away from interview tab!',tab_returned:'Candidate returned to interview tab',window_defocused:'Candidate switched to background window/app!',inapp_browser_opened:'Candidate viewed website inside interview UI: '+m.detail,inapp_browser_closed:'Candidate closed in-app browser'}};
   addFeed(map[m.name]||m.name,(m.name==='screen_stopped'||m.name==='screen_not_entire'||m.name==='tab_left'||m.name==='window_defocused')?'msg-alert':'msg-sys',m.at);
  }}
 }};
}}

function newPc(){{
 if(pc)pc.close();
 pc=new RTCPeerConnection({{iceServers:info.iceServers}});
 pc.onicecandidate=e=>{{if(e.candidate&&ws&&ws.readyState===1)ws.send(JSON.stringify({{type:'ice',candidate:e.candidate}}))}};
 pc.onconnectionstatechange=()=>{{const s=pc.connectionState;if(s==='connected')setSt('live','g');else if(s==='failed')setSt('connection failed','r')}};
 return pc}}

async function offer(){{
 newPc();
 local.cam.getTracks().forEach(t=>pc.addTrack(t,local.cam));
 if(screenStream)screenStream.getTracks().forEach(t=>pc.addTrack(t,screenStream));
 pc.ontrack=e=>{{$('main').srcObject=e.streams[0]}};
 const o=await pc.createOffer();await pc.setLocalDescription(o);
 ws.send(JSON.stringify({{type:'offer',sdp:pc.localDescription,screenStreamId:screenStream?screenStream.id:null}}))
}}

async function answer(m){{
 newPc();
 pc.ontrack=e=>{{const s=e.streams[0];if(!s)return;
  if(s.id===m.screenStreamId){{$('main').srcObject=s}}else{{$('cam').srcObject=s;startVoiceMonitor(s);startProctorLoop($('cam'),$('camOverlay'),true)}}}};
 await pc.setRemoteDescription(m.sdp);
 local.cam.getTracks().forEach(t=>pc.addTrack(t,local.cam));
 const a=await pc.createAnswer();await pc.setLocalDescription(a);
 ws.send(JSON.stringify({{type:'answer',sdp:pc.localDescription}}))
}}

function loadScript(src){{return new Promise((res,rej)=>{{const s=document.createElement('script');s.src=src;s.onload=res;s.onerror=rej;document.head.appendChild(s)}})}}

let cocoModel=null,faceLM=null,proctorReady=false,lastAlertAt=0;
async function ensureProctorAI(){{
 if(proctorReady)return true;
 proctorReady=true;
 try{{
  if($('proctorSt'))$('proctorSt').textContent='Loading AI models...';
  await loadScript('https://cdn.jsdelivr.net/npm/@tensorflow/tfjs@4.22.0/dist/tf.min.js');
  await loadScript('https://cdn.jsdelivr.net/npm/@tensorflow-models/coco-ssd@2.2.3/dist/coco-ssd.min.js');
  cocoModel=await cocoSsd.load({{base:'lite_mobilenet_v2'}});
  try{{
   const mp=await import('https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/vision_bundle.mjs');
   const fs=await mp.FilesetResolver.forVisionTasks('https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm');
   faceLM=await mp.FaceLandmarker.createFromOptions(fs,{{
    baseOptions:{{modelAssetPath:'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task',delegate:'GPU'}},
    runningMode:'VIDEO',numFaces:2,outputFaceBlendshapes:true
   }});
  }}catch(e){{console.warn('FaceLandmarker fallback:',e)}}
  if($('proctorSt'))$('proctorSt').textContent='AI Active';
  return true;
 }}catch(e){{
  if($('proctorSt'))$('proctorSt').textContent='AI offline';
  return false;
 }}
}}

function startVoiceMonitor(stream){{
 try{{
  const AC=window.AudioContext||window.webkitAudioContext;
  if(!AC||!stream.getAudioTracks().length)return;
  const ctx=new AC(),src=ctx.createMediaStreamSource(stream),an=ctx.createAnalyser();
  an.fftSize=1024;an.smoothingTimeConstant=0.8;src.connect(an);
  const data=new Uint8Array(an.frequencyBinCount),sr=ctx.sampleRate;
  setInterval(()=>{{
   if(leaving)return;
   an.getByteFrequencyData(data);
   let voiceE=0,totalE=0;
   for(let i=0;i<data.length;i++){{
    const hz=i*sr/an.fftSize,v=data[i];totalE+=v;
    if(hz>=120&&hz<=3800)voiceE+=v;
   }}
   const avg=totalE/data.length,ratio=totalE>0?Math.round((voiceE/totalE)*100):0;
   if($('pVoice')){{
    if(avg<5){{$('pVoice').textContent='Silent (0%)';$('pVoice').className='pill'}}
    else if(ratio>=40){{$('pVoice').textContent=`${{ratio}}% · Candidate Speaking`;$('pVoice').className='pill g'}}
    else{{$('pVoice').textContent=`${{ratio}}% · Background Sound`;$('pVoice').className='pill a'}}
   }}
  }},400);
 }}catch(e){{}}
}}

let proctorTimer=null,autoMlCounter=0;
async function startProctorLoop(vid,cvs,isHr){{
 await ensureProctorAI();
 if(proctorTimer)clearInterval(proctorTimer);
 proctorTimer=setInterval(async()=>{{
  if(leaving||!vid.videoWidth||!vid.videoHeight)return;
  if(cvs.width!==vid.videoWidth){{cvs.width=vid.videoWidth;cvs.height=vid.videoHeight}}
  const ctx=cvs.getContext('2d');ctx.clearRect(0,0,cvs.width,cvs.height);

  // Auto Face ML check every ~10s in background
  if(isHr&&++autoMlCounter%20===0){{
   runFaceMLCheck(false).catch(()=>{{}});
  }}

  // 1. External Display / Mobile Phone detection -> RED box + accuracy %
  let devFound=null,persons=0;
  if(cocoModel){{
   try{{
    const preds=await cocoModel.detect(vid);
    for(const p of preds){{
     if(p.class==='person'&&p.score>=0.45)persons++;
     if((p.class==='cell phone'||p.class==='tv'||p.class==='remote'||p.class==='laptop')&&p.score>=0.38){{
      const acc=Math.round(p.score*100);
      const [x,y,w,h]=p.bbox;
      ctx.strokeStyle='#ef4444';ctx.lineWidth=3;ctx.strokeRect(x,y,w,h);
      const lbl=`${{p.class.toUpperCase()}} · ${{acc}}%`;
      ctx.font='bold 13px system-ui,sans-serif';
      const tw=ctx.measureText(lbl).width+12;
      ctx.fillStyle='rgba(220,38,38,0.92)';ctx.fillRect(x,Math.max(0,y-22),tw,22);
      ctx.fillStyle='#fff';ctx.fillText(lbl,x+6,Math.max(15,y-6));
      if(!devFound||acc>devFound.acc)devFound={{cls:p.class,acc}};
     }}
    }}
   }}catch(e){{}}
  }}
  if($('pDev')){{
   if(devFound){{
    $('pDev').textContent=`${{devFound.cls}} (${{devFound.acc}}%)`;$('pDev').className='pill r';
    if($('deviceAlert')){{$('deviceAlert').style.display='block';$('deviceAlert').textContent=`⚠ External device detected: ${{devFound.cls}} (${{devFound.acc}}% accuracy)`}}
    if(isHr&&Date.now()-lastAlertAt>8000){{
     lastAlertAt=Date.now();
     addFeed(`External device (${{devFound.cls}}) detected · ${{devFound.acc}}%`,'msg-alert');
     api('/api/meetings/'+mid+'/proctor-event',{{method:'POST',body:{{name:'device_detected',detail:`${{devFound.cls}} (${{devFound.acc}}%)`}}}}).catch(()=>{{}});
    }}
   }}else if(persons>1){{
    $('pDev').textContent=`${{persons}} people in frame`;$('pDev').className='pill r';
    if($('deviceAlert')){{$('deviceAlert').style.display='block';$('deviceAlert').textContent=`⚠ Multiple people detected (${{persons}})`}}
   }}else{{
    $('pDev').textContent='Clear (0%)';$('pDev').className='pill g';
    if($('deviceAlert'))$('deviceAlert').style.display='none';
   }}
  }}

  // 2. Eye Tracking & Gaze Focus Accuracy %
  if(faceLM){{
   try{{
    const res=faceLM.detectForVideo(vid,performance.now());
    if(res.faceLandmarks&&res.faceLandmarks.length){{
     const lm=res.faceLandmarks[0];
     ctx.fillStyle='#22d3ee';
     [468,473].forEach(idx=>{{if(lm[idx]){{ctx.beginPath();ctx.arc(lm[idx].x*cvs.width,lm[idx].y*cvs.height,3.5,0,Math.PI*2);ctx.fill()}}}});
     const bs=(res.faceBlendshapes&&res.faceBlendshapes[0]&&res.faceBlendshapes[0].categories)||[];
     const g=n=>(bs.find(c=>c.categoryName===n)||{{score:0}}).score;
     const away=Math.max(
      g('eyeLookOutLeft')*1.1,
      g('eyeLookInLeft')*1.1,
      g('eyeLookOutRight')*1.1,
      g('eyeLookInRight')*1.1,
      g('eyeLookDownLeft')*0.9,
      g('eyeLookDownRight')*0.9,
      g('eyeLookUpLeft')*1.1,
      g('eyeLookUpRight')*1.1
     );
     const focus=Math.round(Math.max(0,Math.min(100,100-away*100)));
     if($('pEye')){{
      $('pEye').textContent=focus>=55?`${{focus}}% · Focused`:`${{focus}}% · Looking away`;
      $('pEye').className='pill '+(focus>=55?'g':focus>=35?'a':'r');
     }}
    }}else if($('pEye')){{
     $('pEye').textContent='0% · No face';$('pEye').className='pill r';
    }}
   }}catch(e){{}}
  }}
 }},500);
}}

async function leave(){{
 if(leaving)return;
 leaving=true;
 if(proctorTimer)clearInterval(proctorTimer);
 if(info&&info.role==='hr'){{
  try{{await api('/api/meetings/'+mid+'/end',{{method:'POST'}});}}catch(e){{}}
 }}
 try{{ws&&ws.send(JSON.stringify({{type:'bye'}}))}}catch(e){{}}
 [local.cam,screenStream].forEach(s=>s&&s.getTracks().forEach(t=>t.stop()));
 if(pc)pc.close();
 if(ws)ws.close();
 location=info&&info.role==='hr'?'/hr':'/my';
}}
window.addEventListener('beforeunload',()=>{{[local.cam,screenStream].forEach(s=>s&&s.getTracks().forEach(t=>t.stop()))}});
</script></body></html>"""
