'use strict';
(function(){
 const grid=document.getElementById('work-items'),pager=document.getElementById('work-pages'),groups=document.getElementById('work-group-controls');
 if(!grid||!pager||!groups)return;
 const [prev,next]=pager.querySelectorAll('button'),buttons=[...groups.querySelectorAll('button')];
 const caption=document.getElementById('work-group-caption'),pageSize=6;
 const labels={professional:'Professional and earlier work, with confidential client details omitted.',personal:'Personal engineering projects. Product names and selected technical details are shared; repositories and private data remain private.'};
 const params=new URLSearchParams(location.search);
 let group=params.get('workGroup')==='personal'?'personal':'professional',page=Number(params.get('workPage'))||1;
 function render(requested=page){
  const cards=[...grid.querySelectorAll('.project-card')],matches=cards.filter(c=>c.dataset.workGroup===group),pages=Math.max(1,Math.ceil(matches.length/pageSize));
  page=Math.max(1,Math.min(pages,Number.isInteger(requested)?requested:1));
  const visible=new Set(matches.slice((page-1)*pageSize,page*pageSize));cards.forEach(c=>{c.hidden=!visible.has(c);});
  for(const b of buttons){const type=b.dataset.workFilter;b.setAttribute('aria-pressed',String(type===group));b.querySelector('span').textContent=cards.filter(c=>c.dataset.workGroup===type).length;}
  caption.textContent=labels[group];pager.hidden=pages<=1;prev.disabled=page===1;next.disabled=page>=pages;pager.querySelector('[role="status"]').textContent='Page '+page+' of '+pages;
 }
 function go(n){render(n);const heading=document.getElementById('work-title');heading.focus({preventScroll:true});heading.scrollIntoView({block:'start',behavior:'instant'});}
 for(const b of buttons)b.addEventListener('click',()=>{group=b.dataset.workFilter;render(1);});
 prev.addEventListener('click',()=>go(page-1));next.addEventListener('click',()=>go(page+1));groups.hidden=false;render();
})();
