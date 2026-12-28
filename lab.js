'use strict';
const Lab=(()=>{
 const keyOf=k=>k.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
 const number=n=>n.toLocaleString('en-US',{maximumFractionDigits:3});
 const volume=w=>({perRun:w.filesPerRun*w.fileSizeMB/1024,day:w.filesPerRun*w.fileSizeMB/1024*w.runsPerDay,runs:w.runsPerDay*w.daysPerMonth,files:w.filesPerRun*w.runsPerDay*w.daysPerMonth,monthly:w.filesPerRun*w.fileSizeMB/1024*w.runsPerDay*w.daysPerMonth});
 function quantity(c,w){const v=volume(w);switch(c.type){
 case 'run-hour':return Math.max(c.minMinutes/60,c.startupMinutes/60+v.perRun/c.throughputGBh)*v.runs;
 case 'fixed-hour':return c.hoursPerDay*w.daysPerMonth;
 case 'per-run':return v.runs;
 case 'input-gb':return v.monthly;
 case 'storage-gb-month':return v.day*w.retentionDays*c.multiplier;
 case 'file-1000':return v.files/1000;
 default:throw Error('Unknown resource meter: '+c.type);
 }}
 const vRuns=w=>Math.max(1,w.runsPerDay*w.daysPerMonth);
 function breakdown(m,w){return m.components.map(c=>{const q=quantity(c,w);return {quantity:q,usage:c.resourceUnit==='Not estimated'?null:q*c.units*c.resourceFactor,meter:c.resourceUnit,overlap:c.type==='run-hour'&&w.runsPerDay>0&&q/w.daysPerMonth>24,missTarget:c.type==='run-hour'&&w.runsPerDay>0&&q/vRuns(w)*60>w.targetMinutes,minutes:c.type==='run-hour'&&w.runsPerDay>0?q/vRuns(w)*60:null};});}
 function totals(rows){const out={};for(const r of rows)if(r.usage!==null&&r.meter!=='Not estimated')out[r.meter]=(out[r.meter]??0)+r.usage;return out;}
 function compare(b,p){return {difference:b-p,pct:b===0?null:(b-p)/b*100};}
 function start(){
  const form=document.querySelector('#compute-calculator');
  if(form){
   const m=JSON.parse(document.getElementById('lab-model').textContent),options=['baseline','proposed'];
   function read(){const w={};const configs={baseline:{components:[]},proposed:{components:[]}};
    for(const k of options)configs[k].components=m[k].components.map(c=>({...c}));
    for(const el of form.querySelectorAll('input[type=number]')){if(!el.checkValidity()||el.value==='')return null;const val=Number(el.value);if(!Number.isFinite(val))return null;
    if(el.dataset.workload)w[el.dataset.workload]=val;else configs[el.dataset.side].components[Number(el.dataset.index)][el.dataset.field]=val;
    }return {w,configs};
   }
   function update(){const x=read();const status=document.getElementById('estimate-status');if(!x){status.textContent='Enter valid values within the indicated limits to calculate resource estimates.';for(const a of form.querySelectorAll('[data-estimate]'))a.textContent='—';return;}
    const {w,configs}=x,v=volume(w);let bySide={},overlap=false,missTarget=false;
    for (const k of options){const list=breakdown(configs[k],w);bySide[k]=totals(list);overlap||=list.some(c=>c.overlap||(w.runsPerDay>0&&c.minutes!==null&&c.minutes>1440/w.runsPerDay));missTarget||=list.some(c=>c.missTarget);
      list.forEach((c,i)=>{document.getElementById(k+'-amount-'+i).textContent=c.usage===null?'Not estimated':number(c.usage)+' '+c.meter;document.getElementById(k+'-quantity-'+i).textContent=number(c.quantity)+(c.minutes===null?'':' · '+number(c.minutes)+' min/run');});
    }
    for(const key of new Set([...Object.keys(bySide.baseline),...Object.keys(bySide.proposed)])){const slug=keyOf(key),b=document.getElementById('baseline-'+slug),p=document.getElementById('proposed-'+slug),d=document.getElementById('difference-'+slug);if(!b||!p||!d)continue;
      const bv=bySide.baseline[key],pv=bySide.proposed[key];
      b.textContent=bv===undefined?'—':number(bv);p.textContent=pv===undefined?'—':number(pv);
      if(bv===undefined||pv===undefined)d.textContent='Not like-for-like';
      else {const c=compare(bv,pv);d.textContent=(c.difference>=0?'−':'+')+number(Math.abs(c.difference))+(c.pct===null?' (zero baseline)':' ('+Math.abs(c.pct).toFixed(1)+'%)');}
    }
    document.getElementById('volume-day').textContent=number(v.day)+' GB/day';
    document.getElementById('volume-month').textContent=number(v.monthly)+' GB/month';const windowMinutes=Math.min(w.targetMinutes,w.runsPerDay>0?1440/w.runsPerDay:w.targetMinutes);document.getElementById('target-throughput').textContent=number(v.perRun/(windowMinutes/60))+' GB/hour in '+number(windowMinutes)+' min effective window (before startup)';
    status.textContent=overlap?'Warning: an estimated run exceeds the scheduling interval or total daily window. Recheck throughput, parallelism and scheduling.':missTarget?'Warning: at least one run exceeds the requested processing window; benchmark representative workload before sizing.':'Illustrative resource estimates, not measured consumption or guaranteed performance.';
   }
   form.addEventListener('input',update);form.addEventListener('submit',e=>e.preventDefault());form.addEventListener('reset',()=>setTimeout(update,0));update();
  }
  const helper=document.querySelector('.capacity-helper');if(helper){
   const size=document.getElementById('capacity-size'),count=document.getElementById('capacity-count'),result=document.getElementById('capacity-result'),status=document.getElementById('capacity-status'),apply=document.getElementById('capacity-apply'),target=document.getElementById('capacity-target');
   const platform=helper.dataset.platform;
   function convert(){if(size.value===''||count.value===''||!size.checkValidity()||!count.checkValidity())return null;const n=Number(size.value)*Number(count.value);return Number.isFinite(n)&&n>=0?n:null;}
   function refresh(){const v=convert();result.textContent=v===null?'Enter valid assumptions':number(v)+(platform==='Snowflake'?' credits/hour':platform==='Fabric'?' CU-equivalent':' DBUs/hour');if(apply)apply.disabled=v===null;}
   size.addEventListener('input',refresh);size.addEventListener('change',refresh);count.addEventListener('input',refresh);
   if(apply)apply.addEventListener('click',()=>{const value=convert();if(value===null)return;const [side,i]=target.value.split('-');const find=field=>form.querySelector('[data-side="'+side+'"][data-index="'+i+'"][data-field="'+field+'"]');
     const units=find('units');if(units){units.value=count.value;const factor=find('resourceFactor');if(factor)factor.value=size.value;
      units.closest('details').open=true;units.dispatchEvent(new Event('input',{bubbles:true}));status.textContent='Applied to '+target.options[target.selectedIndex].text+'. Other components were unchanged.';}});
   refresh();
  }
  const filter=document.querySelector('#lab-filters');if(filter){
   const cards=[...document.querySelectorAll('.lab-card')],count=document.getElementById('lab-count'),pagination=document.getElementById('lab-pagination'),previous=document.getElementById('lab-prev'),next=document.getElementById('lab-next'),pageLabel=document.getElementById('lab-page');
   const pageSize=pagination&&previous&&next&&pageLabel?6:Math.max(cards.length,1);let page=1;
   function render(){
    const matching=cards.filter(a=>(filter.platform.value==='all'||filter.platform.value===a.dataset.platform)&&(filter.level.value==='all'||filter.level.value===a.dataset.level));
    const pages=Math.max(1,Math.ceil(matching.length/pageSize));page=Math.min(pages,Math.max(1,page));const start=(page-1)*pageSize,end=Math.min(start+pageSize,matching.length);
    const visible=new Set(matching.slice(start,end));for(const card of cards)card.hidden=!visible.has(card);
    count.textContent=matching.length?'Showing '+(start+1)+'–'+end+' of '+matching.length+' designs':'No matching designs';
    if(pagination&&previous&&next&&pageLabel){pageLabel.textContent='Page '+page+' of '+pages;previous.disabled=page===1;next.disabled=page>=pages;pagination.hidden=pages===1;}
   }
   filter.addEventListener('change',()=>{page=1;render();});
   if(previous&&next){previous.addEventListener('click',()=>{page--;render();});next.addEventListener('click',()=>{page++;render();});}
   filter.hidden=false;render();
  }
  const theme=document.getElementById('theme');if(theme){theme.hidden=false;let stored;try{stored=localStorage.getItem('theme')}catch{}const root=document.documentElement;root.dataset.theme=stored==='dark'||(stored!=='light'&&matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light';theme.addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('theme',root.dataset.theme)}catch{}});}
 }
 if(typeof document!=='undefined')document.addEventListener('DOMContentLoaded',start);
 return {volume,quantity,breakdown,totals,compare};
})();
if(typeof module!=='undefined')module.exports=Lab;
