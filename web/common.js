// Shared client helpers: auth, API, websocket, formatting. All dynamic text goes through esc()/textContent (XSS-safe).
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=(n,d=0)=>n==null?'-':Number(n).toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:d});
const pct=(x,d=1)=>x==null?'-':(x*100).toFixed(d)+'%';
const hms=ts=>{if(!ts)return'--:--:--';const d=new Date(ts*1000);return d.toTimeString().slice(0,8)+'.'+String(d.getMilliseconds()).padStart(3,'0')};
const tag=(v,extra='')=>`<span class="tag ${esc(v)} ${esc(extra)}">${esc(v)}</span>`;
const Auth={get token(){return localStorage.getItem('aegis_token')||''},set token(v){v?localStorage.setItem('aegis_token',v):localStorage.removeItem('aegis_token')},role:'',email:''};

async function api(path,opt={}){
  const h={'Content-Type':'application/json'};
  if(Auth.token)h.Authorization='Bearer '+Auth.token;
  const r=await fetch(path,{...opt,headers:h,body:opt.body!==undefined?JSON.stringify(opt.body):undefined});
  if(r.status===401){
    Auth.token='';
    showLogin();
    throw new Error('Unauthorized — session expired or sign-in required');
  }
  const t=await r.text();
  let j;
  try{j=JSON.parse(t)}catch{j=t}
  if(!r.ok)throw new Error((j&&j.detail)?(typeof j.detail==='string'?j.detail:JSON.stringify(j.detail)):('HTTP '+r.status));
  return j;
}

function toast(msg,crit){
  const box=$('#toasts');
  if(!box)return;
  while(box.children.length>=4)box.firstChild.remove();
  const t=document.createElement('div');
  t.className='toast'+(crit?' crit':'');
  t.setAttribute('role','status');
  t.textContent=msg;
  box.appendChild(t);
  setTimeout(()=>{t.style.opacity='0';setTimeout(()=>t.remove(),200)},4000);
}

function showLogin(){
  const el=$('#login');
  if(!el)return;
  el.innerHTML=LOGIN_HTML;
  el.classList.add('on');
  const em=$('#lemail');
  if(em)em.focus();
}

async function doLogin(){
  const btn=$('#login button');
  if(btn)btn.disabled=true;
  try{
    const r=await fetch('/api/auth/login',{
      method:'POST',
      headers:Constants_JSON_HEADER,
      body:JSON.stringify({email:$('#lemail').value.trim(),password:$('#lpass').value})
    });
    const j=await r.json();
    if(!r.ok)throw new Error(j.detail||'Sign-in failed. Please verify credentials.');
    Auth.token=j.token;
    Auth.role=j.role;
    Auth.email=j.email;
    $('#login').classList.remove('on');
    $('#lerr').textContent='';
    window.onAuthed&&window.onAuthed();
  }catch(e){
    $('#lerr').textContent=e.message;
  }finally{
    if(btn)btn.disabled=false;
  }
}

const Constants_JSON_HEADER={'Content-Type':'application/json'};

async function ensureAuth(){
  if(Auth.token){
    try{
      const m=await api('/api/me');
      Auth.role=m.role;
      Auth.email=m.email;
      return true;
    }catch{}
  }
  showLogin();
  return false;
}

function connectWS(onMsg,onState){
  let ws,retry=500,dead=false;
  const open=()=>{
    const proto=(location.protocol==='https:'?'wss://':'ws://');
    ws=new WebSocket(proto+location.host+'/ws?token='+encodeURIComponent(Auth.token));
    ws.onopen=()=>{retry=500;onState&&onState(true)};
    ws.onmessage=e=>{try{onMsg(JSON.parse(e.data))}catch(err){console.error(err)}};
    ws.onclose=ev=>{onState&&onState(false);if(!dead&&ev.code!==4401)setTimeout(open,retry=Math.min(retry*2,8000))};
  };
  open();
  return{close(){dead=true;ws&&ws.close()}};
}

const LOGIN_HTML=`<div class="box login-modal" role="dialog" aria-labelledby="login-title">
  <div class="modal-brand">
    <div class="brand-mark">
      <span class="brand-title">AEGISCLICK</span>
      <span class="brand-sub">FRAUD INTELLIGENCE CONSOLE</span>
    </div>
  </div>
  <h3 id="login-title" class="modal-heading">Sign in to console</h3>
  <p class="modal-lead">Enter your analyst credentials to inspect live signals and manage block rules.</p>
  
  <label class="f" for="lemail">Email address</label>
  <input id="lemail" autocomplete="username" value="analyst@aegis.local" placeholder="name@aegis.local">
  
  <label class="f" for="lpass">Password</label>
  <input id="lpass" type="password" autocomplete="current-password" placeholder="••••••••" onkeydown="if(event.key==='Enter')doLogin()">
  
  <button class="p btn-block" onclick="doLogin()">Sign in</button>
  <div id="lerr" class="login-err" role="alert"></div>
  
  <div class="login-meta">
    <div class="meta-label">First boot</div>
    <div class="meta-val">Accounts: <code>admin@aegis.local</code> · <code>analyst@aegis.local</code> · <code>viewer@aegis.local</code>. The generated password is printed once in the server log; set <code>ADMIN_PASSWORD</code>/<code>ANALYST_PASSWORD</code>/<code>VIEWER_PASSWORD</code> to choose your own.</div>
    <div style="margin-top:8px"><a href="/intro" class="link-subtle">← Back to public introduction</a></div>
  </div>
</div>`;
