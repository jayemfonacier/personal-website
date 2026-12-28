from pathlib import Path
import sys,json,re
from html.parser import HTMLParser
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from generate_architecture_lab import validate,sources,route,outputs,mixed_order
data=validate(sources(),complete='--fixture' not in sys.argv)
home=(ROOT/'index.html').read_text()
assert home.count('<section id="architecture-lab"')==1 and home.count('href="/architecture-lab/"')==1
assert home.index('id="services"')<home.index('id="architecture-lab"')<home.index('id="experience"')
preview=home.split('<section id="architecture-lab"',1)[1].split('</section>',1)[0]
assert preview.count('class="lab-card"')==3
assert all(preview.count('data-platform="'+platform+'"')==1 for platform in ('Databricks','Fabric','Snowflake'))
assert 'Show more · All '+str(len(data))+' designs' in preview
assert all('/architecture-lab/'+slug+'/' in preview for slug in ('databricks-adf-batch-foundation','fabric-retail-foot-traffic-lakehouse-warehouse','snowflake-batch-warehouse-autosuspend'))
assert '/lab-cards.css?v=1' in home and '/assets/snowflake.svg' in preview
hub=(ROOT/'architecture-lab/index.html').read_text()
assert hub.count('class="lab-card"')==len(data) and hub.count('class="lab-card-diagram"')==len(data)
ordered=mixed_order(data)
assert len(ordered)==len(data) and {a['slug'] for a in ordered}=={a['slug'] for a in data}
assert ordered==mixed_order(data)
if len(data)==23:
    assert all({a['platform'] for a in ordered[i:i+6]}=={'Databricks','Fabric','Snowflake'} for i in range(0,len(ordered),6))
    assert ordered!=data
assert [m for m in re.findall(r'<article class="lab-card" data-platform="([^"]+)"',hub)]==[a['platform'] for a in ordered]

assert all(id_ in hub for id_ in ('id="lab-prev"','id="lab-next"','id="lab-page"'))
def luminance(color):
    vals=[int(color[i:i+2],16)/255 for i in (0,2,4)]
    vals=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in vals]
    return sum(a*b for a,b in zip(vals,(.2126,.7152,.0722)))
accents=re.findall(r'--platform-accent:#([0-9a-f]+);--platform-bg:#([0-9a-f]+);',(ROOT/'lab-cards.css').read_text())
assert len(accents)==6
for fg,bg in accents:
    a,b=sorted([luminance(fg),luminance(bg)])
    assert (b+.05)/(a+.05)>=4.5,(fg,bg)
print('Homepage has three featured cards; all 23 hub cards have snapshots and six accessible platform color pairs')
for p,s in outputs(data).items():
    assert p.read_text()==s
    if p.suffix!='.html':continue
    assert 'https://jmfonacier.dev/'+str(p.relative_to(ROOT)).removesuffix('index.html') in s
    assert '<link rel="icon" type="image/svg+xml" href="/favicon.svg">' in s
    assert '/analytics.js?v=20261228-2' in s
class Parse(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.links=[];self.counts={}
    def handle_starttag(self,t,attrs):
        d=dict(attrs)
        if 'id' in d:self.ids.append(d['id'])
        if t=='a':self.links.append(d.get('href',''))
        self.counts[t]=self.counts.get(t,0)+1
for a in data:
    path=ROOT/route(a)/'index.html'
    p=Parse();p.feed(path.read_text())
    assert len(p.ids)==len(set(p.ids))
    assert all(s['url'] in p.links for s in a['sources'])
    assert p.counts['input']>=5 and p.counts['details']==len(a['baseline']['components'])+len(a['proposed']['components'])
    assert p.counts['figure']==1
    assert '/architecture-lab/' in p.links
    if any(n.get('icon')=='databricks' for stage in a['architecture'] for n in stage):
        red=json.loads((ROOT/'cert-icons.json').read_text())['databricks']['data']
        assert red in path.read_text(),a['slug']
assert all('/'+route(a) in (ROOT/'architecture-lab/index.html').read_text() for a in data)
print(len(data),'static article routes, calculator controls, citations, architecture diagrams, index and preserved homepage order passed')
# Test the same canonical links as a static HTTP host would serve.
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import threading
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
    for p in ['','architecture-lab/','lab.js?v=2','lab.css?v=2','lab-cards.css?v=1','assets/snowflake.svg','favicon.svg','privacy/','sitemap.xml']+[route(a) for a in data]:
        with urlopen('http://127.0.0.1:'+str(server.server_port)+'/'+p) as resp:
            assert resp.status==200 and resp.read(),p
    print(len(data)+9,'production-path HTTP responses OK (homepage, lab index, assets, articles)')
finally:server.shutdown();server.server_close()
