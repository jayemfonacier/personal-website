"""Maintain a complete, human-readable Markdown content contract beside the site.

Use --write after an intentional content revision. Default/check fails when the
published HTML or case-study data drifts from CONTENT.md.
"""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import sys
ROOT=Path(__file__).resolve().parents[1]
VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr','path','circle','line','rect','polyline','polygon','ellipse'}
class Node:
    def __init__(self,tag='',attrs=()):
        self.tag=tag;self.attrs=dict(attrs);self.children=[]
    def walk(self):
        for n in self.children:
            if isinstance(n,Node):
                yield n;yield from n.walk()
    def cls(self,c):return [n for n in self.walk() if c in n.attrs.get('class','').split()]
    def id(self,k):return next(n for n in self.walk() if n.attrs.get('id')==k)
    def raw(self):return ''.join(n if isinstance(n,str) else (' ' if n.tag=='br' else n.raw()) for n in self.children)
    def text(self):return re.sub(r'\s+',' ',self.raw()).strip()
    def one(self,c):return self.cls(c)[0].text()
class Parser(HTMLParser):
    def __init__(self):
        super().__init__();self.root=Node();self.stack=[self.root]
    def handle_starttag(self,tag,attrs):
        n=Node(tag,attrs);self.stack[-1].children.append(n)
        if tag not in VOID:self.stack.append(n)
    def handle_startendtag(self,tag,attrs):
        self.stack[-1].children.append(Node(tag,attrs))
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i].tag==tag:self.stack=self.stack[:i];break
    def handle_data(self,s):self.stack[-1].children.append(s)
def compose():
    p=Parser();p.feed((ROOT/'index.html').read_text());doc=p.root
    cases=json.loads((ROOT/'case-data.json').read_text());logos=json.loads((ROOT/'case-icons.json').read_text())
    certlogos=json.loads((ROOT/'cert-icons.json').read_text())
    lines=['# Portfolio content inventory','','This is the complete Markdown content contract for the public portfolio. Keep it in sync with the homepage and case-study records before layout or content changes. Professional and earlier work remains anonymized. Verified personal product names may be public; private repository identifiers, code, personal records, actual travel/schedules, credentials and deployment configuration must never appear in public files.','','## Profile']
    hero=doc.id('hero')
    lines.extend([hero.one('hero-name'),'',hero.one('hero-eyebrow'),'',hero.one('hero-headline'),'','### Current focus'])
    for n in hero.cls('hero-capabilities')[0].children:
        if isinstance(n,Node) and n.tag=='div':
            lines.append('- '+' — '.join(c.text() for c in n.children if isinstance(c,Node)))
    lines.extend(['','### Background','',doc.one('about-text'),'','## Focus areas'])
    for n in doc.cls('service-card'):
        lines += ['', '### '+n.one('service-title'),n.one('service-desc')]
    lines+=['','## Experience']
    for n in doc.cls('timeline-item'):
        lines+=['','### '+n.one('timeline-role'),n.one('timeline-company')+' | '+n.one('timeline-dates')]
        subs=n.cls('sub-role')
        if subs:
            for sub in subs:
                lines+=['','#### '+sub.one('sub-role-title'),sub.one('sub-role-dates')]
                lines+=['- '+li.text() for li in sub.walk() if li.tag=='li']
        else:lines+=['- '+li.text() for li in n.walk() if li.tag=='li']
    lines+=['','## Work Log and case studies']
    cards=doc.cls('project-card')
    assert len(cards)==len(cases)>=20
    last_category=None
    for card,case in zip(cards,cases):
        assert card.one('project-title')==case['title']
        assert card.attrs.get('data-work-group')==case['category']
        if case['category']!=last_category:
            lines+=['','### '+('Personal Projects' if case['category']=='personal' else 'Professional and earlier work')]
            last_category=case['category']
        periods=card.cls('project-period')
        assert len(periods)==(1 if case['category']=='professional' else 0)
        lines+=['','#### '+case['title']]+([periods[0].text()] if periods else [])+[card.one('project-desc'),'','Technologies: '+', '.join(n.text() for n in card.cls('tag')),'','Case-study route: `work/'+case['slug']+'/`','','**Problem statement**',case['problem'],'','**Solution**',case['solution'],'','**Architecture**']
        for i,stage in enumerate(case['stages'],1):
            lines.append(f'{i}. '+'; '.join(f'{label} ({detail})' for label,detail in stage))
        lines+=['','Flow: '+case['flow'],'Scope: '+case['scope'],'','**Results / Impact ('+case['impact_label']+')**',case['impact'],'','Search description: '+case['description']]
        if case.get('icons'):lines.append('Logo references: '+', '.join(dict.fromkeys(k for values in case['icons'].values() for k in values)))
    lines+=['','## AI Delivery Workflow']
    workflow=doc.id('ai-workflow')
    for node in workflow.cls('workflow-node'):lines.append('- '+node.text())
    lines+=['',workflow.one('workflow-feedback'),workflow.id('workflow-caption').text()]
    lines+=['','## GitHub Activity','','Display: rolling 90-day selected personal-project default-branch commits (including AI-assisted work), active days and daily heatmap. Aggregate data only; private names and code excluded.']
    lines+=['','## Skills and tools']
    for g in doc.cls('skill-group'):
        lines+=['','### '+g.one('skill-group-label')]+['- '+x.text() for x in g.cls('skill-item')]
    lines+=['','### Integration reference (anonymized)','WorkGuru, Zoho CRM, Employment Hero and Xero are supported by prior integration work notes; do not identify the client in public presentation. Do not assert completion or specific production topology beyond verified evidence.','','## Certifications']
    for g in doc.cls('cert-group'):
        lines+=['','### '+g.one('cert-group-header')]
        for n in g.cls('cert-item'):
            date=n.one('cert-date');mark=n.attrs.get('data-cert-icon','credential')
            lines.append('- '+n.one('cert-name')+' | '+date+(' | Issuer/product mark: '+mark if mark in certlogos else ''))
    lines+=['','## Education']
    for n in doc.cls('edu-item'):
        for c in ['edu-school','edu-degree','edu-year','edu-honors']:lines.append('- '+n.one(c))
    lines+=['','## Public contact information','',doc.one('contact-intro')]
    for a in doc.cls('contact-btn'):lines.append('- '+a.text()+' ('+a.attrs['href']+')')
    lines+=['','## Architecture Lab','- Educational reference designs for Databricks, Microsoft Fabric and Snowflake. See [LAB_CONTENT.md](LAB_CONTENT.md) and lab-data.json for the complete design inventory.','- Interactive resource estimates model compute and storage units, not measured client consumption or monetary charges.']
    lines+=['','## Presentation rules','- Work Log: separate Professional Work and Personal Projects views with six entries per page; professional work is default. Personal product names are acknowledged; no personal project dates or private repository details are displayed. Every entry has a unique case study with Problem, Solution, Architecture and Results / Impact.','- Skills and credentials: three representative entries per group, expand to read every remaining entry.','- Use verified brand assets for confirmed technologies and credential providers; use neutral symbols for unverified/generic components. Preserve sources in ICON_CREDITS.md and icon JSON files.','- Keep the hero and background concise; prioritize actual current data engineering, AI orchestration and delivery experience.','- No private client association or unverified metrics. Preserve verified dates and issue/expiry details.']
    lines+=['','## Website privacy and analytics','- Optional Google Analytics 4 Standard, disabled by default unless visitors consent.','- No advertising personalization, optional account sharing, or enhanced measurement.','- Private reports, canonical page paths and sanitized referrals.','- One compact Privacy & analytics control; visitor preferences and privacy notice: /privacy/.']
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    path=ROOT/'CONTENT.md';s=compose()
    if '--write' in sys.argv:path.write_text(s);print('Wrote complete portfolio inventory')
    else:assert path.read_text()==s,'CONTENT.md drift: revise Markdown and site together';print('Portfolio Markdown content parity verified')
