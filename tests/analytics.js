const fs=require('fs'),vm=require('vm'),assert=require('assert');
const source=fs.readFileSync('analytics.js','utf8');
function scenario(saved,gpc=false,host='jmfonacier.dev'){
 const all=[];let value=saved,reloads=0;
 class Node{constructor(tag){this.tagName=tag;this.children=[];this.hidden=false;this.handlers={};all.push(this)}
  setAttribute(){} append(...n){this.children.push(...n)} replaceChildren(...n){this.children=n} addEventListener(k,f){this.handlers[k]=f} querySelector(tag){return this.children.find(c=>c.tagName===tag)} focus(){} }
 const head=new Node('head'),body=new Node('body'),settings=new Node('div');
 let cookie='_ga=ga; _ga_0JNYW7Y2JX=ga; unrelated=keep';let expired=[];
 const document={head,body,createElement:t=>new Node(t),getElementById:()=>settings,querySelector:()=>({href:'https://jmfonacier.dev/work/game-prototyping/'}),referrer:'https://source.example/secret?email=private',title:'Case study',get cookie(){return cookie},set cookie(v){expired.push(v)}};
 const window={},store={getItem:()=>value,setItem:(_,v)=>{value=v}};
 vm.runInNewContext(source,{window,document,localStorage:store,navigator:{globalPrivacyControl:gpc},location:{hostname:host,origin:'https://'+host,pathname:'/work/game-prototyping/',reload(){reloads++}},URL,Date});
 return {get value(){return value},get reloads(){return reloads},window,expired,script:()=>head.children.filter(x=>x.tagName==='script'),button:t=>all.find(x=>x.tagName==='button'&&x.textContent===t),panel:()=>all.find(x=>x.tagName==='aside')};
}
const fresh=scenario(null);assert(fresh.button('Privacy & analytics'));
assert.equal(fresh.script().length,0);assert(fresh.window['ga-disable-G-0JNYW7Y2JX']);assert.equal(fresh.panel().hidden,false);
fresh.button('No thanks').handlers.click();assert.equal(fresh.value,'deny');assert.equal(fresh.script().length,0);assert(fresh.expired.every(x=>!x.startsWith('unrelated')));
const allow=scenario(null);allow.button('Allow analytics').handlers.click();assert.equal(allow.script().length,1);assert.equal(allow.value,'allow');
const events=Array.from(allow.window.dataLayer,x=>Array.from(x));assert.equal(events.filter(x=>x[0]==='event'&&x[1]==='page_view').length,0);const configs=events.filter(x=>x[0]==='config');assert.equal(configs.length,1);assert.equal(configs[0][2].send_page_view,true);assert.equal(events[0][2].ad_storage,'denied');assert.equal(configs[0][2].allow_google_signals,false);assert.equal(configs[0][2].page_referrer,'https://source.example/');assert.equal(configs[0][2].page_location,'https://jmfonacier.dev/work/game-prototyping/');assert.equal(configs[0][2].page_title,'Case study');assert(!JSON.stringify(events).includes('private'));allow.button('Allow analytics').handlers.click();assert.equal(allow.script().length,1);assert.equal(allow.window.dataLayer.length,events.length);
allow.button('No thanks').handlers.click();assert.equal(allow.reloads,1);assert(allow.window['ga-disable-G-0JNYW7Y2JX']);
assert.equal(scenario('deny').script().length,0);assert.equal(scenario('allow').script().length,1);assert.equal(scenario('allow',true).script().length,0);assert.equal(scenario('allow',false,'localhost').script().length,0);
console.log('Analytics consent, denial, revocation, GPC, canonical location and sanitized referral passed.');
