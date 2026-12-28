'use strict';
(function(){
 const nav=document.getElementById('portfolio-nav');if(!nav)return;
 const menu=document.getElementById('navLinks'),button=document.getElementById('mobileToggle');
 const links=[...nav.querySelectorAll('a[href^="#"]')].filter(a=>a.getAttribute('href')!=='#hero');
 const targets=[...new Set(links.map(a=>a.getAttribute('href').slice(1)))].map(id=>document.getElementById(id)).filter(Boolean);
 function closeMenu(focus=false){menu.classList.remove('open');button.setAttribute('aria-expanded','false');button.textContent='☰';if(focus)button.focus();}
 button.addEventListener('click',()=>{if(menu.classList.contains('open'))closeMenu();else{menu.classList.add('open');button.setAttribute('aria-expanded','true');button.textContent='✕';}});
 nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>closeMenu()));
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.classList.contains('open'))closeMenu(true);});
 const narrow=window.matchMedia('(max-width:1060px)');narrow.addEventListener('change',()=>closeMenu());
 let pending=false;
 function syncCurrent(){
  const threshold=nav.getBoundingClientRect().height+40;let active='';
  for(const section of targets){if(section.getBoundingClientRect().top<=threshold)active=section.id;}
  if(targets.length&&window.scrollY+window.innerHeight>=document.documentElement.scrollHeight-2)active=targets[targets.length-1].id;
  for(const link of links){if(link.getAttribute('href')==='#'+active)link.setAttribute('aria-current','location');else link.removeAttribute('aria-current');}
  pending=false;
 }
 function schedule(){if(!pending){pending=true;window.requestAnimationFrame(syncCurrent);}}
 window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',schedule);window.addEventListener('hashchange',schedule);window.addEventListener('load',schedule);syncCurrent();
})();
