/* Portfolio analytics: opt-in only, standard GA4, never an ad tag. */
(() => {
  'use strict';
  const ID = 'G-0JNYW7Y2JX';
  const KEY = 'portfolio.analytics-consent.v1';
  const DISABLE = 'ga-disable-' + ID;
  const read = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
  const write = value => { try { localStorage.setItem(KEY, value); } catch {} };
  let started = false;
  window[DISABLE] = true;
  function enable() {
    if (started || location.hostname !== 'jmfonacier.dev' || navigator.globalPrivacyControl === true) return;
    started = true;
    window[DISABLE] = false;
    window.dataLayer = window.dataLayer || [];
    function gtag(){ window.dataLayer.push(arguments); }
    gtag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    gtag('js', new Date());
    const page = document.querySelector('link[rel="canonical"]')?.href || location.origin + location.pathname;
    let referrer = '';
    try { const r = new URL(document.referrer); referrer = r.origin === location.origin ? r.origin + r.pathname : r.origin + '/'; } catch {}
    // A static multi-page site needs a single automatic config pageview.
    // Do not also emit a manual page_view; the controlled live test observed duplicates.
    gtag('config',ID,{allow_google_signals:false,allow_ad_personalization_signals:false,send_page_view:true,page_location:page,page_referrer:referrer,page_title:document.title});
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.append(script);
  }
  function expire() {
    window[DISABLE] = true;
    // Remove only GA cookies for this site; never other application cookies.
    for (const c of document.cookie.split(';')) {
      const name=c.trim().split('=')[0];
      if (!/^_ga(?:_[A-Z0-9]+)?$/.test(name)) continue;
      document.cookie=name+'=; Max-Age=0; Path=/; SameSite=Lax';
      document.cookie=name+'=; Max-Age=0; Path=/; Domain=jmfonacier.dev; SameSite=Lax';
    }
  }
  const initial=read();
  if(initial==='allow') enable();
  const css=document.createElement('link');css.rel='stylesheet';css.href='/analytics.css?v=20261228-2';document.head.append(css);
  const panel=document.createElement('aside');
  panel.className='analytics-choice';panel.id='analytics-panel';panel.setAttribute('aria-label','Privacy and analytics');panel.hidden=true;
  const message=document.createElement('p');
  message.textContent='Optional analytics helps me understand which work is useful, including page visits and engagement time. It is off unless you allow it.';
  const choices=document.createElement('div');choices.className='analytics-actions';
  const button=(text,action)=>{const b=document.createElement('button');b.type='button';b.textContent=text;b.addEventListener('click',action);return b;};
  function choose(value) {
    write(value);panel.hidden=true;settings.setAttribute('aria-expanded','false');
    if(value==='allow') enable();
    else { expire(); if(started) location.reload(); }
  }
  if(navigator.globalPrivacyControl!==true) choices.append(button('Allow analytics',()=>choose('allow')));
  choices.append(button('No thanks',()=>choose('deny')));
  const privacy=document.createElement('a');privacy.href='/privacy/';privacy.textContent='Privacy notice';choices.append(privacy);
  panel.append(message,choices);
  document.body.append(panel);
  const settings=button('Privacy & analytics',()=>{panel.hidden=!panel.hidden;settings.setAttribute('aria-expanded',String(!panel.hidden));if(!panel.hidden) choices.querySelector('button')?.focus();});
  settings.className='analytics-settings';settings.setAttribute('aria-controls','analytics-panel');
  const settingsHost=document.getElementById('analytics-settings');
  if(settingsHost)settingsHost.replaceChildren(settings);else document.body.append(settings);
  if(initial===null||!['allow','deny'].includes(initial)) panel.hidden=false;
  if(navigator.globalPrivacyControl===true) { expire(); panel.hidden=true; }
  settings.setAttribute('aria-expanded',String(!panel.hidden));
})();
