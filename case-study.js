'use strict';
const theme=document.getElementById('theme');
const getTheme=()=>{try{return localStorage.getItem('theme')==='dark'?'dark':'light'}catch{return 'light'}};
function setTheme(value){document.documentElement.dataset.theme=value;theme.setAttribute('aria-pressed',String(value==='dark'));try{localStorage.setItem('theme',value)}catch{}}
setTheme(getTheme());theme.hidden=false;theme.addEventListener('click',()=>setTheme(getTheme()==='dark'?'light':'dark'));
const byId=id=>document.getElementById(id);
const ns='http://www.w3.org/2000/svg';
function svgEl(type,attrs={},value){const e=document.createElementNS(ns,type);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(value!==undefined)e.textContent=value;return e;}
function lines(text,max){const out=[];let line='';for(const word of text.split(' ')){if(line&&(line+' '+word).length>max){out.push(line);line=word;}else line=line?line+' '+word:word;}if(line)out.push(line);return out;}
const genericPaths={
 person:'<circle cx="12" cy="7" r="3"/><path d="M5 21v-3a7 7 0 0 1 14 0v3"/>',
 data:'<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>',
 file:'<path d="M6 3h8l4 4v14H6zM14 3v5h5M9 12h6M9 16h6"/>',
 calendar:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4M17 3v4M3 10h18M8 14h2M14 14h2M8 18h2"/>',
 screen:'<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M8 22h8M12 18v4M6 9h5M6 13h9"/>',
 api:'<path d="M8 7 3 12l5 5M16 7l5 5-5 5M14 4l-4 16"/>',
 check:'<circle cx="12" cy="12" r="9"/><path d="m7 12 3 3 7-7"/>',
 decision:'<path d="m12 2 10 10-10 10L2 12zM9 10a3 3 0 0 1 6 0c0 2-3 2-3 4M12 17h.01"/>',
 shield:'<path d="M12 2 3 6v6c0 5 9 10 9 10s9-5 9-10V6zM8 12l3 3 5-6"/>',
 chip:'<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4M10 10h4v4h-4z"/>',
 chart:'<path d="M3 3v18h18M7 16l4-5 3 3 5-7"/>',
 mobile:'<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M10 18h4M10 5h4"/>',
 flow:'<rect x="3" y="3" width="6" height="6" rx="1"/><rect x="15" y="15" width="6" height="6" rx="1"/><path d="M9 6h6a3 3 0 0 1 3 3v6M6 9v6a3 3 0 0 0 3 3h6"/>'
};
function genericIcon(label){
 const l=label.toLowerCase();let k='flow';
 if(/owner|reviewer|player input/.test(l))k='person';
 else if(/privacy|redact|access/.test(l))k='shield';
 else if(/valid|decision|quality result|pass:|fail:|checks|validation/.test(l))k='check';
 else if(/\bdate\b|calendar|schedul|trigger|time/.test(l))k='calendar';
 else if(/record|dataset|lakehouse|data|storage|save|history|log/.test(l))k='data';
 else if(/file|gpx|upload|export|text|enquir/.test(l))k='file';
 else if(/api|rest|extract|connector/.test(l))k='api';
 else if(/android|mobile/.test(l))k='mobile';
 else if(/device|equipment|sensor|chip/.test(l))k='chip';
 else if(/analytics|reporting|analysis/.test(l))k='chart';
 else if(/dashboard|overview|presentation|interface/.test(l))k='screen';
 return 'data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#53647c" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'+genericPaths[k]+'</svg>');
}
function iconUris(item,id,label,assets){const keys=(item.icons||{})[id]||[];const uris=keys.map(k=>assets[k]?.data).filter(uri=>typeof uri==='string'&&uri.startsWith('data:image/svg+xml;base64,'));return uris.length?uris:[genericIcon(label)];}
function renderGraph(item,assets){
 const svg=byId('diagram'),W=720,H=100,step=145,top=22,boxW=286,all=[];
 svg.setAttribute('viewBox',`0 0 ${W} ${top+step*(item.stages.length-1)+H+20}`);
 svg.append(svgEl('title',{id:'diagram-title'},item.title+' architecture'),svgEl('desc',{id:'diagram-desc'},item.flow));
 const defs=svgEl('defs');const marker=svgEl('marker',{id:'arrowhead',viewBox:'0 0 10 10',refX:'8',refY:'5',markerWidth:'5',markerHeight:'5',orient:'auto-start-reverse'});marker.append(svgEl('path',{d:'M 0 0 L 10 5 L 0 10 z',class:'arrow'}));defs.append(marker);svg.append(defs);
 item.stages.forEach((stage,i)=>all.push(stage.map((n,j)=>({x:stage.length===1?(W-boxW)/2:(j===0?40:W-40-boxW),y:top+i*step,n,id:`${i}:${j}` }))));
 const byNode=new Map(all.flat().map(x=>[x.id,x]));
 const edges=item.edges||all.slice(0,-1).flatMap((stage,i)=>stage.flatMap(a=>all[i+1].map(b=>[a.id,b.id])));
 for(const [from,to] of edges){const a=byNode.get(from),b=byNode.get(to);if(!a||!b)continue;const x1=a.x+boxW/2,y1=a.y+H,x2=b.x+boxW/2,y2=b.y,mid=(y1+y2)/2;let path,klass='link';if(b.y<a.y){const side=W-12;path=`M ${a.x+boxW} ${a.y+H/2} H ${side} V ${b.y+H/2} H ${b.x+boxW+4}`;klass+=' feedback';}else if(b.y-a.y>step){const side=a.x<=W/2?12:W-12;const ax=side===12?a.x:a.x+boxW,bx=side===12?b.x-4:b.x+boxW+4;path=`M ${ax} ${a.y+H/2} H ${side} V ${b.y+H/2} H ${bx}`;}else{path=`M ${x1} ${y1} V ${mid} H ${x2} V ${y2-4}`;}svg.append(svgEl('path',{d:path,class:klass,'marker-end':'url(#arrowhead)'}));}
 for(const [i,stage] of all.entries())for(const a of stage){const g=svgEl('g');g.append(svgEl('rect',{class:'node'+(i===0||i===all.length-1?' terminal':''),x:a.x,y:a.y,width:boxW,height:H,rx:12}));const uris=iconUris(item,a.id,a.n[0],assets),bx=a.x+11,by=a.y+(H-46)/2;g.append(svgEl('rect',{x:bx,y:by,width:46,height:46,rx:8,class:'icon-badge'}));
 uris.forEach((uri,k)=>{const size=uris.length===1?30:19;const x=uris.length===1?bx+8:bx+3+k*21;g.append(svgEl('image',{href:uri,x,y:by+(46-size)/2,width:size,height:size,preserveAspectRatio:'xMidYMid meet','aria-hidden':'true'}));});
 const tx=a.x+68,ls=lines(a.n[0],26),ds=lines(a.n[1],30),y=a.y+(H-(ls.length*18+ds.length*15+5))/2+13;ls.forEach((s,k)=>g.append(svgEl('text',{x:tx,y:y+k*18,'text-anchor':'start',class:'node-title'},s)));ds.forEach((s,k)=>g.append(svgEl('text',{x:tx,y:y+ls.length*18+5+k*15,'text-anchor':'start',class:'node-detail'},s)));svg.append(g);}
 const mobile=byId('mobile-flow');mobile.replaceChildren();item.stages.forEach((stage,i)=>{if(i){const arr=document.createElement('div');arr.className='down';arr.setAttribute('aria-hidden','true');arr.textContent='↓';mobile.append(arr);}const group=document.createElement('div');group.className='mobile-stage';for(const [j,[title,detail]] of stage.entries()){const node=document.createElement('div');node.className='mobile-node';const uris=iconUris(item,i+':'+j,title,assets);const badge=document.createElement('span');badge.className='mobile-icon-badge'+(uris.length>1?' multi':'');for(const uri of uris){const img=document.createElement('img');img.src=uri;img.alt='';badge.append(img);}const copy=document.createElement('div');copy.className='mobile-copy';const strong=document.createElement('strong');strong.textContent=title;const span=document.createElement('span');span.textContent=detail;copy.append(strong,span);node.append(badge,copy);group.append(node);}mobile.append(group);});
}

async function init(){
 const data=JSON.parse(byId('case-model').textContent);
 const iconSource=await fetch('../../case-icons.json',{cache:'no-cache'}).catch(()=>null);
 const assets=iconSource?.ok?await iconSource.json().catch(()=>({})):{};
 renderGraph(data,assets);
 document.documentElement.dataset.diagramReady='true';
}
if(typeof document!=='undefined')init().catch(()=>{/* The static architecture text remains available. */});
