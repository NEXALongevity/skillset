(()=>{
/* Zero-cookie UTM campaign & funnel beacon (prod host only, zero PII) */
const nxTrack=(()=>{
  const PROD=location.hostname==='skills.nxlongevity.com';
  const BEACON='https://mcp.nxlongevity.com/beacon';
  let utm={s:'',c:'',k:''};
  try{
    const usp=new URLSearchParams(location.search);
    const qs=usp.get('utm_source')||'',qc=usp.get('utm_campaign')||'',qk=usp.get('utm_content')||'';
    if(qs||qc||qk){
      utm={s:qs,c:qc,k:qk};
      sessionStorage.setItem('nexa_utm',JSON.stringify(utm));
    }else{
      const saved=sessionStorage.getItem('nexa_utm');
      if(saved){utm=JSON.parse(saved)||utm;}
      else if(document.referrer){
        try{
          const rh=new URL(document.referrer).hostname.replace(/^www\./,'');
          if(rh&&rh!=='skills.nxlongevity.com')utm.s=rh;
        }catch(_){}
      }
    }
  }catch(_){}
  function send(ev){
    if(!PROD)return;
    try{
      const payload=JSON.stringify({event:ev,utm_source:utm.s||'direct',utm_campaign:utm.c||'',utm_content:utm.k||'',path:location.pathname||'/'});
      if(navigator.sendBeacon){navigator.sendBeacon(BEACON,new Blob([payload],{type:'text/plain'}));}
      else{fetch(BEACON,{method:'POST',headers:{'content-type':'text/plain'},body:payload,keepalive:true}).catch(()=>{});}
    }catch(_){}
  }
  send('pageview');
  const cleanTag=v=>String(v||'').trim().toLowerCase().replace(/[^a-z0-9._-]/g,'_').replace(/_+/g,'_').replace(/^_|_$/g,'').slice(0,48);
  const us=cleanTag(utm.s),uc=cleanTag(utm.c);
  if((us&&us!=='direct'&&us!=='none')||(uc&&uc!=='none')){
    document.querySelectorAll('a[href*="mcp.nxlongevity.com/apply"]').forEach(a=>{
      try{
        const u=new URL(a.href);
        if(us&&us!=='direct'&&us!=='none')u.searchParams.set('utm_source',us);
        if(uc&&uc!=='none')u.searchParams.set('utm_campaign',uc);
        a.href=u.toString();
      }catch(_){}
    });
  }
  document.addEventListener('click',e=>{
    const a=e.target&&e.target.closest?e.target.closest('a[href]'):null;
    if(!a)return;
    const href=a.getAttribute('href')||'';
    if(href.includes('mcp.nxlongevity.com/apply')||/(^|\/)partner\.html($|[?#])/.test(href))send('apply_click');
  });
  return send;
})();

document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{
document.querySelectorAll('.filters button').forEach(x=>x.classList.toggle('on',x===b));const f=b.dataset.f;
document.querySelectorAll('.grid .card').forEach(c=>{const show=f==='all'||(f==='mcp'?c.dataset.mcp==='1':c.dataset.stage===f);c.classList.toggle('hide',!show);if(show)c.classList.add('in')});}));
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12});
document.querySelectorAll('.rv').forEach(el=>io.observe(el));
document.querySelectorAll('.card').forEach(c=>c.addEventListener('pointermove',e=>{const r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px')}));

/* All pages share the same locale resolver, including links opened in a new tab. */
const dict=window.NEXA_I18N;
const menu=document.getElementById('lang-dd');
const btn=document.getElementById('lang-btn');
const options=menu.querySelectorAll('[data-lang]');
const supported=value=>typeof value==='string' && Object.hasOwn(dict,value);
function initialLanguage(){
  let saved;
  try{saved=localStorage.getItem('nexa_lang');}catch{}
  const preferred=(navigator.languages||[navigator.language]).map(l=>l.split('-')[0]);
  return [new URLSearchParams(location.search).get('lang'),saved,...preferred,'en'].find(supported);
}
let active=initialLanguage();
const lang=()=>active;
const t=key=>dict[active][key];
const article=document.getElementById('reader');
const editions=new Map();
if(article){
  editions.set('zh',article.cloneNode(true));
  document.querySelectorAll('template[data-edition]').forEach(el=>editions.set(el.dataset.edition,el.content));
}
function localLink(link){
  const path=link.getAttribute('href');
  if(!path || path.startsWith('#'))return;
  const url=new URL(path,location.href);
  if(url.origin!==location.origin || !url.pathname.endsWith('.html'))return;
  url.searchParams.set('lang',active);
  link.href=url.href;
}
function closeMenu(){
  menu.classList.remove('open');
  btn.setAttribute('aria-expanded','false');
}
function applyLang(code,persist=true){
  if(!supported(code))return;
  active=code;
  document.documentElement.lang=t('lang');
  document.documentElement.dir=t('dir');
  if(article){
    const opened=Array.from(article.querySelectorAll('details'),d=>d.open);
    const source=editions.get(code);
    article.replaceChildren(...Array.from(source.childNodes,n=>n.cloneNode(true)));
    article.querySelectorAll('details').forEach((d,i)=>{d.open=opened[i]??i===0;});
  }
  document.querySelectorAll('[data-i18n]').forEach(el=>{
    const label=t(el.dataset.i18n);
    if(label!==undefined)el.textContent=label;
  });
  document.querySelectorAll('.hospital-table').forEach(table=>{
    const headings=Array.from(table.querySelectorAll('th'),th=>th.textContent);
    table.querySelectorAll('tbody tr').forEach(row=>{
      Array.from(row.cells).forEach((cell,i)=>cell.dataset.heading=headings[i]);
    });
  });
  document.querySelectorAll('[data-prompt]').forEach(el=>{
    const prompt=t(el.dataset.prompt).replace('{skill}',el.dataset.skill||'').replace('{url}',el.dataset.url||'');
    el.dataset.copy=prompt+(el.dataset.context?' '+el.dataset.context:'');
  });
  const title=document.querySelector('h1').textContent.trim()+' | NEXA Skills';
  const desc=document.querySelector('.lead,.doc-hero .desc')?.textContent;
  document.title=title;
  document.querySelector('meta[property="og:title"]').content=title;
  if(desc)document.querySelectorAll('meta[name="description"],meta[property="og:description"]').forEach(el=>el.content=desc);
  document.getElementById('lang-cur').textContent=code==='zh'?'中文':t('short_code');
  btn.setAttribute('aria-label',t('language'));
  options.forEach(b=>{
    b.classList.toggle('on',b.dataset.lang===code);
    b.setAttribute('aria-selected',String(b.dataset.lang===code));
  });
  if(persist){
    try{localStorage.setItem('nexa_lang',code);}catch{}
    const url=new URL(location.href);
    url.searchParams.set('lang',code);
    try{history.replaceState(history.state,'',url);}catch{}
  }
  document.querySelectorAll('a[href]').forEach(localLink);
  closeMenu();
  document.dispatchEvent(new Event('nexa:lang'));
}
btn.addEventListener('click',e=>{
  e.stopPropagation();
  btn.setAttribute('aria-expanded',String(menu.classList.toggle('open')));
});
options.forEach(b=>b.addEventListener('click',()=>applyLang(b.dataset.lang)));
document.addEventListener('click',e=>{if(!menu.contains(e.target))closeMenu();});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu();});
applyLang(active,supported(new URLSearchParams(location.search).get('lang')));

document.querySelectorAll('[data-copy]').forEach(button=>button.addEventListener('click',async()=>{
  const text=button.dataset.copy;
  try{
    await navigator.clipboard.writeText(text);
    button.textContent='✓ '+t('copied');
    setTimeout(()=>{button.textContent=t(button.dataset.i18n)||t('copy');},1600);
  }catch{prompt(t('copy'),text);}
}));

/* Agent Journey Trace Viewer */
const trEl=document.getElementById('agent-trace');
const trDataEl=document.getElementById('trace-data');
if(trEl&&trDataEl){
  const cases=JSON.parse(trDataEl.textContent);
  let cIdx=0,sIdx=0,timer=null,trTracked=false;
  const trackTrace=()=>{if(!trTracked){trTracked=true;nxTrack('trace_interact');}};
  const listEl=trEl.querySelector('#tr-list');
  const promptEl=trEl.querySelector('#tr-prompt');
  const badgeEl=trEl.querySelector('#tr-badge');
  const titleEl=trEl.querySelector('#tr-title');
  const metaEl=trEl.querySelector('#tr-meta');
  const inEl=trEl.querySelector('#tr-in');
  const outEl=trEl.querySelector('#tr-out');
  const guardEl=trEl.querySelector('#tr-guard');
  const linkEl=trEl.querySelector('#tr-link');
  const playBtn=trEl.querySelector('#tr-play');

  function stopPlay(){if(timer){clearInterval(timer);timer=null;}if(playBtn)playBtn.textContent=t('tr_play');}
  function renderTrace(){
    const c=cases[cIdx],st=c.steps[sIdx];
    const key='trace_'+cIdx+'_';
    promptEl.textContent=t('tr_prompt')+' › '+t(key+'prompt');
    const stage=s=>s.stage.split(' ')[0]+' · '+t('stage_'+s.stage.split(' ').at(-1).toLowerCase());
    playBtn.textContent=timer?'⏸ '+t('tr_pause'):t('tr_play');
    badgeEl.textContent=t('example');
    listEl.innerHTML=c.steps.map((s,i)=>{
      const cls=i===sIdx?'on':(i<sIdx?'done':'');
      const mcpTag=s.mcp?`<span class="badge" style="margin:0">MCP</span>`:'';
      return `<button type="button" class="tr-step ${cls}" data-i="${i}"><div class="top"><span>${stage(s)}</span><span>${mcpTag} ${s.ms}ms</span></div><div class="sk">${i<=sIdx?'✓ ':'○ '}${s.skill}</div><div class="t">${t(key+i+'_title')}</div></button>`;
    }).join('');
    listEl.querySelectorAll('.tr-step').forEach(b=>b.addEventListener('click',()=>{trackTrace();stopPlay();sIdx=+b.dataset.i;renderTrace();}));
    titleEl.textContent=`${t('tr_step')} ${sIdx+1}/${c.steps.length} · ${t(key+sIdx+'_title')}`;
    metaEl.innerHTML=(st.mcp?`<span class="badge" style="margin:0">MCP: ${st.mcp}</span> `:'')+`<span class="pg-pill ok">${stage(st)} · ${st.ms} ms</span>`;
    inEl.textContent=JSON.stringify(st.input,null,2);
    outEl.textContent=JSON.stringify(st.output,null,2);
    guardEl.textContent='✓ '+t('tr_safety')+' · '+t(key+sIdx+'_guardrail');
    linkEl.href=`skills/${st.skill}.html`;
    localLink(linkEl);
    linkEl.textContent=`${t('view')} ${t('skill_'+st.skill)} →`;
  }
  trEl.querySelectorAll('.pg-tabs button').forEach((b,i)=>b.addEventListener('click',()=>{
    trackTrace();stopPlay();trEl.querySelectorAll('.pg-tabs button').forEach(x=>x.classList.toggle('on',x===b));
    cIdx=i;sIdx=0;renderTrace();
  }));
  trEl.querySelector('#tr-next').addEventListener('click',()=>{trackTrace();stopPlay();sIdx=(sIdx+1)%cases[cIdx].steps.length;renderTrace();});
  trEl.querySelector('#tr-reset').addEventListener('click',()=>{stopPlay();sIdx=0;renderTrace();});
  playBtn.addEventListener('click',()=>{
    trackTrace();
    if(timer){stopPlay();return;}
    playBtn.textContent='⏸ '+t('tr_pause');
    timer=setInterval(()=>{
      if(sIdx<cases[cIdx].steps.length-1){sIdx++;renderTrace();}
      else{stopPlay();}
    },2200);
  });
  const usp=new URLSearchParams(location.search);
  const qCase=usp.get('case');
  if(qCase){
    const idx=cases.findIndex((c,i)=>c.id===qCase||String(i+1)===qCase);
    if(idx>=0){cIdx=idx;trEl.querySelectorAll('.pg-tabs button').forEach((x,i)=>x.classList.toggle('on',i===cIdx));}
  }
  const qStep=parseInt(usp.get('step'),10);
  if(!isNaN(qStep)&&qStep>=1&&qStep<=cases[cIdx].steps.length)sIdx=qStep-1;
  document.addEventListener('nexa:lang',renderTrace);
  renderTrace();
}

/* INSERT_PLAYGROUND */

const probe=document.getElementById('mcp-probe');
if(probe){
  const state=probe.querySelector('#probe-state');
  const detail=probe.querySelector('#probe-detail');
  const ep=probe.dataset.endpoint;
  let status='probing',elapsed,tools=[],total;
  function showProbe(){
    state.textContent=t(status)+(status==='online'?' · '+elapsed+' ms':'');
    state.style.color=status==='online'?'var(--teal)':status==='offline'?'var(--pink)':'';
    detail.textContent=status!=='online'?ep:t('tools')+' · '+tools.length+' · '+
      (total===undefined?tools.join(', '):t('calls')+' · '+total);
  }
  document.addEventListener('nexa:lang',showProbe);
  showProbe();
  (async()=>{
    const start=performance.now();
    try{
      const r=await fetch(ep,{method:'POST',headers:{'content-type':'application/json','accept':'application/json, text/event-stream'},body:JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/list'})});
      const data=await r.json();
      if(!r.ok||!Array.isArray(data?.result?.tools))throw Error();
      tools=data.result.tools.map(tool=>tool.name);
      elapsed=Math.round(performance.now()-start);
      status='online';
      showProbe();
      try{
        const response=await fetch(ep.replace(/\/mcp$/,'/metrics'));
        if(response.ok){
          const metrics=await response.json();
          if(typeof metrics.total_7d==='number'){total=metrics.total_7d;showProbe();}
        }
      }catch{}
    }catch{status='offline';showProbe();}
  })();
}

const cv=document.getElementById('ribbons');if(!cv)return;
const ctx=cv.getContext('2d');let w,h,dpr=Math.min(devicePixelRatio||1,2),phase=0;
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const cols=[[61,139,255],[46,230,200],[155,123,255],[255,122,198]];
function size(){w=cv.clientWidth;h=cv.clientHeight;cv.width=w*dpr;cv.height=h*dpr;ctx.setTransform(dpr,0,0,dpr,0,0)}
function draw(){ctx.clearRect(0,0,w,h);ctx.globalCompositeOperation='lighter';
 for(let r=0;r<4;r++){const c=cols[r];
  for(let k=0;k<14;k++){ctx.beginPath();
   const amp=h*(.07+.025*r)+k*1.6,base=h*(.52+.07*(r-1.5)),ph=phase*(.35+.08*r)+r*1.7+k*.05;
   for(let x=-20;x<=w+20;x+=14){const y=base+Math.sin(x*.0024+ph)*amp+Math.sin(x*.0011-ph*.6+r)*amp*.6+k*2.2;x<0?ctx.moveTo(x,y):ctx.lineTo(x,y)}
   ctx.strokeStyle=`rgba(${c[0]},${c[1]},${c[2]},${.09+.05*Math.sin(k*.6)})`;ctx.lineWidth=1.1;ctx.stroke()}}
 ctx.globalCompositeOperation='source-over';phase+=.006;if(!still)requestAnimationFrame(draw)}
addEventListener('resize',size);size();draw();
})();
