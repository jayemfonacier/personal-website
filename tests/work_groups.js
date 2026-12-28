'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),data=require('../case-data.json');
const js=fs.readFileSync(require.resolve('../work-groups.js'),'utf8');
assert.equal(data.filter(x=>x.category==='professional').length,14);
assert.equal(data.filter(x=>x.category==='personal').length,6);
function load(search=''){
 const cards=data.map(a=>({dataset:{workGroup:a.category},hidden:false,slug:a.slug}));
 const mk=()=>({attrs:{},events:{},hidden:false,setAttribute(k,v){this.attrs[k]=v},addEventListener(k,cb){this.events[k]=cb}});
 const buttons=['professional','personal'].map(x=>({...mk(),dataset:{workFilter:x},span:{textContent:''},querySelector(){return this.span}}));
 const grid={querySelectorAll:()=>cards},prev=mk(),next=mk(),status={textContent:''},pager={querySelectorAll:()=>[prev,next],querySelector:()=>status,hidden:false};
 const groups={querySelectorAll:()=>buttons,hidden:true},caption={textContent:''},heading={focus(){this.focused=true},scrollIntoView(){}};
 const document={getElementById:k=>({'work-items':grid,'work-pages':pager,'work-group-controls':groups,'work-group-caption':caption,'work-title':heading}[k])};
 vm.runInNewContext(js,{document,location:{search},URLSearchParams});return {cards,buttons,prev,next,status,pager,caption,heading};
}
let x=load();
const visible=()=>x.cards.filter(c=>!c.hidden);
assert.equal(x.buttons[0].attrs['aria-pressed'],'true');
assert.equal(visible().length,6);assert(visible().every(c=>c.dataset.workGroup==='professional'));assert.equal(x.status.textContent,'Page 1 of 3');assert(x.prev.disabled);
x.next.events.click();assert.equal(x.status.textContent,'Page 2 of 3');assert(x.heading.focused);
x.next.events.click();assert.equal(visible().length,2);assert(x.next.disabled);assert.equal(x.status.textContent,'Page 3 of 3');
x.buttons[1].events.click();assert(visible().every(c=>c.dataset.workGroup==='personal'));assert.equal(visible().length,6);assert(x.pager.hidden);assert.equal(x.buttons[1].attrs['aria-pressed'],'true');
x.buttons[0].events.click();assert.equal(x.status.textContent,'Page 1 of 3');assert.equal(visible().length,6);
x=load('?workGroup=personal&workPage=99');assert.equal(x.buttons[1].attrs['aria-pressed'],'true');assert.equal(visible().length,6);
x=load('?workGroup=professional&workPage=3');assert.equal(visible().length,2);assert(x.next.disabled);
console.log('Professional default, personal switch, all page boundaries, group-aware deep links and counts passed');
