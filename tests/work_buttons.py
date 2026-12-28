"""Check the actual Work Log toggle at desktop and phone widths (no external requests)."""
from pathlib import Path
from functools import partial
from threading import Thread
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
import os, re

root = Path(__file__).resolve().parents[1]
def luminance(rgb):
    c = [int(v)/255 for v in re.findall(r'\d+',rgb)[:3]]
    return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),c))
def contrast(bg,fg):
    a,b=sorted((luminance(bg),luminance(fg)))
    return (b+.05)/(a+.05)
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
with ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root))) as server, sync_playwright() as p:
    Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    for width in (320,390,1440):
        page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
        page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
        page.goto(base+'/')
        buttons=page.locator('#work-group-controls button')
        assert buttons.count()==2
        for theme in ('light','dark'):
            page.evaluate("(theme)=>document.documentElement.dataset.theme=theme",theme)
            for i in (0,1):
                buttons.nth(i).focus()
                buttons.nth(i).press('Enter')
                assert buttons.nth(i).get_attribute('aria-pressed')=='true'
                assert buttons.nth(1-i).get_attribute('aria-pressed')=='false'
                assert page.locator('#work-items .project-card:visible').count()==6
                assert page.locator('#work-items .project-card:visible').evaluate_all('(cards,group)=>cards.every(c=>c.dataset.workGroup===group)',('professional','personal')[i])
                geom=buttons.evaluate_all("""els=>els.map(e=>{let c=getComputedStyle(e), r=e.getBoundingClientRect();return {height:r.height,width:r.width,background:c.backgroundColor,color:c.color,cursor:c.cursor,overflow:e.scrollWidth-e.clientWidth}})""")
                assert abs(geom[0]['width']-geom[1]['width'])<1 and abs(geom[0]['height']-geom[1]['height'])<1
                assert all(b['height']>=48 and b['cursor']=='pointer' and b['overflow']<=1 and contrast(b['background'],b['color'])>=4.5 for b in geom),geom
                assert geom[0]['background']!=geom[1]['background']
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                assert page.locator('#work-pages').is_visible()==(i==0)
            if width in (390,1440) and os.getenv('WORK_BUTTON_PREVIEW'):
                page.locator('.feature-panel-work').screenshot(path=f'{os.environ["WORK_BUTTON_PREVIEW"]}/{theme}-{width}.png')
        page.close()
    browser.close()
    print('Work Log: both themes, 320/390/1440 widths, all category presses, pagination, equal dimensions, 48px targets, 4.5:1 contrast, no overflow passed.')
