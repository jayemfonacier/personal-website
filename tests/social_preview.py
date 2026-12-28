"""Check server-rendered social preview metadata on every indexed public route."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ASSET = 'https://jmfonacier.dev/assets/social-preview-v1.jpg'
class Meta(HTMLParser):
    def __init__(self):
        super().__init__(); self.values = {}; self.canonical = []
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == 'meta' and (key := d.get('property') or d.get('name')):
            self.values.setdefault(key, []).append(d.get('content'))
        if tag == 'link' and d.get('rel') == 'canonical': self.canonical.append(d.get('href'))

urls = [e.text for e in ElementTree.parse(ROOT/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
for url in urls:
    path = ROOT/urlparse(url).path.lstrip('/')/'index.html'
    parser = Meta(); parser.feed(path.read_text())
    assert parser.canonical == [url], path
    for key, value in {'og:url':url, 'og:image':ASSET,'og:image:secure_url':ASSET,'og:image:type':'image/jpeg','og:image:width':'1200','og:image:height':'630','twitter:card':'summary_large_image','twitter:image':ASSET}.items():
        assert parser.values.get(key)==[value], (path,key)
    for key in ('og:title','og:description','og:image:alt','twitter:image:alt'):
        assert len(parser.values.get(key,[]))==1 and parser.values[key][0],(path,key)
image = ROOT/'assets/social-preview-v1.jpg'
assert image.stat().st_size < 500_000 and image.read_bytes()[:2] == b'\xff\xd8'
print(f'{len(urls)} share previews with unique metadata and valid JPEG reference')
