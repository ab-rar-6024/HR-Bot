from app.meet.pages import STYLE, render_sidebar

PAGE = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ProofyX Review Queue - Forensic Verification</title>
{STYLE}
</head><body>
<div class="app-layout">
 {render_sidebar(active_page="review")}
 <div class="main-content">
  <div class="topbar">
   <div style="font-weight:700;font-size:16px;color:var(--fg)">Forensic Review Queue</div>
   <div style="display:flex;align-items:center;gap:10px">
    <input id="key" type="password" placeholder="API Key" style="width:160px;padding:6px 10px;font-size:12.5px">
    <input id="who" placeholder="Reviewer name" style="width:160px;padding:6px 10px;font-size:12.5px">
    <button class="sm" onclick="load()">Fetch Queue</button>
    <span id="n" class="pill b">0 pending</span>
   </div>
  </div>
  <div class="content-body">
   <div style="margin-bottom:16px">
    <h1>Manual Review &amp; Active Learning</h1>
    <p class="mut">Inspect flagged interviews and suspicious uploads. Review forensic Grad-CAM heatmaps, tamper flags, and confirm or clear fraud labels.</p>
   </div>
   <div id="list" style="display:grid;gap:16px"></div>
  </div>
 </div>
</div>
<script>
const $=id=>document.getElementById(id);
const H=()=>({{'X-API-Key':$('key').value}});
try{{$('key').value=sessionStorage.getItem('k')||'dev-key';$('who').value=sessionStorage.getItem('w')||'HR Officer'}}catch(e){{}}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
async function img(url,el){{const r=await fetch(url,{{headers:H()}});if(r.ok)el.src=URL.createObjectURL(await r.blob())}}
async function load(){{
  try{{sessionStorage.setItem('k',$('key').value);sessionStorage.setItem('w',$('who').value)}}catch(e){{}}
  const r=await fetch('/api/v1/review/queue',{{headers:H()}});
  if(!r.ok){{$('list').innerHTML='<div class="card err">Failed to load queue: HTTP '+r.status+'</div>';return}}
  const items=await r.json();$('n').textContent=items.length+' pending';$('list').innerHTML='';
  if(!items.length){{$('list').innerHTML='<div class="card mut" style="text-align:center;padding:36px">No pending items in the review queue. All clear!</div>';return}}
  for(const v of items){{
    const d=document.createElement('div');d.className='card';
    const flags=(v.forensic_flags||[]).map(f=>`<div style="margin:4px 0"><span class="pill ${{f.severity==='high'?'r':'a'}}">${{esc(f.code)}}</span> <span class="mut" style="font-size:13px">${{esc(f.detail)}}</span></div>`).join('')||'<div class="mut">No forensic flags</div>';
    d.innerHTML=`<div class="row">
      <div>
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:10px">
          <span class="pill ${{v.recommended_action==='BLOCK'?'r':v.recommended_action==='PASS'?'g':'a'}}">${{esc(v.recommended_action)}}</span>
          <span class="pill b">Trust Score: ${{esc(v.trust_score)}}</span>
          <span class="mut" style="font-size:12px">(${{esc(v.confidence_band)}} confidence)</span>
        </div>
        <div class="mut" style="font-size:12.5px;margin-bottom:12px">
          <b>File:</b> ${{esc(v.filename)}} &bull; <b>Entity:</b> ${{esc(v.context?.entity_id||'None')}} &bull; <b>Dealer:</b> ${{esc(v.context?.dealer_id||'None')}}
        </div>
        <div style="margin-bottom:14px">${{flags}}</div>
        <div class="actions" style="justify-content:flex-start">
          <button class="red sm" data-id="${{esc(v.id)}}" data-d="fraud">Confirm Fraud</button>
          <button class="sm" data-id="${{esc(v.id)}}" data-d="authentic">Mark Authentic</button>
        </div>
      </div>
      <div>
        ${{v.gradcam_heatmap_url?`<div style="font-size:12px;font-weight:600;color:var(--mut);margin-bottom:6px">Forensic Heatmap (${{esc(v.heatmap_kind)}})</div><img alt="forensic heatmap overlay" style="max-width:100%;border-radius:8px;border:1px solid var(--bd)"><div class="mut" style="font-size:11.5px;margin-top:4px">Grad-CAM highlight &mdash; forensic indicator, not proof</div>`:'<div class="mut" style="background:var(--surface-sub);border:1px dashed var(--bd);padding:24px;border-radius:8px;text-align:center">No image heatmap available for this document.</div>'}}
        ${{v.certificate_url?`<div class="mut" style="font-size:12px;margin-top:8px">Signed Cert: <code>${{esc(v.certificate_sha256).slice(0,16)}}&hellip;</code></div>`:''}}
      </div>
    </div>`;
    $('list').appendChild(d);
    const im=d.querySelector('img');if(im)img(v.gradcam_heatmap_url,im);
  }}
}}
$('list').addEventListener('click',async e=>{{
  const b=e.target.closest('button[data-id]');if(!b)return;
  const fd=new FormData();fd.set('decision',b.dataset.d);fd.set('reviewer',$('who').value||'unknown');
  const r=await fetch('/api/v1/review/'+b.dataset.id,{{method:'POST',headers:H(),body:fd}});
  if(r.ok)b.closest('.card').remove();else alert('Action failed: HTTP '+r.status);
}});
window.addEventListener('DOMContentLoaded',load);
function logout(){{
  fetch('/api/logout',{{method:'POST',credentials:'same-origin'}}).then(()=>location.href='/login');
}}
</script></body></html>"""
