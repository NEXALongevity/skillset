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
  const escH=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const label=key=>t('play_'+key);
  const L=key=>escH(label(key));
  const link=(url,title)=>/^https?:\/\//i.test(url||'')?`<a href="${escH(url)}" target="_blank" rel="noopener noreferrer">${escH(title)} ↗</a>`:'';
  const directions=['oncology','cardio-cerebrovascular','reproductive','checkup-longevity','orthopedics','aesthetics','tcm','hematology'];
  const specialty=k=>t('dir_'+k)||k;
  // The snapshot matches Chinese cities. Display localized names, map exact
  // translations to the same public query and leave free-form inputs alone.
  const cities=Object.keys(dict.zh).filter(k=>k.startsWith('city_')&&/[\u3400-\u9fff]/.test(k));
  function queryCity(input){
    if(!input)return '';
    const match=cities.find(k=>Object.values(dict).some(d=>d[k]?.toLowerCase()===input.toLowerCase()));
    return match?match.slice(5):input;
  }
  const cityName=raw=>t('city_'+queryCity(raw))||raw;
  const countries=[['france','France',28],['uae','United Arab Emirates',21],['russia','Russia',14],['thailand','Thailand',15],['united-states','United States',10]];
  const credentialIds=['fudan-cancer','cams-hematology','cacms-guanganmen','pumch'];
  const presets={
    visa_entry_options:countries.map(([country,nationality,stay_days])=>({
      text:()=>`${t('country_'+country)} · ${stay_days} ${t('days')}`,v:{nationality,stay_days,entry_date:'2027-03-10'}
    })),
    credential_lookup:credentialIds.map(id=>({text:()=>t('hospital_'+id),v:{id}})),
    cost_checklist:['hematology','tcm','oncology','orthopedics','reproductive'].map(direction=>({text:()=>specialty(direction),v:{direction}})),
    hospital_search:[['上海','oncology'],['北京','hematology'],['','tcm'],['广州','']].map(([city,direction])=>({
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
      const hint=['上海','北京','广州'].map(cityName).join(' / ');
      fieldsEl.innerHTML='<div class="pg-row">'+input('f-city',t('tbl_city'),cityName(v.city),`placeholder="${escH(hint)}" dir="auto"`)+select('f-hdir',true)+'</div>';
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
      const a={limit:5,locale:lang()};
      if(val('#f-city'))a.city=queryCity(val('#f-city'));
      if(val('#f-hdir'))a.direction=val('#f-hdir');
      return a;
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
    const credentials=tool==='credential_lookup';
    const cards=(d.results||[]).map(h=>{
      const name=lang()==='zh'?(h.name_zh||h.title||h.name_en):(h.name_en||h.title||h.name_zh);
      const place=[cityName(h.city),label(h.type)||h.type].filter(Boolean).join(' · ');
      const tags=(h.directions||[h.direction]).filter(Boolean).map(specialty);
      const ranks=(h.rankings||[h.ranking]).filter(x=>x?.rank).map(x=>[t('tbl_rank'),x.rank,x.year].filter(Boolean).join(' '));
      const checked=h.verified_on?label('verified')+' '+h.verified_on:'';
      const info=[...tags,...ranks,checked,credentials?h.id:null].filter(Boolean).join(' · ');
      return `<div class="v-card"><div class="top"><h5>${escH(name)}</h5><span class="v-st ok">${escH(place)}</span></div><p>${escH(info)}</p><div class="v-meta">${link(h.source_url,t('source'))}</div></div>`;
    }).join('');
    if(credentials)return `<div class="v-sum"><b>${L(d.found?'found':'notfound')}</b></div><div class="v-cards">${cards}</div><div class="v-risk">${L('verify')}</div>`;
    const source=d.data_source?.startsWith('NEXA open knowledge')?label('snapshot'):d.data_source;
    return `<div class="v-sum"><b>${L('hospitals')} · ${escH(d.count??d.results?.length??0)}</b> · ${escH(source)}</div><div class="v-cards">${cards||L('none')}</div><div class="v-meta"><span>${asOf(d)}</span>${link(d.consult,label('care'))}</div>`;
  }

  function renderOut(){
    const visual=view==='visual';
    visEl.style.display=visual?'flex':'none';
    outEl.style.display=visual?'none':'block';
    statusEl.className='pg-pill '+(state==='ok'?'ok':state==='pending'?'':'err');
    statusEl.textContent=state==='ok'?timing:label(state);
    const raw=lastRes?.result?.content?.[0]?.text;
    let result=lastRes?.result?.structuredContent||lastRes;
    if(raw){try{result=JSON.parse(raw);}catch{result=raw;}}
    const data=view==='req'?lastReq:view==='raw'?lastRes:result;
    outEl.textContent=data==null?'':JSON.stringify(data,null,2);
    if(state!=='ok'){
      visEl.textContent=label(state);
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
    catch{state='invalid';renderOut();return;}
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
    const edits=Array.from(fieldsEl.querySelectorAll('[data-edited]'),field=>[field.id,field.value]);
    renderForm();
    for(const [id,value] of edits){
      const field=fieldsEl.querySelector('#'+id);
      field.value=value;
      field.dataset.edited='1';
    }
    renderOut();
  });
  selectTool();
}
