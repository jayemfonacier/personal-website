'use strict';
const assert=require('node:assert/strict'),lab=require('../lab.js'),data=require('../lab-data.json'),fs=require('node:fs'),vm=require('node:vm');
const w={filesPerRun:10,fileSizeMB:1024,runsPerDay:2,daysPerMonth:30,retentionDays:14,targetMinutes:45};
assert.deepEqual(lab.volume(w),{perRun:10,day:20,runs:60,files:600,monthly:600});
const expected={'run-hour':90,'fixed-hour':120,'per-run':60,'input-gb':600,'storage-gb-month':560,'file-1000':.6};
for(const [type,v] of Object.entries(expected)){const c={type,units:2,resourceFactor:3,resourceUnit:'test',minMinutes:30,startupMinutes:30,throughputGBh:10,hoursPerDay:4,multiplier:2};assert.equal(lab.quantity(c,w),v);assert(Math.abs(lab.breakdown({components:[c]},w)[0].usage-v*6)<1e-9);}
assert.deepEqual(lab.compare(100,75),{difference:25,pct:25});assert.deepEqual(lab.compare(100,125),{difference:-25,pct:-25});assert.deepEqual(lab.compare(0,20),{difference:-20,pct:null});
const sizingCase=data.find(x=>x.slug==='fabric-retail-foot-traffic-lakehouse-warehouse');
assert.equal(lab.totals(lab.breakdown(sizingCase.baseline,sizingCase.inputs))['Provisioned CU-hours'],5760);
assert.equal(lab.totals(lab.breakdown(sizingCase.proposed,sizingCase.inputs))['Provisioned CU-hours'],5760);
assert.deepEqual(lab.totals([{usage:10,meter:'DBU'},{usage:3,meter:'VM hours'},{usage:5,meter:'DBU'},{usage:null,meter:'Not estimated'}]),{'DBU':15,'VM hours':3});
const js=fs.readFileSync(require.resolve('../lab.js'),'utf8');const keyOf=k=>k.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const fmt=n=>n.toLocaleString('en-US',{maximumFractionDigits:3});
for(const a of data){
 const html=fs.readFileSync(require('node:path').join(__dirname,'../architecture-lab',a.slug,'index.html'),'utf8');
 assert(!/\$[0-9]|\bUSD\b|data-field="rate"/i.test(html),a.slug);
 for(const side of ['baseline','proposed']){assert(!a[side].components.some(c=>'rate' in c));const rows=lab.breakdown(a[side],{...a.inputs,targetMinutes:60});assert(rows.every(r=>r.usage===null||Number.isFinite(r.usage)&&r.usage>=0));}
 const formText=html.split('id="compute-calculator"')[1].split('</form>')[0];
 const allInputs=[...formText.matchAll(/<input type="number" ([^>]+)>/g)].map(([_,attrs])=>{
  const fields=Object.fromEntries([...attrs.matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>[m[1],m[2]]));const dataset={};
  for(const [k,v] of Object.entries(fields))if(k.startsWith('data-'))dataset[k.slice(5)]=v;
  const el={value:fields.value,initial:fields.value,dataset,min:Number(fields.min),max:Number(fields.max),step:fields.step,checkValidity(){return this.value!==''&&Number(this.value)>=this.min&&Number(this.value)<=this.max&&(this.step==='any'||Math.abs((Number(this.value)-this.min)/Number(this.step)-Math.round((Number(this.value)-this.min)/Number(this.step)))<1e-6)}};
  assert(el.checkValidity(),[a.slug,fields]);return el;
 });
 const ids=new Map([...html.matchAll(/id="([^"]+)"/g)].map(m=>[m[1],{textContent:''}]));
 ids.get('lab-model').textContent=JSON.stringify(JSON.parse(html.match(/id="lab-model">([^<]+)<\/script>/)[1]));
 const events={},handler={};const helper={dataset:{platform:a.platform}};
 const helperInputs={'capacity-size':{value:'8',checkValidity(){return Number(this.value)>=0;}},'capacity-count':{value:'2',checkValidity(){return Number(this.value)>=0;}},'capacity-result':{textContent:''},'capacity-status':{textContent:''}};
 const optionMatch=html.match(/id="capacity-target">([\s\S]*?)<\/select>/);
 const options=optionMatch?[...optionMatch[1].matchAll(/<option value="([^"]+)">([^<]+)<\/option>/g)].map(m=>({value:m[1],text:m[2]})):[];
 if(options.length){helperInputs['capacity-target']={options,value:options[0].value,selectedIndex:0};helperInputs['capacity-apply']={};}
 for(const e of Object.values(helperInputs))e.addEventListener=function(n,cb){this[n]=cb;};
 const form={querySelectorAll:s=>s==='input[type=number]'?allInputs:[...ids.values()],addEventListener:(n,cb)=>events[n]=cb,querySelector:s=>{
   const keys=Object.fromEntries([...s.matchAll(/\[data-([^=]+)="([^"]+)"\]/g)].map(m=>[m[1],m[2]]));const e=allInputs.find(e=>Object.entries(keys).every(([k,v])=>e.dataset[k]===v));if(e){e.closest=()=>({});e.dispatchEvent=()=>events.input();}return e;
 }};
 const doc={querySelector:s=>s==='#compute-calculator'?form:s==='.capacity-helper'?helper:null,getElementById:n=>n==='theme'?null:n.startsWith('capacity-')?(helperInputs[n]||null):ids.get(n),addEventListener:(n,cb)=>handler[n]=cb};
 vm.runInNewContext(js,{document:doc,Intl,Event:class{},setTimeout:cb=>cb()});handler.DOMContentLoaded();const view=n=>ids.get(n).textContent;
 for(const side of ['baseline','proposed'])for(const [unit,value] of Object.entries(lab.totals(lab.breakdown(a[side],{...a.inputs,targetMinutes:60}))))assert.equal(view(side+'-'+keyOf(unit)),fmt(value));
 const count=allInputs.find(e=>e.dataset.workload==='filesPerRun');count.value='0';events.input();assert.equal(view('volume-day'),'0 GB/day');count.value='-1';events.input();assert.equal(view('volume-day'),'—');count.value=String(count.max+1);events.input();assert.equal(view('volume-day'),'—');count.value=count.initial;events.input();
 const size=allInputs.find(e=>e.dataset.workload==='fileSizeMB'),freq=allInputs.find(e=>e.dataset.workload==='runsPerDay');
 const beforeDay=view('volume-day'),beforeTarget=view('target-throughput');size.value=String(Number(size.initial)*2);events.input();assert.notEqual(view('volume-day'),beforeDay);assert.notEqual(view('target-throughput'),beforeTarget);size.value=size.initial;freq.value=String(Math.max(48,Number(freq.initial)*2));events.input();assert.notEqual(view('volume-day'),beforeDay);assert.notEqual(view('target-throughput'),beforeTarget);freq.value=freq.initial;events.input();
 const target=allInputs.find(e=>e.dataset.workload==='targetMinutes');target.value='1';events.input();assert(view('target-throughput').includes('GB/hour'));target.value=target.initial;
 for(const opt of options){const [side,i]=opt.value.split('-'),comp=a[side].components[Number(i)];
  if(a.platform==='Databricks')assert(comp.resourceUnit==='Estimated DBUs'&&!/serverless/i.test(comp.name));
  else if(a.platform==='Fabric')assert(['Allocated CU-hours','Provisioned CU-hours'].includes(comp.resourceUnit));
  else assert(comp.resourceUnit==='Estimated Snowflake credits'&&['run-hour','fixed-hour'].includes(comp.type));
 }
 assert(helperInputs['capacity-result'].textContent.startsWith('16'));
 if(options.length){const before=allInputs.map(x=>x.value),[side,i]=options[0].value.split('-'),factor=allInputs.find(e=>e.dataset.side===side&&e.dataset.index===i&&e.dataset.field==='resourceFactor'),units=allInputs.find(e=>e.dataset.side===side&&e.dataset.index===i&&e.dataset.field==='units');helperInputs['capacity-apply'].click();assert.equal(factor.value,'8');assert.equal(units.value,'2');allInputs.forEach((el,i)=>{if(el!==factor&&el!==units)assert.equal(el.value,before[i]);});helperInputs['capacity-count'].value='-1';helperInputs['capacity-count'].input();assert.equal(helperInputs['capacity-apply'].disabled,true);}
 for(const el of allInputs)el.value=el.initial;events.reset();
 for(const side of ['baseline','proposed'])for(const [unit,value] of Object.entries(lab.totals(lab.breakdown(a[side],{...a.inputs,targetMinutes:60}))))assert.equal(view(side+'-'+keyOf(unit)),fmt(value));
}
console.log(data.length+' resource models, unit-separated estimates, defaults, zero, bounds, target and helper event isolation passed');
{
 const options={platform:{value:'all'},level:{value:'all'},hidden:true,addEventListener(n,cb){this.cb=cb;}};
 const hub=fs.readFileSync(require('node:path').join(__dirname,'../architecture-lab/index.html'),'utf8');
 const shuffled=[...hub.matchAll(/<article class="lab-card" data-platform="([^"]+)" data-level="([^"]+)">/g)].map(m=>({platform:m[1],level:m[2]}));assert.equal(shuffled.length,data.length);
 const cards=shuffled.map(a=>({dataset:{platform:a.platform,level:a.level},hidden:false}));
 const button=()=>({disabled:false,addEventListener(n,cb){this.cb=cb;}});
 const controls={'lab-count':{textContent:''},'lab-pagination':{hidden:true},'lab-page':{textContent:''},'lab-prev':button(),'lab-next':button()};let ready;
 const doc={querySelector:s=>s==='#lab-filters'?options:null,querySelectorAll:s=>cards,getElementById:s=>controls[s]||null,addEventListener:(n,cb)=>ready=cb};
 vm.runInNewContext(js,{document:doc,Intl});ready();
 const visible=()=>cards.map((c,i)=>c.hidden?null:i).filter(i=>i!==null);
 for(const platform of ['all','Databricks','Fabric','Snowflake'])for(const level of ['all','Foundation','Intermediate','Advanced']){
  options.platform.value=platform;options.level.value=level;options.cb();
  const expected=shuffled.map((a,i)=>(platform==='all'||a.platform===platform)&&(level==='all'||a.level===level)?i:null).filter(i=>i!==null);
  const pages=Math.max(1,Math.ceil(expected.length/6));
  assert.equal(controls['lab-prev'].disabled,true);assert.equal(controls['lab-pagination'].hidden,pages===1);
  let observed=[];
  for(let i=0;i<pages;i++){assert.deepEqual(visible(),expected.slice(i*6,(i+1)*6));observed.push(...visible());assert.equal(controls['lab-page'].textContent,'Page '+(i+1)+' of '+pages);assert.equal(controls['lab-next'].disabled,i===pages-1);if(i<pages-1)controls['lab-next'].cb();}
  assert.deepEqual(observed,expected);
  if(pages>1){controls['lab-prev'].cb();assert.deepEqual(visible(),expected.slice((pages-2)*6,(pages-1)*6));}
  options.cb();assert.deepEqual(visible(),expected.slice(0,6));assert(controls['lab-prev'].disabled);
 }
 console.log('All 16 platform × level combinations, six-per-page limits, Prev/Next, boundaries, and filter reset passed');
}
