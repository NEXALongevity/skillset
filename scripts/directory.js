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
