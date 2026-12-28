/* Render only the public aggregate data; never contact private GitHub repos. */
(() => {
  'use strict';
  const DAY = 86400000;
  const el = id => document.getElementById(id);
  const date = value => new Date(value+'T00:00:00Z');
  const iso = value => value.toISOString().slice(0,10);
  const fmt = new Intl.DateTimeFormat('en',{month:'short',day:'numeric',timeZone:'UTC'});
  const level = n => n===0?0:n<10?1:n<30?2:n<75?3:4;
  function render(data){
    if(!data || !Array.isArray(data.days) || data.days.length!==90 || !/^\d{4}-\d{2}-\d{2}T/.test(data.as_of) || typeof data.scope!=='string')throw Error('Invalid aggregate data');
    const start=date(data.start), end=date(data.end);
    if(!Number.isFinite(+start)||!Number.isFinite(+end)||+end-+start!==89*DAY)throw Error('Invalid range');
    data.days.forEach((d,i)=>{if(d.date!==iso(new Date(+start+i*DAY))||!Number.isSafeInteger(d.count)||d.count<0)throw Error('Invalid date/count')});
    const counts=data.days.map(d=>d.count),total=counts.reduce((a,b)=>a+b,0),active=counts.filter(n=>n>0).length;
    el('activity-total').textContent=total.toLocaleString('en-US');el('activity-days').textContent=active+' / 90';
    el('activity-range').textContent=fmt.format(start)+' – '+fmt.format(end)+' (UTC)';
    const refreshed = new Date(data.as_of);
    if(!Number.isFinite(+refreshed))throw Error('Invalid refresh timestamp');
    const hours=Math.max(0,(Date.now()-+refreshed)/3600000);
    if(hours>48)el('activity-range').textContent+=' · Last available snapshot';
    const grid=el('activity-grid');
    const offset=start.getUTCDay(),weeks=Math.ceil((offset+data.days.length)/7);grid.style.setProperty('--weeks',String(weeks));
    grid.setAttribute('aria-label',total+' commits on '+active+' active days over the shown 90-day period, including AI-assisted personal-project work.');
    for(let i=0;i<offset;i++){const blank=document.createElement('span');blank.className='activity-cell blank';grid.append(blank)}
    data.days.forEach((d,i)=>{
      const cell=document.createElement('span');cell.className='activity-cell level-'+level(d.count);cell.title=d.date+': '+d.count+' commits';grid.append(cell);
    });
    el('activity-loaded').hidden=false;el('activity-status').hidden=true;
  }
  fetch('/activity.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('Unavailable');return r.json()}).then(render).catch(()=>{el('activity-status').textContent='Activity data is temporarily unavailable.'});
})();
