from pathlib import Path
from datetime import datetime,date,timedelta,timezone
import json
root=Path(__file__).resolve().parents[1]
d=json.loads((root/'activity.json').read_text())
assert set(d)=={'as_of','start','end','scope','days'}
start=date.fromisoformat(d['start']);end=date.fromisoformat(d['end'])
asof=datetime.fromisoformat(d['as_of'].replace('Z','+00:00'))
assert len(d['days'])==90 and end-start==timedelta(days=89) and asof.astimezone(timezone.utc).date()==end
assert d['scope']=='Selected personal projects; default-branch commits (including agent-assisted work).'
for i,day in enumerate(d['days']):
 assert set(day)=={'date','count'} and day['date']==(start+timedelta(days=i)).isoformat()
 assert type(day['count']) is int and day['count']>=0
html=(root/'index.html').read_text();assert 'id="github-activity"' in html and 'src="/activity.js?v=20261228-2"' in html
assert 'Personal project commits' in html and 'activity-weeks' not in html and 'activity-refresh' not in html.split('id="github-activity"',1)[1].split('</section>',1)[0]
js=(root/'activity.js').read_text();assert "fetch('/activity.json'" in js and 'github.com' not in js and 'githubusercontent.com' not in js
print('90 consecutive days, aggregate-only schema, no private endpoints: '+str(sum(x['count'] for x in d['days']))+' commits')

# Heatmap palettes preserve the five density levels in both themes.
from pathlib import Path
html=(Path(__file__).resolve().parents[1]/"index.html").read_text()
for color in ("#c6efdb","#7bd6b1","#159a71","#086b48","#204f3f","#2e8060","#34d399","#86efac"):
    assert color in html
