/* Render only the public aggregate data; never contact private GitHub repos. */
(() => {
  'use strict';
  const DAY = 86400000;
  const DISPLAY_DAYS = 30;
  const CACHE_KEY = 'portfolio-activity-snapshot-v1';
  const el = id => document.getElementById(id);
  const date = value => new Date(value+'T00:00:00Z');
  const iso = value => value.toISOString().slice(0,10);
  const fmt = new Intl.DateTimeFormat('en',{month:'short',day:'numeric',timeZone:'UTC'});
  const level = n => n===0?0:n<10?1:n<30?2:n<75?3:4;
  function validate(data){
    if(!data || !Array.isArray(data.days) || data.days.length!==90 || !/^\d{4}-\d{2}-\d{2}T/.test(data.as_of) || typeof data.scope!=='string')throw Error('Invalid aggregate data');
    const start=date(data.start), end=date(data.end);
    if(!Number.isFinite(+start)||!Number.isFinite(+end)||+end-+start!==89*DAY)throw Error('Invalid range');
    data.days.forEach((d,i)=>{if(d.date!==iso(new Date(+start+i*DAY))||!Number.isSafeInteger(d.count)||d.count<0)throw Error('Invalid date/count')});
    const refreshed = new Date(data.as_of);
    if(!Number.isFinite(+refreshed)||iso(refreshed)!==data.end)throw Error('Invalid refresh timestamp');
    return {start,end,refreshed};
  }
  function render(data,fallback=false){
    const {end,refreshed}=validate(data);
    const days=data.days.slice(-DISPLAY_DAYS),start=date(days[0].date);
    const counts=days.map(d=>d.count),total=counts.reduce((a,b)=>a+b,0),active=counts.filter(n=>n>0).length;
    el('activity-total').textContent=total.toLocaleString('en-US');el('activity-days').textContent=active+' / '+DISPLAY_DAYS;
    el('activity-range').textContent=fmt.format(start)+' – '+fmt.format(end)+' (UTC)';
    const hours=Math.max(0,(Date.now()-+refreshed)/3600000);
    if(fallback||hours>48)el('activity-range').textContent+=' · Last available snapshot';
    const grid=el('activity-grid');grid.replaceChildren();
    const offset=start.getUTCDay();
    grid.setAttribute('aria-label',total+' commits on '+active+' active days over the shown '+DISPLAY_DAYS+'-day period, including AI-assisted personal-project work.');
    for(let i=0;i<offset;i++){const blank=document.createElement('span');blank.className='activity-cell blank';grid.append(blank)}
    days.forEach(d=>{
      const cell=document.createElement('span');cell.className='activity-cell level-'+level(d.count);cell.title=d.date+': '+d.count+' commits';cell.textContent=String(Number(d.date.slice(-2)));grid.append(cell);
    });
    el('activity-loaded').hidden=false;el('activity-status').hidden=true;
  }
  // Store only the already-public aggregate; never a user identifier.
  function cacheSnapshot(data){
    try{localStorage.setItem(CACHE_KEY,JSON.stringify(data))}catch(_){}
  }
  function cachedSnapshot(){
    try{const data=JSON.parse(localStorage.getItem(CACHE_KEY));validate(data);return data}catch(_){return null}
  }
  async function requestSnapshot(retry){
    const controller=new AbortController();
    const timeout=setTimeout(()=>controller.abort(),6000);
    try{
      const response=retry
        ?await fetch('/activity.json?retry='+Date.now(),{cache:'no-store',signal:controller.signal})
        :await fetch('/activity.json',{cache:'no-cache',signal:controller.signal});
      if(!response.ok)throw Error('Unavailable');
      const data=await response.json();validate(data);return data;
    }finally{clearTimeout(timeout)}
  }
  async function load(){
    const status=el('activity-status');
    status.textContent='Loading the latest activity snapshot…';status.hidden=false;
    try{
      let data;
      try{data=await requestSnapshot(false)}
      catch(_){status.textContent='Retrying activity snapshot…';data=await requestSnapshot(true)}
      render(data);cacheSnapshot(data);
    }catch(_){
      const last=cachedSnapshot();
      if(last){render(last,true);return}
      status.textContent='Activity data is temporarily unavailable. ';
      const retry=document.createElement('button');retry.type='button';
      retry.className='activity-retry';retry.textContent='Try again';
      retry.addEventListener('click',load,{once:true});status.append(retry);
    }
  }
  load();
})();
