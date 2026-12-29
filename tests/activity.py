from pathlib import Path
from datetime import datetime,date,timedelta,timezone
import json
root=Path(__file__).resolve().parents[1]
d=json.loads((root/'activity.json').read_text())
assert set(d) in ({'as_of','start','end','scope','days'}, {'as_of','start','end','scope','days','effort'})
if 'effort' in d:
 e=d['effort']; assert set(e)=={'model','small','medium','large','very_large','excluded'} and e['model']=='first-parent-v1'
 assert all(type(e[k]) is int and e[k]>=0 for k in ('small','medium','large','very_large','excluded'))
 assert sum(e[k] for k in ('small','medium','large','very_large','excluded')) <= sum(day['count'] for day in d['days'][-30:])
start=date.fromisoformat(d['start']);end=date.fromisoformat(d['end'])
asof=datetime.fromisoformat(d['as_of'].replace('Z','+00:00'))
assert len(d['days'])==90 and end-start==timedelta(days=89) and asof.astimezone(timezone.utc).date()==end
assert d['scope']=='Selected personal projects; default-branch commits (including agent-assisted work).'
for i,day in enumerate(d['days']):
 assert set(day)=={'date','count'} and day['date']==(start+timedelta(days=i)).isoformat()
 assert type(day['count']) is int and day['count']>=0
html=(root/'index.html').read_text();assert 'id="github-activity"' in html and 'src="/activity.js?v=20261229-effort1"' in html
assert 'activity-range' not in html and 'Reporting period' not in html and 'id="activity-stale"' in html
assert 'Last 30 days' in html and '30-day contribution calendar' in html and 'gap:12px' in html
assert '#activity-loaded:not([hidden]){display:grid;grid-template-columns:minmax(0,1fr) minmax(0,340px)' in html
assert '@media(max-width:760px){#activity-loaded:not([hidden]){grid-template-columns:minmax(0,1fr);' in html
assert '<div class="activity-calendar">' in html and 'border-left:1px solid var(--border)' in html
assert 'Personal project commits' in html and 'activity-weeks' not in html and 'activity-refresh' not in html.split('id="github-activity"',1)[1].split('</section>',1)[0]
js=(root/'activity.js').read_text();assert "fetch('/activity.json'" in js and 'github.com' not in js and 'githubusercontent.com' not in js
assert 'DISPLAY_DAYS = 30' in js and 'days=data.days.slice(-DISPLAY_DAYS)' in js
print('Validated 90-day aggregate source, rolling 30-day display: '+str(sum(x['count'] for x in d['days'][-30:]))+' commits')

# Heatmap palettes preserve the five density levels in both themes.
from pathlib import Path
html=(Path(__file__).resolve().parents[1]/"index.html").read_text()
for color in ("#c6efdb","#7bd6b1","#159a71","#086b48","#204f3f","#2e8060","#34d399","#86efac"):
    assert color in html
