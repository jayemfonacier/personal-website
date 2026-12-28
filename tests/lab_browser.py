"""Local production-path browser check; run with chromium/playwright installed."""
from pathlib import Path
import json,threading,os
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'lab-data.json').read_text())
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
try:
 with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    for width in (320,390,1440):
        page=browser.new_page(viewport={'width':width,'height':900})
        # Local assets only: do not send test traffic to GA or load external services.
        page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
        errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
        page.goto(base+'/')
        page.locator('a[href="/architecture-lab/"]').click()
        assert page.url==base+'/architecture-lab/'
        assert page.locator('.lab-card:visible').count()==6
        assert page.locator('#lab-page').inner_text()=='Page 1 of 4'
        page.locator('#lab-next').click(); assert page.locator('#lab-page').inner_text()=='Page 2 of 4'
        page.locator('#lab-prev').click(); assert page.locator('#lab-page').inner_text()=='Page 1 of 4'
        def no_overflow():
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(width,page.url)
        no_overflow()
        for platform in sorted({a['platform'] for a in data}):
            page.locator('#lab-filters select[name=platform]').select_option(platform)
            assert page.locator('.lab-card:visible').count()==min(6,sum(a['platform']==platform for a in data))
            page.locator('#lab-filters select[name=level]').select_option('Advanced')
            assert page.locator('.lab-card:visible').count()==min(6,sum(a['platform']==platform and a['level']=='Advanced' for a in data))
            page.locator('#lab-filters select[name=level]').select_option('all')
        page.locator('#lab-filters select[name=platform]').select_option('all')
        page.locator('.lab-card:visible h2 a').first.click()
        for a in data if width==390 else [data[0],data[-1]]:
            page.goto(base+'/architecture-lab/'+a['slug']+'/')
            no_overflow()
            assert page.locator('.resource-table tbody td').first.inner_text()!='—',(a['slug'],page.locator('#estimate-status').inner_text())
            assert page.locator('#target-throughput').inner_text().endswith('(before startup)')
            before=page.locator('#volume-day').inner_text()
            page.locator('[data-workload="filesPerRun"]').fill('777')
            assert page.locator('#volume-day').inner_text()!=before
            page.locator('[data-workload="filesPerRun"]').fill('-1')
            assert page.locator('#volume-day').inner_text()=='—'
            page.locator('button[type=reset]').click()
            page.wait_for_function("document.querySelector('#volume-day').textContent !== '—'")
            assert page.locator('#volume-day').inner_text()==before
            page.locator('.meter').first.locator('summary').click()
            factor=page.locator('.meter').first.locator('[data-field=resourceFactor]')
            factor.fill('123')
            assert page.locator('.meter').first.locator('summary').inner_text()
            no_overflow()
            page.locator('#theme').click()
            no_overflow()
        assert not errors,errors
        page.close()
    browser.close()
finally:server.shutdown()
print('Homepage → Architecture Lab → article, platform/level filters, editable/reset/invalid calculator inputs, theme, mobile and desktop overflow checks passed.')
