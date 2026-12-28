from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text()
css=(root/'ambient-hex.css').read_text()
assert html.count('href="/ambient-hex.css?v=1"')==1
assert 'pointer-events:none' in css and 'z-index:-1' in css
assert len(re.findall(r'@keyframes hex-drift-',css))==2
for motion in re.findall(r'@keyframes.*?\n',css):
    assert all(k not in motion for k in ('opacity:','top:','left:','width:','background:','filter:'))
    assert 'translate3d' in motion and 'rotate' in motion
assert '@media(max-width:640px)' in css and '@media(prefers-reduced-motion:reduce)' in css
assert 'http' not in css.replace("http://www.w3.org/2000/svg","")
print('Two CSS-only hexagon layers, transform-only motion, static mobile/reduced-motion states verified')
