"""Test hero styling, credential counts and section-backdrop scope on local desktop/mobile."""
import json, os, re, sys
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'index.html').read_text()
hero=html.split('<section id="hero">',1)[1].split('</section>',1)[0]
cert=html.split('<section id="certifications"',1)[1].split('</section>',1)[0]
counts=[x.count('class="cert-item"') for x in cert.split('<div class="cert-group">')[1:]]
assert [int(n) for n in re.findall(r'<strong>(\d+)</strong>',hero)]==counts==[10,11,6]
logos=json.loads((ROOT/'cert-icons.json').read_text())
assert logos['azure']['data'] in hero and logos['databricks']['data'] in hero
assert hero.count('class="hero-cert-item" href="#certifications"')==3
assert hero.count('class="hero-cert-generic"')==1 and 'SAFe' not in hero
assert hero.count('class="hero-focus-row ')==3 and hero.count('class="hero-focus-icon"')==3
assert '#projects{background:linear-gradient(' in html and '#architecture-lab{background:radial-gradient(' in html
assert '.hero-actions .hero-cta{background:transparent' in html
assert 'prefers-reduced-motion' in (ROOT/'ambient-hex.css').read_text()
assert '.hero-actions { animation: fadeUp 0.5s 0.3s ease both; }' in html
assert not re.search(r'\.hero-cta\s*\{\s*animation:', html)
assert '@media(prefers-reduced-motion:reduce){.hero-eyebrow,h1.hero-name,.hero-headline,.hero-actions' in html
assert '.hero-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))' in html
assert '.hero-cert-logo,.hero-cert-generic{width:28px;height:28px' in html
assert html.count('class="feature-panel feature-panel-work"')==1
assert html.count('class="feature-panel feature-panel-lab"')==1
assert '#architecture-lab .lab-preview-action .lab-entry:focus-visible' in html
assert '[data-theme="dark"] #architecture-lab .lab-preview-action .lab-entry{background:#83b8ff' in html
def linear(c): return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def luminance(h): return sum(w*linear(int(h[i:i+2],16)/255) for i,w in zip((0,2,4),(.2126,.7152,.0722)))
assert '--secondary:    #E2E0DC' in html and '--placeholder:  #D1CFCB' in html
assert '--secondary:#E2E0DC' in (ROOT/'case-study.css').read_text()
# Dark copy and metadata meet AA on the page, card, and feature surfaces.
for fg in ('E2E0DC','D1CFCB'):
    for bg in ('141413','1E1E1C','252523','222330','20232e','1A2340'):
        l=sorted([luminance(fg),luminance(bg)])
        assert (l[1]+.05)/(l[0]+.05)>=7.0, (fg,bg)
for fg,bg in [('ffffff','2854c5'),('ffffff','2047b0'),('101b32','83b8ff'),('101b32','aed1ff')]:
    l=sorted([luminance(fg),luminance(bg)])
    assert (l[1]+.05)/(l[0]+.05)>=4.5, (fg,bg)
assert '23</strong><span>Reference designs'  in html and '3</strong><span>Data platforms' in html
assert 'id="work-group-controls"' in html.split('class="feature-panel feature-panel-work"',1)[1].split('id="work-items"',1)[0]
print('Hero credential counts, icons, action styles and both backdrops validated statically')
if '--static-only' in sys.argv: sys.exit(0)
from playwright.sync_api import sync_playwright
with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT))) as server,sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-sandbox'])
    for width in (320,390,768,1024,1366):
        for theme in ('light','dark'):
            page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
            page.route('https://**/*',lambda route: route.abort())
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            if page.locator('html').get_attribute('data-theme')!=theme:page.locator('#themeToggle').click()
            assert page.locator('html').get_attribute('data-theme')==theme
            assert page.locator('.hero-certs strong').all_text_contents()==['10','11','6']
            assert page.locator('.hero-cert-logo').count()==2
            assert page.locator('.hero-cert-logo').evaluate_all('(xs)=>xs.every(x=>x.complete&&x.naturalWidth>0)')
            assert page.locator('.hero-focus-row').count()==3
            assert page.locator('.hero-focus-icon svg').count()==3
            assert page.locator('.hero-primary').evaluate('(e)=>getComputedStyle(e).backgroundColor') != page.locator('.hero-cta').evaluate('(e)=>getComputedStyle(e).backgroundColor')
            assert page.locator('.hero-primary').bounding_box()['height']>=44 and page.locator('.hero-cta').bounding_box()['height']>=44
            if theme=='dark':
                assert page.locator('.about-text').evaluate('(e)=>getComputedStyle(e).color')=='rgb(226, 224, 220)'
                assert page.locator('.about-text').evaluate('(e)=>getComputedStyle(e).fontWeight')=='400'
                assert page.locator('.timeline-dates').first.evaluate('(e)=>getComputedStyle(e).color')=='rgb(209, 207, 203)'
            assert page.locator('.hero-actions').evaluate('(e)=>getComputedStyle(e).animationName')=='none'
            buttons=[page.locator(s).bounding_box() for s in ('.hero-primary','.hero-cta')]
            assert abs(buttons[0]['width']-buttons[1]['width'])<=1 and abs(buttons[0]['height']-buttons[1]['height'])<=1
            badges=page.locator('.hero-cert-item').evaluate_all('(xs)=>xs.map(x=>{const r=x.getBoundingClientRect();return {w:r.width,h:r.height,y:r.y}})')
            assert max(b['w'] for b in badges)-min(b['w'] for b in badges)<=1
            assert max(b['h'] for b in badges)-min(b['h'] for b in badges)<=1
            assert max(b['y'] for b in badges)-min(b['y'] for b in badges)<=1
            icons=page.locator('.hero-cert-logo,.hero-cert-generic').evaluate_all('(xs)=>xs.map(x=>{const r=x.getBoundingClientRect();return {w:r.width,h:r.height}})')
            assert all(i['w']==28 and i['h']==28 for i in icons)
            assert page.locator('.feature-panel').count()==2
            lab_button=page.locator('#architecture-lab .lab-preview-action .lab-entry')
            assert lab_button.get_attribute('href')=='/architecture-lab/'
            assert lab_button.bounding_box()['height']>=48
            assert lab_button.evaluate('(e)=>getComputedStyle(e).backgroundColor')==('rgb(131, 184, 255)' if theme=='dark' else 'rgb(40, 84, 197)')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            bgs=[page.locator(s).evaluate('(e)=>getComputedStyle(e).backgroundImage') for s in ('#projects','#architecture-lab')]
            assert all('gradient' in b for b in bgs) and bgs[0]!=bgs[1]
            page.locator('[data-work-filter=personal]').click();assert page.locator('.project-card[data-work-group=personal]:visible').count()==6
            assert page.locator('.project-card[data-work-group=personal] .project-period').count()==0
            page.locator('[data-work-filter=professional]').click();assert page.locator('.project-card[data-work-group=professional]:visible').count()==6
            if out:=os.getenv('HERO_SCREENSHOTS'):
                Path(out).mkdir(parents=True,exist_ok=True)
                page.locator('#hero').screenshot(path=str(Path(out)/f'hero-{width}-{theme}.png'),animations='disabled')
                if width==1366:
                    page.locator('#projects').scroll_into_view_if_needed(); page.wait_for_timeout(650)
                    page.locator('#projects').screenshot(path=str(Path(out)/f'work-{theme}.png'),animations='disabled')
                    page.locator('#architecture-lab').scroll_into_view_if_needed();page.wait_for_timeout(650)
                    page.locator('#architecture-lab').screenshot(path=str(Path(out)/f'lab-{theme}.png'),animations='disabled')
            print(width,theme,'hero and both backdrop checks passed');page.close()
    page=browser.new_page(viewport={'width':1366,'height':900},reduced_motion='no-preference')
    page.route('https://**/*',lambda route:route.abort())
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    assert page.locator('.hero-actions').evaluate('(e)=>getComputedStyle(e).animationName')=='fadeUp'
    assert page.locator('.hero-actions a').evaluate_all('(xs)=>xs.every(x=>getComputedStyle(x).animationName==="none")')
    page.close()
    browser.close();server.shutdown()
