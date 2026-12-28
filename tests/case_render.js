/* Test the case-study renderer without a browser binary. Geometry still needs Playwright. */
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.resolve(__dirname,'..'),data=JSON.parse(fs.readFileSync(path.join(root,'case-data.json')));
const assets=JSON.parse(fs.readFileSync(path.join(root,'case-icons.json')));
const html=fs.readFileSync(path.join(root,'case-study.html'),'utf8');
const code=html.match(/<script>([\s\S]*?)<\/script>/)[1].replace(/\ninit\(\)\.catch\([\s\S]*$/, '');
class Element {
  constructor(tag){this.tag=tag;this.children=[];this.attrs={};this.hidden=true;this.textContent='';this.dataset={};}
  setAttribute(k,v){this.attrs[k]=v;} append(...children){this.children.push(...children);} addEventListener(){}
}
(async()=>{
 for(const item of [...data,{slug:'missing'}]){
   const elements=new Map();
   const document={getElementById(id){if(!elements.has(id))elements.set(id,new Element(id));return elements.get(id)},createElement:t=>new Element(t),createElementNS:(_,t)=>new Element(t),documentElement:new Element('html')};
   const context={document,URLSearchParams,location:{search:'?work='+item.slug},localStorage:{getItem:()=>null,setItem:()=>{}},fetch:async(url)=>({ok:true,json:async()=>url==='case-icons.json'?assets:data}),console};
   vm.createContext(context);vm.runInContext(code+';globalThis.completion=init()',context);await context.completion;
   if(item.slug==='missing'){assert.equal(elements.get('title').textContent,'Case study not found');continue;}
   assert.equal(elements.get('title').textContent,item.title);assert.equal(elements.get('content').hidden,false);
   assert(elements.get('diagram').children.length>=6);
   const walk=e=>[e,...e.children.flatMap(walk)];
   const svgs=walk(elements.get('diagram')).filter(e=>e.tag==='image');
   assert(svgs.length>=item.stages.flat().length);
   for(const key of Object.values(item.icons||{}).flat()) assert(svgs.some(e=>e.attrs.href===assets[key].data));
   assert.equal(elements.get('mobile-flow').children.length,item.stages.length*2-1);
   assert.equal(elements.get('problem').textContent,item.problem);
   assert.equal(elements.get('solution').textContent,item.solution);
 }
 console.log('All 19 rendering paths + invalid slug passed simulated DOM test');
})().catch(error=>{console.error(error);process.exitCode=1});
