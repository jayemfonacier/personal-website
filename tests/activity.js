const assert=require('assert'),fs=require('fs'),vm=require('vm');
const data=JSON.parse(fs.readFileSync('activity.json','utf8'));
const source=fs.readFileSync('activity.js','utf8');
async function run(input){
 const elements=new Map();
 class E{constructor(){this.children=[];this.hidden=true;this.textContent='';this.style={setProperty:(k,v)=>{this[k]=v}}} append(n){this.children.push(n)}setAttribute(k,v){this[k]=v}}
 const document={getElementById(id){if(!elements.has(id))elements.set(id,new E());return elements.get(id)},createElement(){return new E()}};
 vm.runInNewContext(source,{document,fetch:async()=>({ok:true,json:async()=>input}),Intl,Date,Map,Number,Math,Error});
 await new Promise(resolve=>setImmediate(resolve));
 return elements;
}
(async()=>{
 const valid=await run(data);assert.equal(valid.get('activity-total').textContent,data.days.reduce((s,d)=>s+d.count,0).toLocaleString('en-US'));assert.equal(valid.get('activity-days').textContent,data.days.filter(d=>d.count).length+' / 90');assert.equal(valid.get('activity-grid').children.filter(x=>x.title).length,90);assert.equal(valid.get('activity-loaded').hidden,false);
 assert.equal(valid.get('activity-weeks').children.length,Math.ceil((new Date(data.start+'T00:00:00Z').getUTCDay()+90)/7));
 const invalid=await run({...data,days:data.days.slice(1)});assert.equal(invalid.get('activity-status').textContent,'Activity data is temporarily unavailable.');
 console.log('Live-data renderer: all 90 days, totals, weekly rows and fail-closed invalid data passed.');
})().catch(e=>{console.error(e);process.exit(1)});
