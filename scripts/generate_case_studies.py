"""Generate the public static case-study routes, sitemap and compatibility page.

The work log data is the source of truth; no network access or external packages
are required. Commit generated output for static GitHub Pages deployments.
"""
from html import escape
from pathlib import Path
import json
import re
import sys
ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://jmfonacier.dev'
SITE_NAME = 'John Matthew Fonacier'
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')

def safe_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')

def h(value):
    return escape(str(value), quote=True)

def route(slug):
    return f'work/{slug}/'

def navlink(item, label, arrow):
    if not item:
        return f'<a id="{label}" hidden></a>'
    title = item['title']
    name = f'← {title}' if arrow == 'left' else f'{title} →'
    return f'<a id="{label}" href="../{h(item["slug"])}/">{h(name)}</a>'

def fallback_stages(stages):
    elements=[]
    for i,stage in enumerate(stages):
        if i:
            elements.append('<div class="down" aria-hidden="true">↓</div>')
        els=''.join(f'<div class="fallback-stage"><strong>{h(label)}</strong><span>{h(detail)}</span></div>' for label,detail in stage)
        elements.append(f'<div class="mobile-stage">{els}</div>')
    return '\n'.join(elements)

def render(case, i, cases):
    canonical = f'{BASE}/{route(case["slug"])}'
    title = f'{case["title"]} | {SITE_NAME}'
    desc = case['description']
    section = lambda n, label, field: f'<section class="case-section" aria-labelledby="{field}-title"><h2 id="{field}-title"><span class="section-id">{n:02d}</span>{label}</h2><p id="{field}">{h(case[field])}</p></section>'
    previous=navlink(cases[i-1] if i else None,'previous','left')
    next_link=navlink(cases[i+1] if i+1<len(cases) else None,'next','right')
    category=case['category'];category_label='Personal Project' if category=='personal' else 'Professional Work'
    graph={name:case[name] for name in ('title','flow','stages','edges','icons') if name in case}
    return f'''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)}</title>
<meta name="description" content="{h(desc)}">
<link rel="canonical" href="{h(canonical)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{h(SITE_NAME)}">
<meta property="og:title" content="{h(title)}">
<meta property="og:description" content="{h(desc)}">
<meta property="og:url" content="{h(canonical)}">
<meta property="og:image" content="https://jmfonacier.dev/assets/social-preview-v1.jpg">
<meta property="og:image:secure_url" content="https://jmfonacier.dev/assets/social-preview-v1.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="John Matthew Fonacier — Data Architecture &amp; AI Orchestration portfolio">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://jmfonacier.dev/assets/social-preview-v1.jpg">
<meta name="twitter:image:alt" content="John Matthew Fonacier — Data Architecture &amp; AI Orchestration portfolio">
<link rel="stylesheet" href="../../case-study.css">
</head>
<body>
<header><div class="top"><a class="back" id="back" href="../../index.html?workGroup={category}&amp;workPage={i//6+1}#projects">← Back to Work Log</a><button type="button" class="theme" id="theme" aria-label="Toggle color theme" hidden>Toggle theme</button></div></header>
<main>
<p class="eyebrow">Work Log / {category_label}</p>
<h1 id="title">{h(case["title"])}</h1>
<p id="intro" class="lede">{category_label} · {i+1} of {len(cases)}</p>
<div id="content">
{section(1,'Problem statement','problem')}
{section(2,'Solution','solution')}
<section class="case-section" aria-labelledby="architecture-title"><h2 id="architecture-title"><span class="section-id">03</span>Architecture diagram</h2>
<figure><svg id="diagram" class="diagram" role="img" aria-labelledby="diagram-title diagram-desc" xmlns="http://www.w3.org/2000/svg"></svg>
<div id="mobile-flow" class="mobile-flow" aria-label="Architecture stages">
{fallback_stages(case["stages"])}
</div><figcaption id="flow">{h(case["flow"])}</figcaption><p class="icon-legend">Technology logos identify confirmed products or tools; neutral icons show logical components.</p></figure><p id="scope" class="scope">{h(case["scope"])}</p></section>
<section class="case-section" aria-labelledby="impact-title"><h2 id="impact-title"><span class="section-id">04</span>Results / Impact</h2><span class="impact-label" id="impact-label">{h(case["impact_label"])}</span><p id="impact">{h(case["impact"])}</p></section>
<nav class="more" aria-label="Other case studies">{previous}{next_link}</nav>
</div>
</main>
<script type="application/json" id="case-model">{safe_json(graph)}</script>
<script src="../../case-study.js" defer></script>
<footer class="case-footer"><div id="analytics-settings" class="analytics-footer"><a href="/privacy/">Privacy notice</a></div></footer>
<script src="/analytics.js?v=20261228-2" defer></script>
</body></html>
'''

def legacy(cases):
    choices='\n'.join(f'<li><a href="{route(c["slug"])}">{h(c["title"])}</a></li>' for c in cases)
    slugs=safe_json([c['slug'] for c in cases])
    return f'''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Work Log Case Studies | {h(SITE_NAME)}</title>
<meta name="robots" content="noindex,follow">
<link rel="stylesheet" href="case-study.css">
</head>
<body><header><div class="top"><a class="back" href="index.html#projects">← Back to Work Log</a></div></header>
<main><h1 id="title">Work Log case studies</h1><p>Choose a case study from the updated list below.</p><ul>{choices}</ul></main>
<script>
'use strict';
const known={slugs};
const slug=new URLSearchParams(location.search).get('work');
if(known.includes(slug)) location.replace('work/'+encodeURIComponent(slug)+'/');
else if(slug!==null) document.getElementById('title').textContent='Case study not found';
</script></body></html>
'''

def outputs():
    cases=json.loads((ROOT/'case-data.json').read_text())
    assert len(cases)>=20 and len({c['slug'] for c in cases})==len(cases)
    assert all(c['category'] in ('personal','professional') for c in cases)
    assert all(SLUG.fullmatch(c['slug']) and 60<=len(c['description'])<=160 and c['impact'].strip() and c['impact_label'] in ('Demonstrated capability','Qualitative outcome') for c in cases)
    assert len({c['description'] for c in cases})==len(cases)
    files={}
    for category in ('professional','personal'):
        group=[c for c in cases if c['category']==category]
        files.update({ROOT/route(c['slug'])/'index.html':render(c,i,group) for i,c in enumerate(group)})
    files[ROOT/'case-study.html']=legacy(cases)
    urls=[BASE+'/']+[BASE+'/'+route(c['slug']) for c in cases]
    lab=json.loads((ROOT/'lab-data.json').read_text())
    urls += [BASE+'/architecture-lab/']+[BASE+'/architecture-lab/'+a['slug']+'/' for a in lab]
    files[ROOT/'sitemap.xml']='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{h(url)}</loc></url>\n' for url in urls)+'</urlset>\n'
    files[ROOT/'robots.txt']='User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n'
    return files

if __name__=='__main__':
    files=outputs()
    if '--check' in sys.argv:
        assert all(p.is_file() and p.read_text()==v for p,v in files.items()),'Generated static-page drift: run python scripts/generate_case_studies.py'
        actual=set((ROOT/'work').glob('*/index.html'))
        assert actual=={p for p in files if p.parent.parent.parent==ROOT and p.parent.parent.name=='work'},'Orphan case study'
        print(f'{len(files)} generated SEO files match source')
    else:
        for path,value in files.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(value)
        print(f'Generated {len(files)} SEO files')
