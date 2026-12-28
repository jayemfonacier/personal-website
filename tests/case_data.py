"""Offline integrity checks for public case study links and architecture content."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlparse,parse_qs

ROOT=Path(__file__).resolve().parents[1]
class Cards(HTMLParser):
    def __init__(self):
        super().__init__();self.titles=[];self.links=[];self.pending=False
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='div' and d.get('class')=='project-title':self.pending=True
        if tag=='a' and d.get('class')=='project-detail':self.links.append(d['href'])
    def handle_data(self,data):
        if self.pending:self.titles.append(data);self.pending=False
p=Cards();p.feed((ROOT/'index.html').read_text())
d=json.loads((ROOT/'case-data.json').read_text())
assets=json.loads((ROOT/'case-icons.json').read_text())
assert len(d)==len(p.links)==len(p.titles)==19
assert p.titles==[x['title'] for x in d]
for item,link in zip(d,p.links):
    url=urlparse(link);assert not url.netloc and url.path=='case-study.html' and parse_qs(url.query)=={'work':[item['slug']]}
    assert all(item[k].strip() for k in ('problem','solution','flow','scope'))
    assert 3<=len(item['stages'])<=6
    ids={f'{i}:{j}' for i,s in enumerate(item['stages']) for j,n in enumerate(s)}
    assert all(1<=len(s)<=2 for s in item['stages'])
    assert all(len(n)==2 and all(x.strip() for x in n) for s in item['stages'] for n in s)
    assert all(a in ids and b in ids for a,b in item.get('edges',[]))
    assert all(k in ids and 1<=len(v)<=2 and all(n in assets for n in v) for k,v in item.get('icons',{}).items())
assert len(set(p.links))==len({x['slug'] for x in d})==19
print('19 navigation targets, titles, diagrams, graph nodes and scope statements verified')
