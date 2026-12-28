"""Generate indexable educational designs from lab-data.json; no cloud calls."""
import json,sys,math,random
from pathlib import Path
from html import escape
from urllib.parse import urlparse
import re
ROOT=Path(__file__).resolve().parents[1]
BASE='https://jmfonacier.dev'
PLATFORMS=('Databricks','Fabric','Snowflake')
LEVELS=('Foundation','Intermediate','Advanced')
LIMITS={'filesPerRun':('Files per run',0,1000000,1),'fileSizeMB':('File size (MB)',0,1000000,.01),'runsPerDay':('Runs per day',0,86400,1),'daysPerMonth':('Days per month',1,31,1),'retentionDays':('Retention (days)',0,3650,1),'targetMinutes':('Target processing window (minutes/run)',1,1440,1),'resourceFactor':('Resource factor per unit',0,1000000,.001),'units':('Resource units',0,1000000,.001),'startupMinutes':('Startup minutes',0,1440,.01),'throughputGBh':('Throughput (GB/hour)',.01,100000000,.01),'minMinutes':('Minimum minutes',0,1440,.01),'hoursPerDay':('Hours per day',0,24,.01),'multiplier':('Storage copy / compression multiplier',0,1000000,.001)}
F_TYPES={'run-hour':['startupMinutes','throughputGBh','minMinutes'],'fixed-hour':['hoursPerDay'],'per-run':[],'input-gb':[],'storage-gb-month':['multiplier'],'file-1000':[]}
FORMULAS={'run-hour':'max(minimum hours, startup hours + GB/run ÷ throughput) × monthly runs','fixed-hour':'hours/day × days/month','per-run':'monthly runs','input-gb':'GB/month','storage-gb-month':'GB/day × retention days × storage multiplier','file-1000':'monthly files ÷ 1,000'}
METER_NAMES={'run-hour':'Runtime hours','fixed-hour':'Provisioned hours','per-run':'Runs','input-gb':'GB ingested','storage-gb-month':'GB-months','file-1000':'1,000-file blocks'}
ICONS={'adf':'azuredatafactory','azure-data-factory':'azuredatafactory','azuredatafactory':'azuredatafactory','onelake':'fabriclakehouse','lakehouse':'fabriclakehouse','fabric':'fabric','databricks':'databricks','python':'python','postgresql':'postgresql','github':'github'}
def h(v):return escape(str(v),quote=True)
def safe_json(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
def route(a):return 'architecture-lab/'+a['slug']+'/'
def sources():
    return json.loads((ROOT/'lab-data.json').read_text())
def validate(data,complete=True):
    assert isinstance(data,list)
    if complete:assert len(data)>=20 and all(sum(a['platform']==p for a in data)>=6 for p in PLATFORMS)
    assert len({a['slug'] for a in data})==len(data)==len({a['title'] for a in data})
    for a in data:
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',a['slug'])
        assert a['platform'] in PLATFORMS and a['level'] in LEVELS
        for k in ('title','summary','scenario','objective','impact'):assert isinstance(a[k],str) and a[k].strip()
        for k in ('solution','tradeoffs','assumptions'):assert a[k] and all(isinstance(v,str) and v.strip() for v in a[k])
        assert len(a['architecture'])>=2
        for s in a['architecture']:
            assert s and all(n['name'].strip() and n['detail'].strip() for n in s)
        assert a['sources'] and all(s['label'] and urlparse(s['url']).scheme=='https' and urlparse(s['url']).netloc for s in a['sources'])
        assert set(a['inputs'])==set(list(LIMITS)[:5])
        def check(key,n):
            assert isinstance(n,(float,int)) and not isinstance(n,bool) and math.isfinite(n) and LIMITS[key][1]<=n<=LIMITS[key][2],(a['slug'],key,n)
        for k,v in a['inputs'].items():check(k,v)
        for side in ('baseline','proposed'):
            m=a[side];assert m['label'] and m['components']
            for c in m['components']:
                assert c['name'] and c['type'] in F_TYPES
                assert 'rate' not in c and c['resourceUnit']
                for k in ['resourceFactor','units']+F_TYPES[c['type']]:check(k,c[k])
    return data
def field(k,v,attrs,override=None):
    label,lo,hi,step=LIMITS[k]
    label=override or label
    step=step if k in ('filesPerRun','runsPerDay','daysPerMonth','retentionDays') else 'any'
    return f'<label>{h(label)}<input type="number" min="{lo}" max="{hi}" step="{step}" value="{h(v)}" required {attrs}></label>'
def shell(title,description,path,body,article=False):
    canon=f'{BASE}/{path}'
    return f'''<!doctype html>
<html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="/favicon.svg"><title>{h(title)} | John Matthew Fonacier</title><meta name="description" content="{h(description)}"><link rel="canonical" href="{h(canon)}">
<meta property="og:type" content="{'article' if article else 'website'}"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(description)}"><meta property="og:url" content="{h(canon)}"><meta property="og:image" content="https://jmfonacier.dev/assets/social-preview-v1.jpg">
<meta property="og:image:secure_url" content="https://jmfonacier.dev/assets/social-preview-v1.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="John Matthew Fonacier — Data Architecture &amp; AI Orchestration portfolio">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://jmfonacier.dev/assets/social-preview-v1.jpg">
<meta name="twitter:image:alt" content="John Matthew Fonacier — Data Architecture &amp; AI Orchestration portfolio">
<link rel="stylesheet" href="/case-study.css"><link rel="stylesheet" href="/lab.css?v={1 if article else 2}">{"" if article else '<link rel="stylesheet" href="/lab-cards.css?v=1">'}
</head><body><header><div class="top"><a class="back" href="{'/architecture-lab/' if article else '/#architecture-lab'}">← {'Architecture Lab' if article else 'Portfolio'}</a><button type="button" class="theme" id="theme" aria-label="Toggle color theme" hidden>Toggle theme</button></div></header>
<main class="lab-intro">{body}</main>
<footer class="case-footer"><div id="analytics-settings" class="analytics-footer"><a href="/privacy/">Privacy notice</a></div></footer>
<script src="/lab.js?v={1 if article else 2}" defer></script><script src="/analytics.js?v=20261228-2" defer></script></body></html>
'''
def list_items(content):return '<ul>'+''.join('<li>'+h(x)+'</li>' for x in content)+'</ul>'
def cards(data,preview=False):
    icons=json.loads((ROOT/'case-icons.json').read_text())
    marks={'Databricks':json.loads((ROOT/'cert-icons.json').read_text())['databricks']['data'],'Fabric':icons['fabric']['data'],'Snowflake':'/assets/snowflake.svg'}
    featured_flows={
      'databricks-adf-batch-foundation':['Data Factory','Databricks','Delta Lake'],
      'fabric-retail-foot-traffic-lakehouse-warehouse':['Lakehouse','Warehouse','Power BI'],
      'snowflake-batch-warehouse-autosuspend':['Object stage','XS warehouse','Curated tables']}
    items=[]
    for a in data:
        stages=a['architecture'];sample=[stages[0][0]['name'],stages[len(stages)//2][0]['name'],stages[-1][0]['name']]
        bits=featured_flows.get(a['slug'],sample)
        flow='<div class="lab-card-flow" aria-label="Architecture snapshot: '+h(' to '.join(bits))+'">'+''.join(('<span class="lab-card-arrow" aria-hidden="true">→</span>' if i else '')+f'<span class="lab-card-node" title="{h(label)}"><span class="lab-card-node-dot" aria-hidden="true"></span><span>{h(label)}</span></span>' for i,label in enumerate(bits))+'</div>'
        header=f'<div class="lab-card-top"><div class="lab-card-brand"><img src="{h(marks[a["platform"]])}" alt="" width="32" height="32"><span class="lab-chip lab-platform">{h(a["platform"])}</span></div><span class="lab-chip lab-level">{h(a["level"])}</span></div>'
        footer=f'<div class="lab-card-footer"><span>{len(stages)} stages · Compute model</span><a href="/{route(a)}" aria-label="{h("Explore "+a["title"])}">Read design <span aria-hidden="true">→</span></a></div>'
        heading='h3' if preview else 'h2'
        items.append(f'<article class="lab-card" data-platform="{h(a["platform"])}" data-level="{h(a["level"])}">{header}<{heading}><a href="/{route(a)}">{h(a["title"])}</a></{heading}><p>{h(a["summary"])}</p><div class="lab-card-diagram"><span class="lab-card-eyebrow">Architecture snapshot</span>{flow}</div>{footer}</article>')
    return ''.join(items)
def home_preview(data):
    picks=['databricks-adf-batch-foundation','fabric-retail-foot-traffic-lakehouse-warehouse','snowflake-batch-warehouse-autosuspend']
    selected=[next(a for a in data if a['slug']==slug) for slug in picks]
    return f'''<section id="architecture-lab" class="section">
  <div class="container">
    <div class="reveal">
      <div class="section-label">Architecture Lab</div>
      <h2 class="section-title">Architecture Lab</h2>
      <div class="feature-panel feature-panel-lab">
        <div class="feature-panel-intro"><span class="feature-panel-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3h6M10 3v7l-6 9a1 1 0 0 0 1 2h14a1 1 0 0 0 1-2l-6-9V3M7 15h10"/><circle cx="10" cy="17.5" r=".7"/><circle cx="15" cy="18.5" r=".7"/></svg></span><div><strong>Explore reference architectures</strong><p>Deployment diagrams, practical tradeoffs and interactive compute estimates.</p></div></div>
        <div class="feature-panel-metrics"><div><strong>{len(data)}</strong><span>Reference designs</span></div><div><strong>{len(PLATFORMS)}</strong><span>Data platforms</span></div><div><strong>Compute</strong><span>Interactive sizing</span></div></div>
      </div>
      <div class="lab-preview-grid">{cards(selected,preview=True)}</div>
      <div class="lab-preview-action"><a href="/architecture-lab/" class="lab-entry">Show more · All {len(data)} designs →</a></div>
    </div>
  </div>
</section>'''
def update_home(data,check=False):
    p=ROOT/'index.html';original=p.read_text()
    start=original.index('<section id="architecture-lab"');end=original.index('</section>',start)+len('</section>')
    updated=original[:start]+home_preview(data)+original[end:]
    css='<link rel="stylesheet" href="/lab-cards.css?v=1">'
    if css not in updated:updated=updated.replace('</head>',css+'\n</head>',1)
    if check:assert original==updated,'Architecture Lab homepage preview drift'
    else:p.write_text(updated)
def mixed_order(data):
    """Stable shuffled platform presentation: spread every platform across pages when feasible."""
    rng=random.Random(20261228)
    groups={p:[a for a in data if a['platform']==p] for p in PLATFORMS}
    sizes=[min(6,len(data)-i) for i in range(0,len(data),6)]
    if not sizes:return []
    if min(sizes)>=len(PLATFORMS) and all(len(g)>=len(sizes) for g in groups.values()):
        # Guarantee one of each platform per page; shuffle the remaining slots.
        slots=[list(PLATFORMS) for _ in sizes]
        extras=[p for p,g in groups.items() for _ in range(len(g)-len(sizes))]
        rng.shuffle(extras)
        for i,size in enumerate(sizes):
            for _ in range(size-len(slots[i])):slots[i].append(extras.pop())
            rng.shuffle(slots[i])
        # Keep the learning progression within each platform while mixing the cards.
        return [groups[p].pop(0) for page in slots for p in page]
    mixed=list(data);rng.shuffle(mixed);return mixed
def index(data):
    options=lambda ll:''.join(f'<option value="{h(x)}">{h(x)}</option>' for x in ll)
    body=f'''<p class="eyebrow">Architecture Lab / Reference designs</p><h1>Architecture Lab</h1><p class="lede">Explore {len(data)} data-platform deployment scenarios across Databricks, Microsoft Fabric and Snowflake. Each design includes a proposed architecture, implementation decisions, tradeoffs and an editable compute model.</p><p class="lab-note">Educational reference designs; not deployed client work. All resource and impact estimates are illustrative and must be validated with representative workload benchmarks.</p><form id="lab-filters" class="lab-filter" hidden><label>Platform<select name="platform"><option value="all">All platforms</option>{options(PLATFORMS)}</select></label><label>Complexity<select name="level"><option value="all">All levels</option>{options(LEVELS)}</select></label><p id="lab-count" aria-live="polite">{len(data)} designs</p></form><div class="lab-grid" id="lab-results">{cards(mixed_order(data))}</div><nav class="lab-pagination" id="lab-pagination" aria-label="Architecture Lab pages" hidden><button type="button" id="lab-prev" aria-controls="lab-results">← Previous</button><span id="lab-page" aria-live="polite">Page 1</span><button type="button" id="lab-next" aria-controls="lab-results">Next →</button></nav>'''
    return shell('Architecture Lab','Deployment designs and configurable compute estimates for Databricks, Microsoft Fabric and Snowflake.', 'architecture-lab/',body)
def diagram(a,icons):
    stages=[]
    for i,s in enumerate(a['architecture']):
        nodes=[]
        for n in s:
            icon=ICONS.get(n.get('icon',''));img=''
            if a['platform']=='Fabric' and n.get('icon')=='adf':icon='fabric'
            if icon in icons:img=f'<img alt="" src="{h(icons[icon]["data"])}" width="30" height="30">'
            nodes.append(f'<li class="lab-node">{img}<div><strong>{h(n["name"])}</strong><span>{h(n["detail"])}</span></div></li>')
        stages.append(f'<li><p class="eyebrow">Stage {i+1}</p><ul class="lab-stage">{"".join(nodes)}</ul></li>')
        if i<len(a['architecture'])-1:stages.append('<li class="lab-arrow" aria-hidden="true">↓</li>')
    return '<figure><ol class="lab-flow" aria-label="Architecture stages">' + ''.join(stages) + '</ol><figcaption>Conceptual data and control flow, top to bottom. Nodes in the same stage may act in parallel or support the same operation.</figcaption></figure>'
def key_of(k):return re.sub(r'[^a-z0-9]+','-',k.lower()).strip('-')
def capacity_helper(a):
    platform=a['platform']
    if platform=='Fabric':
        desc='Select a Fabric capacity size: F SKUs specify provisioned Capacity Units (CUs). The modeled CU-hours budget is capacity CUs × allocated or provisioned hours × equivalent capacity quantity. It is not measured CU consumption or a recommended SKU. Actual operation usage, smoothing and throttling need Capacity Metrics and workload validation.'
        choices=[(f'F{v}',v) for v in [2,4,8,16,32,64,128,256,512,1024,2048]]
        fields='<label>Capacity SKU<select id="capacity-size">'+''.join(f'<option value="{v}"{" selected" if v==8 else ""}>{name} ({v} CU)</option>' for name,v in choices)+'</select></label><label>Equivalent capacity quantity<input id="capacity-count" type="number" min="0" max="1000000" step="any" value="1"></label>'
        source='https://learn.microsoft.com/en-us/fabric/enterprise/plan-capacity'
        eligible=lambda c:c['resourceUnit'] in ('Allocated CU-hours','Provisioned CU-hours')
        action='Apply CUs and capacity-equivalent quantity'
    elif platform=='Snowflake':
        desc='Standard Gen1 virtual warehouse sizes use credits/hour per active cluster. Size and active cluster count estimate credits; minimum billing increments, Gen2 and specialized compute may differ. Serverless consumption is not equivalent to virtual warehouse sizing.'
        choices=list(zip(['XS','S','M','L','XL','2XL','3XL','4XL','5XL','6XL'],[1,2,4,8,16,32,64,128,256,512]))
        fields='<label>Gen1 warehouse size<select id="capacity-size">'+''.join(f'<option value="{v}">{name} ({v} credits/h)</option>' for name,v in choices)+'</select></label><label>Active clusters<input id="capacity-count" type="number" min="1" max="100" step="1" value="1"></label>'
        source='https://docs.snowflake.com/en/user-guide/warehouses-overview'
        eligible=lambda c:c['resourceUnit']=='Estimated Snowflake credits' and c['type'] in ('run-hour','fixed-hour')
        action='Apply credits/hour and clusters'
    else:
        desc='Databricks classic compute uses DBUs and underlying VM resources. Node count × measured or assumed DBUs/node-hour gives an estimate of Databricks consumption; VM node-hours are separate: when selecting a classic node count, edit corresponding VM component node counts to match (including driver and worker allocations). This helper will not automatically alter those components. Serverless has no equivalent classic node size and uses a separate workload-hour assumption.'
        fields='<label>Assumed DBUs / node-hour<input id="capacity-size" type="number" min="0" max="10000" step="any" value="1"></label><label>Classic compute nodes<input id="capacity-count" type="number" min="0" max="1000000" step="1" value="2"></label>'
        source='https://learn.microsoft.com/en-us/azure/databricks/compute/configure'
        eligible=lambda c:c['resourceUnit']=='Estimated DBUs' and 'serverless' not in c['name'].lower()
        action='Apply DBU factor and node count'
    options=[]
    for side in ('baseline','proposed'):
        for i,c in enumerate(a[side]['components']):
            if eligible(c):options.append(f'<option value="{side}-{i}">{h(side.title()+": "+c["name"])}</option>')
    selection='<label>Apply to selected model component<select id="capacity-target">'+''.join(options)+'</select></label><button type="button" id="capacity-apply">'+action+'</button>' if options else '<p>No eligible compute meter in this scenario; this helper is reference-only.</p>'
    return f'<aside class="capacity-helper" data-platform="{platform}" aria-labelledby="capacity-title"><h3 id="capacity-title">{platform} sizing helper</h3><p>{h(desc)} <a href="{source}">Official compute reference</a>.</p><div class="cost-grid">{fields}</div><p><strong id="capacity-result" aria-live="polite">—</strong></p>{selection}<p id="capacity-status" role="status">The helper updates only the selected component. It never changes throughput, runtime, storage or other components. It does not recommend a capacity or warehouse size or assume proportional throughput.</p></aside>'
def estimate(c,w):
    gb=w['filesPerRun']*w['fileSizeMB']/1024
    runs=w['runsPerDay']*w['daysPerMonth'];t=c['type']
    if t=='run-hour':q=max(c['minMinutes']/60,c['startupMinutes']/60+gb/c['throughputGBh'])*runs
    elif t=='fixed-hour':q=c['hoursPerDay']*w['daysPerMonth']
    elif t=='per-run':q=runs
    elif t=='input-gb':q=gb*runs
    elif t=='storage-gb-month':q=gb*w['runsPerDay']*w['retentionDays']*c['multiplier']
    elif t=='file-1000':q=w['filesPerRun']*runs/1000
    return q,None if c['resourceUnit']=='Not estimated' else q*c['resourceFactor']*c['units']
def calculator(a):
    w=a['inputs'];work={**w,'targetMinutes':60}
    inputs=''.join(field(k,v,f'data-workload="{k}"') for k,v in work.items())
    parts=[];totals={};fmt=lambda n:f'{n:,.3f}'.rstrip('0').rstrip('.')
    for side in ('baseline','proposed'):
        m=a[side];totals[side]={};parts.append(f'<h3>{h(m["label"])} · {side.title()}</h3>')
        for i,c in enumerate(m['components']):
            q,usage=estimate(c,w);unit=c['resourceUnit']
            if usage is not None:totals[side][unit]=totals[side].get(unit,0)+usage
            labels={}
            if unit in ('Allocated CU-hours','Provisioned CU-hours'):labels={'resourceFactor':'Capacity CUs per equivalent capacity','units':'Capacity-equivalent quantity'}
            elif unit=='Estimated Snowflake credits':labels={'resourceFactor':'Credits/hour per active cluster','units':'Active cluster equivalents'}
            elif unit=='Estimated DBUs':labels={'resourceFactor':'Assumed DBUs / workload-hour' if 'serverless' in c['name'].lower() else 'Assumed DBUs / node-hour','units':'Workload equivalents' if 'serverless' in c['name'].lower() else 'Classic nodes'}
            elif unit=='VM node-hours':labels={'units':'VM node count','resourceFactor':'Node-equivalent multiplier'}
            fs=''.join(field(k,c[k],f'data-side="{side}" data-index="{i}" data-field="{k}"',labels.get(k)) for k in ['units','resourceFactor']+F_TYPES[c['type']])
            amount='Not estimated' if usage is None else fmt(usage)+' '+unit
            parts.append(f'<details class="meter"><summary>{h(c["name"])}: <span id="{side}-amount-{i}" data-estimate>{h(amount)}</span></summary><p>{h(METER_NAMES[c["type"]])}: <span id="{side}-quantity-{i}" data-estimate>{fmt(q)}</span> · Quantity = {h(FORMULAS[c["type"]])}. Modeled resource = quantity × units × resource factor; resource unit: {h(unit)}.</p><div class="meter-grid">{fs}</div></details>')
    comparisons=[]
    for unit in sorted(set(totals['baseline'])|set(totals['proposed'])):
        b=totals['baseline'].get(unit);p=totals['proposed'].get(unit);key=key_of(unit)
        difference='Not like-for-like' if b is None or p is None else ('−' if b>=p else '+')+fmt(abs(b-p))+(f' ({abs((b-p)/b*100):.1f}%)' if b else ' (zero baseline)')
        comparisons.append(f'<tr><th scope="row">{h(unit)}</th><td id="baseline-{key}" data-estimate>{fmt(b) if b is not None else "—"}</td><td id="proposed-{key}" data-estimate>{fmt(p) if p is not None else "—"}</td><td id="difference-{key}" data-estimate>{h(difference)}</td></tr>')
    day=w['filesPerRun']*w['fileSizeMB']/1024*w['runsPerDay']
    per_run=w['filesPerRun']*w['fileSizeMB']/1024;window=min(60,1440/w['runsPerDay']) if w['runsPerDay'] else 60
    model={k:a[k] for k in ['baseline','proposed']}
    return f'''<form id="compute-calculator" class="cost-calculator"><p>Change workload and target duration to estimate monthly resource usage. Expand a component to change throughput, runtime assumptions and compute factors. Data volume uses a binary convention (1 GB = 1,024 MB; equivalent to GiB/MiB) for this illustrative model.</p><div class="cost-grid">{inputs}</div><p class="lab-metrics"><strong id="volume-day" data-estimate>{fmt(day)} GB/day</strong><strong id="volume-month" data-estimate>{fmt(day*w["daysPerMonth"])} GB/month</strong><strong id="target-throughput" data-estimate>{fmt(per_run/(window/60))} GB/hour in {fmt(window)} min effective window (before startup)</strong></p><div class="resource-table" aria-live="polite"><table><caption>Monthly resource estimates by comparable unit</caption><thead><tr><th>Resource</th><th>Baseline</th><th>Proposed</th><th>Change</th></tr></thead><tbody>{"".join(comparisons)}</tbody></table></div><p id="estimate-status" role="status">Default illustrative estimates. Enable JavaScript to recalculate after editing.</p><button type="reset">Reset assumptions</button>{"".join(parts)}</form><script type="application/json" id="lab-model">{safe_json(model)}</script><p class="lab-note">Educational resource models are not measured consumption, validated throughput, or automatic SKU sizing. Runtime is simplified; check freshness, concurrency, operations, actual capacity telemetry and service-specific limits. Estimates for unlike meters are never combined. Component allocations can overlap in a shared capacity; do not interpret the sum as a billable total or simultaneous capacity requirement.</p>'''
def article(a,icons):
    src='<ul class="lab-sources">'+''.join(f'<li><a href="{h(s["url"])}">{h(s["label"])}</a></li>' for s in a['sources'])+'</ul>'
    body=f'''<p class="eyebrow">Architecture Lab / {h(a["platform"])} / {h(a["level"])}</p><h1>{h(a["title"])}</h1><p class="lede">{h(a["summary"])}</p><p class="lab-note">Educational deployment scenario; not a report of completed client work.</p><section class="lab-section"><h2>01 · Scenario</h2><p>{h(a["scenario"])}</p><h3>Objective</h3><p>{h(a["objective"])}</p></section><section class="lab-section"><h2>02 · Proposed solution &amp; architecture</h2>{diagram(a,icons)}{list_items(a["solution"])}</section><section class="lab-section"><h2>03 · Estimated impact</h2><p>{h(a["impact"])}</p>{capacity_helper(a)}{calculator(a)}<h3>Model assumptions</h3>{list_items(a["assumptions"])}</section><section class="lab-section"><h2>04 · Tradeoffs &amp; validation</h2>{list_items(a["tradeoffs"])}</section><section class="lab-section"><h2>05 · Further reading</h2>{src}</section><nav class="more"><a href="/architecture-lab/">← All reference designs</a><a href="/#architecture-lab">Portfolio</a></nav>'''
    return shell(a['title'],a['summary'],route(a),body,True)
def markdown(data):
    lines=['# Architecture Lab content inventory','','Educational reference designs with illustrative compute estimates; not actual deployments or realized savings. The editable compute models and source of truth are in lab-data.json. Generated by scripts/generate_architecture_lab.py.','','## Article inventory']
    for a in data:
        lines+=['',f'### [{a["title"]}]({route(a)})',f'{a["platform"]} · {a["level"]}',a['summary'],'','**Scenario:** '+a['scenario'],'','**Objective:** '+a['objective'],'','**Architecture stages:**']
        for i,stage in enumerate(a['architecture'],1):lines.append(f'{i}. '+' | '.join(n['name']+' — '+n['detail'] for n in stage))
        for k in ('solution','tradeoffs','assumptions'):
            lines+=['',f'**{k.title()}:**']+['- '+v for v in a[k]]
        lines+=['','**Estimated impact:** '+a['impact'],'','**Workload defaults:** '+', '.join(f'{k}: {v}' for k,v in a['inputs'].items())]
        for side in ('baseline','proposed'):
            lines+=['',f'**{side.title()}: {a[side]["label"]}**']+['- '+c['name']+': '+', '.join(f'{k}: {v}' for k,v in c.items() if k!='name') for c in a[side]['components']]
        lines+=['','**References:**']+['- ['+r['label']+']('+r['url']+')' for r in a['sources']]
    return '\n'.join(lines)+'\n'
def outputs(data):
    icons=json.loads((ROOT/'case-icons.json').read_text())
    icons['databricks']=json.loads((ROOT/'cert-icons.json').read_text())['databricks']
    return {ROOT/'LAB_CONTENT.md':markdown(data),ROOT/'architecture-lab/index.html':index(data),**{ROOT/route(a)/'index.html':article(a,icons) for a in data}}
if __name__=='__main__':
    data=validate(sources(),complete='--fixture' not in sys.argv)
    files=outputs(data)
    if '--fixture' not in sys.argv:update_home(data,check='--check' in sys.argv)
    if '--check' in sys.argv:
        assert all(p.exists() and p.read_text()==s for p,s in files.items()),'Architecture Lab static output drift'
        assert set((ROOT/'architecture-lab').glob('*/index.html'))==set(files)-{ROOT/'architecture-lab/index.html',ROOT/'LAB_CONTENT.md'},'Orphan lab article'
    else:
        for p,s in files.items():p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
    print(len(data),'Architecture Lab reference designs verified' if '--check' in sys.argv else 'generated')
