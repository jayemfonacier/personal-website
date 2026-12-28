/* Test the shared case-study enhancement without requiring a browser binary. */
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.resolve(__dirname,'..'),data=JSON.parse(fs.readFileSync(path.join(root,'case-data.json')));
const assets=JSON.parse(fs.readFileSync(path.join(root,'case-icons.json')));
const code=fs.readFileSync(path.join(root,'case-study.js'),'utf8').replace(/\nif\(typeof document[\s\S]*$/, '');
class Element {
  constructor(tag){this.tag=tag;this.children=[];this.attrs={};this.hidden=true;this.textContent='';this.dataset={};}
  setAttribute(k,v){this.attrs[k]=v;} append(...children){this.children.push(...children);} replaceChildren(...children){this.children=children;} addEventListener(){}
}
(async()=>{
 for(const item of data){
   const elements=new Map();
   const document={getElementById(id){if(!elements.has(id))elements.set(id,new Element(id));return elements.get(id)},createElement:t=>new Element(t),createElementNS:(_,t)=>new Element(t),documentElement:new Element('html')};
   const graph=JSON.parse(fs.readFileSync(path.join(root,'work',item.slug,'index.html'),'utf8').match(/<script type="application\/json" id="case-model">([\s\S]*?)<\/script>/)[1]);
   document.getElementById('case-model').textContent=JSON.stringify(graph);
   const context={document,localStorage:{getItem:()=>null,setItem:()=>{}},fetch:async(url)=>({ok:true,json:async()=>assets}),console};
   vm.createContext(context);vm.runInContext(code+';globalThis.completion=init()',context);await context.completion;
   assert.equal(document.documentElement.dataset.diagramReady,'true');
   assert(elements.get('diagram').children.length>=6);
   const walk=e=>[e,...e.children.flatMap(walk)];
   const svgs=walk(elements.get('diagram')).filter(e=>e.tag==='image');
   assert(svgs.length>=item.stages.flat().length);
   for(const key of Object.values(item.icons||{}).flat()) assert(svgs.some(e=>e.attrs.href===assets[key].data));
   assert.equal(elements.get('mobile-flow').children.length,item.stages.length*2-1);
 }
 console.log('All '+data.length+' shared diagram-rendering paths passed simulated DOM test');
})().catch(error=>{console.error(error);process.exitCode=1});
