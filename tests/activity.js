const assert=require('assert'),fs=require('fs'),vm=require('vm');
const data=JSON.parse(fs.readFileSync('activity.json','utf8'));
const source=fs.readFileSync('activity.js','utf8');
const invalid={...data,days:data.days.slice(1)};
async function run(sequence,{cache=null,storageBlocked=false}={}){
 const elements=new Map(),calls=[];let saved=cache;
 class E{constructor(){this.children=[];this.hidden=true;this._text='';this.style={setProperty:(k,v)=>{this[k]=v}}}
 set textContent(v){this._text=v;this.children=[]}get textContent(){return this._text}
 append(n){this.children.push(n)}replaceChildren(){this.children=[]}setAttribute(k,v){this[k]=v}
 addEventListener(event,handler){this[event]=handler}}
 const document={getElementById(id){if(!elements.has(id))elements.set(id,new E());return elements.get(id)},createElement(){return new E()}};
 const localStorage={getItem(){if(storageBlocked)throw Error('Blocked');return saved},setItem(k,v){if(storageBlocked)throw Error('Blocked');assert.equal(k,'portfolio-activity-snapshot-v1');saved=v}};
 const fetch=async(url,opts)=>{calls.push({url,cache:opts.cache});const cur=sequence.shift();if(cur instanceof Error)throw cur;return{ok:cur!==null,json:async()=>cur}};
 vm.runInNewContext(source,{document,localStorage,fetch,Intl,Date,Map,Number,Math,Error,JSON,AbortController,setTimeout,clearTimeout});
 await new Promise(resolve=>setImmediate(resolve));
 return {el:elements,calls,get saved(){return saved}};
}
const check=(r,expected=data)=>{const e=r.el,days=expected.days.slice(-30);assert.equal(e.get('activity-total').textContent,days.reduce((s,d)=>s+d.count,0).toLocaleString('en-US'));assert.equal(e.get('activity-days').textContent,days.filter(d=>d.count).length+' / 30');const cells=e.get('activity-grid').children.filter(x=>x.title);assert.equal(cells.length,30);assert(cells[0].title.startsWith(days[0].date));assert(cells[29].title.startsWith(days[29].date));assert.equal(cells[0].textContent,String(Number(days[0].date.slice(-2))));assert.equal(e.get('activity-loaded').hidden,false);assert.equal(e.get('activity-status').hidden,true);assert(!e.has('activity-weeks')&&!e.has('activity-refresh'))};
(async()=>{
 const valid=await run([data]);check(valid);
 const modeled={...data,days:data.days.map((d,i)=>({...d,count:i===89?1517:0})),effort:{model:'first-parent-v1',small:27,medium:60,large:56,very_large:13,excluded:113}};const estimate=await run([modeled]);check(estimate,modeled);assert.equal(estimate.el.get('activity-effort').textContent,'≈2,000 h');assert.equal(estimate.el.get('activity-effort-range').textContent,'Likely: 1,850 h · Scenario range: 920–3,690 h');assert.equal(estimate.el.get('activity-effort-tile').hidden,false);
 // Whole hours below ten; nearest ten at/above ten; keep zero legitimate.
 for(const [small,headline,range] of [
  [0,'≈0 h','Likely: 0 h · Scenario range: 0–0 h'],
  [1,'≈2 h','Likely: 2 h · Scenario range: 1–4 h'],
  [4,'≈9 h','Likely: 8 h · Scenario range: 4–20 h'],
  [5,'≈10 h','Likely: 10 h · Scenario range: 5–20 h'],
  [7,'≈20 h','Likely: 10 h · Scenario range: 7–30 h']
 ]) {
  const fixture={...modeled,effort:{model:'first-parent-v1',small,medium:0,large:0,very_large:0,excluded:0}};
  const result=await run([fixture]);check(result,fixture);
  assert.equal(result.el.get('activity-effort').textContent,headline);
  assert.equal(result.el.get('activity-effort-range').textContent,range);
  assert.equal(result.el.get('activity-effort-tile').hidden,false);
 }
 const absent={...data};delete absent.effort;assert.equal((await run([absent])).el.get('activity-effort-tile').hidden,true);
 const invalidEffort={...modeled,effort:{...modeled.effort,small:-1}};const invalidResult=await run([invalidEffort]);check(invalidResult,modeled);assert.equal(invalidResult.el.get('activity-effort-tile').hidden,true);
 const excessive={...modeled,effort:{...modeled.effort,small:999999}};assert.equal((await run([excessive])).el.get('activity-effort-tile').hidden,true);
 assert.deepEqual(JSON.parse(valid.saved),data);assert.equal(valid.calls.length,1);
 const older={...data,days:data.days.map((d,i)=>i<60?{...d,count:999}:d)};check(await run([older]),older);
 const retry=await run([null,data]);check(retry);assert.equal(retry.calls.length,2);assert(retry.calls[1].url.startsWith('/activity.json?retry='));assert.equal(retry.calls[1].cache,'no-store');
 const bad=await run([invalid,invalid],{cache:JSON.stringify(data)});check(bad);assert.equal(bad.el.get('activity-stale').hidden,false);assert(!bad.el.has('activity-range'));
 const offline=await run([new Error('offline'),null,data]);assert(offline.el.get('activity-status').textContent.startsWith('Activity data is temporarily unavailable.'));assert.equal(offline.el.get('activity-status').children[0].textContent,'Try again');await offline.el.get('activity-status').children[0].click();check(offline);assert.equal(offline.calls.length,3);
 const corrupt=await run([invalid,invalid],{cache:JSON.stringify(invalid)});assert(corrupt.el.get('activity-status').textContent.startsWith('Activity data is temporarily unavailable.'));
 const blocked=await run([data],{storageBlocked:true});check(blocked);
 const stale=await run([{...data,as_of:'2026-12-27T12:00:00Z'},data]);check(stale);assert.equal(stale.calls.length,2);
 console.log('PASS: normal snapshot, cache recovery, retry, manual retry, corrupt cache, unavailable storage, and timestamp validation; rolling 30 cells and totals, excluding older activity.');
})().catch(e=>{console.error(e);process.exit(1)});
