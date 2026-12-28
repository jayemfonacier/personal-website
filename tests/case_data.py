"""Offline integrity checks for public case study links and architecture content."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree

ROOT=Path(__file__).resolve().parents[1]
class Cards(HTMLParser):
    def __init__(self):
        super().__init__();self.titles=[];self.links=[];self.pending=False;self.groups=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='div' and d.get('class')=='project-card':self.groups.append(d.get('data-work-group'))
        if tag=='div' and d.get('class')=='project-title':self.pending=True
        if tag=='a' and d.get('class')=='project-detail':self.links.append(d['href'])
    def handle_data(self,data):
        if self.pending:self.titles.append(data);self.pending=False
p=Cards();p.feed((ROOT/'index.html').read_text())
d=json.loads((ROOT/'case-data.json').read_text())
assets=json.loads((ROOT/'case-icons.json').read_text())
assert len(d)==len(p.links)==len(p.titles)==20
assert p.groups==[x['category'] for x in d]
assert p.groups.count('professional')==14 and p.groups.count('personal')==6
assert p.titles==[x['title'] for x in d]
for item,link in zip(d,p.links):
    url=urlparse(link);assert not url.netloc and url.path=='work/'+item['slug']+'/' and not url.query
    assert all(item[k].strip() for k in ('problem','solution','flow','scope','impact','impact_label','description'))
    assert 3<=len(item['stages'])<=6
    ids={f'{i}:{j}' for i,s in enumerate(item['stages']) for j,n in enumerate(s)}
    assert all(1<=len(s)<=2 for s in item['stages'])
    assert all(len(n)==2 and all(x.strip() for x in n) for s in item['stages'] for n in s)
    assert all(a in ids and b in ids for a,b in item.get('edges',[]))
    assert all(k in ids and 1<=len(v)<=2 and all(n in assets for n in v) for k,v in item.get('icons',{}).items())
    # View source, not a JS-rendered DOM: search crawlers must get real content.
    html=(ROOT/url.path/'index.html').read_text()
    assert 'id="content" hidden' not in html
    assert f'<link rel="canonical" href="https://jmfonacier.dev/{url.path}">' in html
    assert f'<meta property="og:url" content="https://jmfonacier.dev/{url.path}">' in html
    assert ('workGroup='+item['category']+'&amp;workPage=') in html
    assert all(f'id="{k}"' in html for k in ('problem','solution','flow','scope','impact','impact-label','case-model'))
    from html import escape
    for k in ('problem','solution','flow','scope','impact','impact_label','description'):
        assert escape(item[k],quote=True) in html
    for stage in item['stages']:
        for title,detail in stage:
            assert escape(title,quote=True) in html and escape(detail,quote=True) in html
assert len(set(p.links))==len({x['slug'] for x in d})==20
print('20 navigation targets, titles, diagrams, graph nodes and scope statements verified')

ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
locs=[n.text for n in ElementTree.parse(ROOT/'sitemap.xml').findall('s:url/s:loc',ns)]
lab=json.loads((ROOT/'lab-data.json').read_text())
assert locs==['https://jmfonacier.dev/']+['https://jmfonacier.dev/'+path for path in p.links]+['https://jmfonacier.dev/architecture-lab/']+['https://jmfonacier.dev/architecture-lab/'+a['slug']+'/' for a in lab]
assert '<link rel="canonical" href="https://jmfonacier.dev/">' in (ROOT/'index.html').read_text()
assert 'Sitemap: https://jmfonacier.dev/sitemap.xml' in (ROOT/'robots.txt').read_text()
legacy=(ROOT/'case-study.html').read_text()
assert '<meta name="robots" content="noindex,follow">' in legacy
assert all(f'href="{path}"' in legacy for path in p.links)
assert len({x['description'] for x in d})==len(d)
print('Canonical case and Architecture Lab sitemap URLs and legacy fallbacks; static problem, solution, architecture and impact verified')
