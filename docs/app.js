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

/* Public Med123 projection. Only request records after a specific search. */
const escH=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const cities=Object.keys(dict.zh).filter(k=>k.startsWith('city_')&&/[\u3400-\u9fff]/.test(k));
function queryCity(input){
  if(!input)return '';
  const key=cities.find(k=>Object.values(dict).some(d=>d[k]?.toLowerCase()===input.toLowerCase()));
  return key?key.slice(5):input;
}
const cityName=raw=>t('city_'+queryCity(raw))||raw;
const medOrigin='https://med123.nxlongevity.com';
const medBase=()=>medOrigin+(lang()==='zh'?'/zh':'');
function institutionArgs(name,place,direction='',sites=true){
  const query=name.trim(), city=queryCity(place.trim());
  const valid=(value,max)=>!value||(value.length>=2 && value.length<=max &&
    /\p{L}/u.test(value) && !/\d{7}/.test(value.replace(/\D/g,'')) &&
    /^[\p{L}\p{M}\p{N} .,'&()（）·’\-]+$/u.test(value));
  if(!(query||city||direction)||!valid(query,80)||!valid(city,48))throw Error('med_filters');
  return {catalog:'med123-public',website_only:sites,locale:lang()==='zh'?'zh':'en',limit:3,
    ...(query?{query}:{}),...(city?{city}:{}),...(direction?{direction}:{})};
}
function institutionResults(data,sites=true){
  const link=(url,title)=>'<a href="'+escH(url)+'" target="_blank" rel="noreferrer">'+escH(title)+' ↗</a>';
  if(data?.catalog!=='med123-public'||!Array.isArray(data.results)||data.results.length>3||
     data.count!==data.results.length)throw Error('med_failure');
  if(!data.count)return escH(t(sites?'med_empty':'play_none'));
  const cards=data.results.map((item,i)=>{
    const site=item.evidence.find(e=>e.kind==='official_website');
    if((sites&&!site)||!/^https:\/\/med123\.nxlongevity\.com\/hospital\/[a-z0-9-]+$/.test(item.directory_url))
      throw Error('med_failure');
    const profile=item.directory_url.replace(medOrigin,medBase());
    const url=site&&new URL(site.source_url);
    if(url&&!['https:','http:'].includes(url.protocol))throw Error('med_failure');
    const name=lang()==='zh'?item.name_zh:item.name_en;
    const original=name?'':'<details><summary>'+escH(t('med_original'))+'</summary><bdi lang="zh">'+escH(item.name_zh)+'</bdi></details>';
    const city=t('city_'+item.city_zh)||(lang()==='zh'?item.city_zh:item.city_en);
    const tags=item.directions.map(id=>t('dir_'+id)).filter(Boolean);
    const official=!url?'':url.protocol==='https:'?link(site.source_url,t('med_official')):
      '<span>'+escH(t('med_http'))+' · <bdi>'+escH(site.source_url)+'</bdi></span>';
    const date=site?'<p>'+escH(t('med_checked'))+' · '+escH(site.checked_on||t('med_unknown'))+'</p>':'';
    return '<div class="v-card"><h5><bdi>'+escH(name||url?.hostname||'Med123 '+(i+1))+'</bdi></h5>'+original+
      '<p>'+escH([city,...tags].filter(Boolean).join(' · '))+'</p>'+date+
      '<div class="v-meta">'+official+link(profile,t('med_profile'))+'</div></div>';
  });
  return '<div class="v-sum"><b>Med123</b> · '+escH(t('med_matches'))+' · '+cards.length+
    (data.truncated?' · '+escH(t('med_more')):'')+'</div><div class="v-cards">'+cards.join('')+'</div>'+escH(t('med_note'));
}

const finder=document.getElementById('institutions');
if(finder){
  const form=finder.querySelector('form'),result=finder.querySelector('.med-results');
  const button=form.querySelector('button');
  const name=form.querySelector('#med-name'),city=form.querySelector('#med-city');
  let current=null,message='';
  function renderFinder(){
    city.placeholder=cityName('成都');
    name.placeholder=lang()==='zh'?'华西':'Qilu';
    finder.querySelector('[data-med-browse]').href=medBase()+'/search?evidence=site';
    if(!current){result.textContent=message?t(message):'';return;}
    try{result.innerHTML=institutionResults(current);}
    catch{result.textContent=t('med_failure');}
  }
  document.addEventListener('nexa:lang',renderFinder);
  renderFinder();
  // Counts are not inferred from the number of search hits or the legacy ranking lists.
  (async()=>{
    try{
      const res=await fetch(new URL('/directory/coverage',finder.dataset.endpoint),{signal:AbortSignal.timeout(9000)});
      if(!res.ok)return;
      const data=await res.json();
      if(data.source_url!==medOrigin+'/search?evidence=site'||!Number.isSafeInteger(data.website_count)||data.website_count<0)return;
      document.querySelectorAll('[data-website-count]').forEach(el=>{el.textContent=String(data.website_count);});
    }catch{ /* Keep the directory link usable without publishing an unconfirmed number. */ }
  })();
  form.addEventListener('submit',async event=>{
    event.preventDefault();
    if(button.disabled)return;
    current=null;
    let args;
    try{args=institutionArgs(name.value,city.value);}
    catch{message='med_filters';renderFinder();return;}
    button.disabled=true;
    message='play_pending';
    renderFinder();
    try{
      const res=await fetch(finder.dataset.endpoint,{method:'POST',cache:'no-store',
        headers:{'Content-Type':'application/json','Accept':'application/json, text/event-stream'},
        body:JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',params:{name:'hospital_search',arguments:args}})});
      const data=await res.json();
      const detail=data.result?.content?.[0]?.text||'';
      message=res.status===429||/quota reached/i.test(detail)?'med_limit':'med_failure';
      if(res.ok&&!data.result?.isError)current=data.result?.structuredContent;
    }catch{message='med_failure';}
    finally{button.disabled=false;renderFinder();}
  });
}

/* Live MCP Playground */
const pg=document.getElementById('mcp-pg');
if(pg){
  const endpoint=pg.dataset.endpoint;
  const fieldsEl=pg.querySelector('#pg-fields');
  const presetsEl=pg.querySelector('#pg-presets');
  const outEl=pg.querySelector('#pg-out');
  const visEl=pg.querySelector('#pg-vis');
  const statusEl=pg.querySelector('#pg-status');
  const curlBtn=pg.querySelector('#pg-curl');
  const label=key=>t('play_'+key);
  const L=key=>escH(label(key));
  const link=(url,title)=>/^https?:\/\//i.test(url||'')?`<a href="${escH(url)}" target="_blank" rel="noopener noreferrer">${escH(title)} ↗</a>`:'';
  const directions=['oncology','cardio-cerebrovascular','reproductive','checkup-longevity','orthopedics','aesthetics','tcm','hematology'];
  const specialty=k=>t('dir_'+k)||k;
  const countries=[['france','France',28],['uae','United Arab Emirates',21],['russia','Russia',14],['thailand','Thailand',15],['united-states','United States',10]];
  const credentialIds=['fudan-cancer','cams-hematology','cacms-guanganmen','pumch'];
  const presets={
    visa_entry_options:countries.map(([country,nationality,stay_days])=>({
      text:()=>`${t('country_'+country)} · ${stay_days} ${t('days')}`,v:{nationality,stay_days,entry_date:'2027-03-10'}
    })),
    credential_lookup:credentialIds.map(id=>({text:()=>t('hospital_'+id),v:{id}})),
    cost_checklist:['hematology','tcm','oncology','orthopedics','reproductive'].map(direction=>({text:()=>specialty(direction),v:{direction}})),
    hospital_search:[['成都',''],['北京','oncology'],['济南',''],['','hematology']].map(([city,direction])=>({
      text:()=>[cityName(city),specialty(direction)].filter(Boolean).join(' · '),v:{city,direction}
    })),
    compare_quotes:[
      {text:()=>label('ortho'),v:{direction:'orthopedics',quotes:[{label:'Quote A',currency:'CNY',items:[{name:'Procedure',amount:80000},{name:'Rehabilitation',included:true},{name:'Follow-up',included:false}]},{label:'Quote B',currency:'CNY',items:[{name:'Procedure',amount:70000},{name:'Rehabilitation'},{name:'Follow-up',included:true}]}]}},
      {text:()=>label('currencies'),v:{direction:'orthopedics',quotes:[{label:'Hospital A',currency:'CNY',items:[{name:'Knee Arthroplasty',amount:95000},{name:'Implant',amount:28000}]},{label:'Hospital B',currency:'USD',items:[{name:'Knee Arthroplasty',amount:14500},{name:'Implant',included:true},{name:'Physiotherapy',included:true},{name:'ICU Contingency'}]}]}}
    ]
  };
  const qTool=new URLSearchParams(location.search).get('tool');
  let tool=Object.hasOwn(presets,qTool)?qTool:'visa_entry_options';
  let view='visual',preset=0,lastReq=null,lastRes=null,state='pending',timing='';

  function renderForm(){
    const v=presets[tool][preset].v;
    const field=(id,title,html)=>`<div class="pg-field"><label for="${id}">${escH(title)}</label>${html}</div>`;
    const input=(id,title,value,attrs='')=>field(id,title,`<input id="${id}" value="${escH(value)}" ${attrs}>`);
    const select=(id,any)=>field(id,label('specialty'),`<select id="${id}">${(any?['',...directions]:directions).map(o=>
      `<option value="${o}"${o===v.direction?' selected':''}>${escH(o?specialty(o):label('all'))}</option>`).join('')}</select>`);
    if(tool==='visa_entry_options'){
      fieldsEl.innerHTML=input('f-nat',label('country'),v.nationality,'dir="ltr"')+
        '<div class="pg-row">'+input('f-days',label('days'),v.stay_days,'type="number" min="1" max="365"')+
        input('f-date',label('entry'),v.entry_date,'type="date"')+'</div>';
    }else if(tool==='credential_lookup'){
      fieldsEl.innerHTML=input('f-name',label('name'),t('hospital_'+v.id),'dir="auto"');
    }else if(tool==='hospital_search'){
      const hint=['成都','北京','济南'].map(cityName).join(' / ');
      fieldsEl.innerHTML=input('f-query',t('med_name'),'','dir="auto" maxlength="80"')+
        '<div class="pg-row">'+input('f-city',t('tbl_city'),cityName(v.city),`placeholder="${escH(hint)}" dir="auto" maxlength="48"`)+select('f-hdir',true)+'</div>'+
        '<label class="med-check"><input id="f-sites" type="checkbox" checked>'+escH(t('med_only'))+'</label>'+
        '<div class="finder-foot">'+escH(t('med_hint'))+'</div>';
    }else if(tool==='compare_quotes'){
      fieldsEl.innerHTML=field('f-quotes',label('quotes'),'<textarea id="f-quotes" dir="ltr" spellcheck="false"></textarea>');
      fieldsEl.querySelector('textarea').value=JSON.stringify(v,null,2);
    }else fieldsEl.innerHTML=select('f-dir',false);
    presetsEl.innerHTML=presets[tool].map((p,i)=>`<button type="button" data-p="${i}">${escH(p.text())}</button>`).join('');
  }
  presetsEl.addEventListener('click',e=>{
    const button=e.target.closest('button[data-p]');
    if(!button)return;
    preset=Number(button.dataset.p);
    renderForm();nxTrack('playground_run');runCall();
  });
  fieldsEl.addEventListener('input',e=>{e.target.dataset.edited='1';});
  fieldsEl.addEventListener('change',e=>{e.target.dataset.edited='1';});

  function buildArgs(){
    const val=id=>fieldsEl.querySelector(id).value.trim();
    if(tool==='visa_entry_options'){
      const a={nationality:val('#f-nat'),purpose:'medical'};
      const days=parseInt(val('#f-days'),10);
      if(!isNaN(days))a.stay_days=days;
      if(val('#f-date'))a.entry_date=val('#f-date');
      return a;
    }
    if(tool==='credential_lookup')return{name:val('#f-name')};
    if(tool==='hospital_search'){
      return institutionArgs(val('#f-query'),val('#f-city'),val('#f-hdir'),fieldsEl.querySelector('#f-sites').checked);
    }
    if(tool==='compare_quotes')return JSON.parse(val('#f-quotes')||'{}');
    return{direction:val('#f-dir')};
  }
  const asOf=d=>d.as_of?`${L('asof')} <bdi>${escH(d.as_of)}</bdi>`:'';
  function visaResults(d){
    const routes=[['Unilateral','route_unilateral_title'],['Mutual','route_mutual_title'],['240-hour','route_t240_title'],['Hainan','play_hainan'],['Apply','play_visa']];
    const sources=new Set();
    const cards=(d.options||[]).map(o=>{
      if(o.source?.url)sources.add(o.source.url);
      const route=routes.find(([prefix])=>o.route?.startsWith(prefix));
      const cls=o.may_apply===true?'ok':o.may_apply===false?'dim':'warn';
      const details=[];
      if(typeof o.max_days==='number')details.push(label('limit')+' '+o.max_days);
      else if(o.max_days?.startsWith?.('less than 30'))details.push(label('under30'));
      if(o.valid_from||o.in_force_since)details.push(label('from')+' '+(o.valid_from||o.in_force_since));
      if(o.valid_until)details.push(label('until')+' '+o.valid_until);
      if(o.note)details.push(label(o.note.includes('Ecuador')?'reciprocity':route?.[0]==='Apply'?'embassy':'unknown'));
      return `<div class="v-card ${cls}"><div class="top"><h5>${escH(route?t(route[1]):label('unknown'))}</h5><span class="v-st ${cls}">${L(cls==='ok'?'possible':cls==='dim'?'no':'check')}</span></div><p>${escH(details.join(' · '))}</p></div>`;
    }).join('');
    const summary=d.summary||'';
    const title=summary.startsWith('Apply for a visa')?'visa':summary.includes('by nationality')?'medical':
      ['Hong Kong','Macao','Taiwan'].includes(d.nationality)?'permit':d.nationality==='China'?'prc':'unknown';
    const risks=(d.risks||[]).map(r=>{
      if(r.startsWith('Planned exit'))return [label('expiry'),d.estimated_exit].filter(Boolean).join(' ');
      if(r.startsWith('Long stays'))return label('long');
      if(r.includes("not in this dataset"))return t('route_req_desc');
      if(r.startsWith('Published visa-free'))return title==='medical'?'':label('medical');
      return label('unknown');
    }).filter(Boolean);
    const risk=risks.length?`<div class="v-risk"><b>⚠ ${L('risks')}</b><ul>${risks.map(x=>`<li>${escH(x)}</li>`).join('')}</ul></div>`:'';
    for(const s of d.sources||[])sources.add(s.url||s);
    const links=[...sources].map((s,i)=>link(s,t('source')+' '+(i+1))).join(' · ');
    const country=Object.keys(dict.en).find(k=>k.startsWith('country_')&&dict.en[k]===d.nationality);
    return `<div class="v-sum"><b>${escH(country?t(country):d.nationality)}</b> · ${L(title)}</div><div class="v-cards">${cards}</div>${risk}<div class="v-meta"><span>${asOf(d)}</span><span>${links}</span></div>`;
  }
  function quoteResults(d){
    // Localize only our examples, never rename user-authored quote items.
    const demo=JSON.stringify(lastReq.params.arguments)===JSON.stringify(presets.compare_quotes[preset].v);
    const display=name=>demo?(label('quote_'+name)||name):name;
    const names=d.listed_totals.map((q,i)=>display(q.label||q.quote||String(i+1)));
    const totals=d.listed_totals.map((q,i)=>`<span class="v-st priced">${escH(names[i])} · ${escH(q.currency)} ${escH(q.listed_total)}</span>`).join(' ');
    const warning=d.mixed_currencies?`<div class="v-risk">⚠ ${L('mixed')}</div>`:'';
    const rows=(d.table||[]).map(r=>`<tr><td><b>${escH(display(r.item))}</b></td>${r.statuses.map((st,i)=>{
      const n=r.amounts?.[i]??r.values?.[i];
      return `<td><span class="v-st ${escH(st)}">${L(st)}${typeof n==='number'?' · '+n:''}</span></td>`;
    }).join('')}</tr>`).join('');
    const gaps=(d.gaps||[]).map((g,i)=>{
      const parts=['excluded','unpriced','missing'].filter(s=>g[s+'_items']?.length)
        .map(s=>label(s)+' · '+g[s+'_items'].map(display).join(', '));
      return parts.length?`<div class="v-card warn"><div class="top"><h5>${L('ask')} ${escH(names[i])}</h5></div><p>${escH(parts.join(' · '))}</p></div>`:'';
    }).join('');
    return `<div class="v-sum"><b>${L('totals')}</b><div class="v-chips">${totals}</div></div>${warning}<table class="v-tbl"><thead><tr><th>${L('item')}</th>${names.map(n=>`<th>${escH(n)}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table><div class="v-cards">${gaps}</div>`;
  }

  function checklist(d){
    const rows=['medical_items','travel_items','service_items'].map(key=>{
      const items=d[key]||[];
      const chips=items.map(x=>`<span class="v-chip">${escH(label('item_'+x)||x)}</span>`).join('');
      return chips?`<div class="v-card"><div class="top"><h5>${L(key)}</h5><span class="v-st dim">${items.length}</span></div><div class="v-chips">${chips}</div></div>`:'';
    }).join('');
    const risks=d.common_hidden_costs||d.hidden_costs||[];
    const warn=risks.length?`<div class="v-risk"><b>⚠ ${L('hidden')}</b><ul>${risks.map(x=>`<li>${escH(label('item_'+x)||x)}</li>`).join('')}</ul></div>`:'';
    return `<div class="v-sum"><b>${escH(specialty(d.direction))}</b> · ${L('costnote')}</div><div class="v-cards">${rows}</div>${warn}<div class="v-meta">${asOf(d)}</div>`;
  }

  function directory(d){
    if(tool==='hospital_search')return '<div class="med-results">'+institutionResults(d,lastReq.params.arguments.website_only)+'</div>';
    const cards=(d.results||[]).map(h=>{
      const name=lang()==='zh'?(h.name_zh||h.title||h.name_en):(h.name_en||h.title||h.name_zh);
      const place=[cityName(h.city),label(h.type)||h.type].filter(Boolean).join(' · ');
      const tags=(h.directions||[h.direction]).filter(Boolean).map(specialty);
      const ranks=(h.rankings||[h.ranking]).filter(x=>x?.rank).map(x=>[t('tbl_rank'),x.rank,x.year].filter(Boolean).join(' '));
      const checked=h.verified_on?label('verified')+' '+h.verified_on:'';
      const info=[...tags,...ranks,checked,h.id].filter(Boolean).join(' · ');
      return `<div class="v-card"><div class="top"><h5>${escH(name)}</h5><span class="v-st ok">${escH(place)}</span></div><p>${escH(info)}</p><div class="v-meta">${link(h.source_url,t('source'))}</div></div>`;
    }).join('');
    return `<div class="v-sum"><b>${L(d.found?'found':'notfound')}</b></div><div class="v-cards">${cards}</div><div class="v-risk">${L('verify')}</div>`;
  }

  function renderOut(){
    const visual=view==='visual';
    visEl.style.display=visual?'flex':'none';
    outEl.style.display=visual?'none':'block';
    statusEl.className='pg-pill '+(state==='ok'?'ok':state==='pending'?'':'err');
    const statusText=state.startsWith('med_')?t(state):label(state);
    statusEl.textContent=state==='ok'?timing:statusText;
    const raw=lastRes?.result?.content?.[0]?.text;
    let result=lastRes?.result?.structuredContent||lastRes;
    if(raw){try{result=JSON.parse(raw);}catch{result=raw;}}
    const data=view==='req'?lastReq:view==='raw'?lastRes:result;
    outEl.textContent=data==null?'':JSON.stringify(data,null,2);
    if(state!=='ok'){
      visEl.textContent=statusText;
      return;
    }
    try{
      if(!result||typeof result!=='object')throw Error();
      const renderer={visa_entry_options:visaResults,compare_quotes:quoteResults,cost_checklist:checklist,
        hospital_search:directory,credential_lookup:directory}[tool];
      visEl.innerHTML=renderer(result);
    }catch{visEl.textContent=label('unknown');}
  }

  async function runCall(){
    lastReq=null;lastRes=null;
    if(curlBtn)curlBtn.dataset.copy='';
    let args;
    try{args=buildArgs();}
    catch{state=tool==='hospital_search'?'med_filters':'invalid';renderOut();return;}
    const payload={jsonrpc:'2.0',id:Date.now(),method:'tools/call',params:{name:tool,arguments:args}};
    lastReq=payload;
    const body=JSON.stringify(payload);
    if(curlBtn)curlBtn.dataset.copy=`curl -s -X POST ${endpoint} -H 'content-type: application/json' -H 'accept: application/json, text/event-stream' -d '${body.replaceAll("'","'\\''")}'`;
    state='pending';renderOut();
    const start=performance.now();
    try{
      const r=await fetch(endpoint,{method:'POST',headers:{'content-type':'application/json','accept':'application/json, text/event-stream'},body});
      const data=await r.json();
      if(lastReq!==payload)return;
      lastRes=data;
      state=r.ok&&!data.error&&!data.result?.isError?'ok':'failed';
      if(tool==='hospital_search'&&state==='failed')state=r.status===429||/quota reached/i.test(data.result?.content?.[0]?.text||'')?'med_limit':'med_failure';
      timing=`${r.status} · ${Math.round(performance.now()-start)} ms`;
    }catch{
      if(lastReq!==payload)return;
      state='network';
    }
    renderOut();
  }

  function selectTool(){
    pg.querySelectorAll('.pg-tabs button').forEach(b=>b.classList.toggle('on',b.dataset.tool===tool));
    preset=0;renderForm();runCall();
  }
  pg.querySelectorAll('.pg-tabs button').forEach(b=>b.addEventListener('click',()=>{
    tool=b.dataset.tool;nxTrack('playground_run');selectTool();
  }));
  pg.querySelectorAll('.pg-view-tabs button').forEach(b=>b.addEventListener('click',()=>{
    pg.querySelectorAll('.pg-view-tabs button').forEach(x=>x.classList.toggle('on',x===b));
    view=b.dataset.v;renderOut();
  }));
  pg.querySelector('#pg-run').addEventListener('click',()=>{nxTrack('playground_run');runCall();});
  // Language changes are display-only. Keep drafts (even invalid JSON) and
  // never replay an MCP request or charge quota for changing the UI language.
  document.addEventListener('nexa:lang',()=>{
    const edits=Array.from(fieldsEl.querySelectorAll('[data-edited]'),field=>[field.id,field.type==='checkbox'?field.checked:field.value]);
    renderForm();
    for(const [id,value] of edits){
      const field=fieldsEl.querySelector('#'+id);
      if(field.type==='checkbox')field.checked=value;
      else field.value=value;
      field.dataset.edited='1';
    }
    renderOut();
  });
  selectTool();
}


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
