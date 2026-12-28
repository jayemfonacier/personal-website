"""Exercise the static homepage through a loopback server."""
import os
import json
import re
import sys
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread



# Static checks remain runnable on a machine without Chromium or Playwright.
def check_compact_static():
    html = Path(__file__).resolve().parent.parent.joinpath('index.html').read_text()
    assert html.index('<section id="hero"') < html.index('<section id="about"') < html.index('<section id="ai-workflow"') < html.index('<section id="projects"') < html.index('<section id="services"') < html.index('<section id="experience"') < html.index('<section id="skills"') < html.index('<section id="certifications"') < html.index('<section id="education"')
    personal=html.split('data-work-group="personal"',1)[1].split('id="work-pages"',1)[0]
    assert 'class="project-period"' not in personal
    for section, kind, noun, counts in [
        ('skills', 'skill', 'skills', [8, 7, 5, 14, 10, 6, 6, 16]),
        ('certifications', 'cert', 'certifications', [10, 11, 6]),
    ]:
        fragment = html.split(f'<section id="{section}"', 1)[1].split('</section>', 1)[0]
        groups = fragment.split(f'<div class="{kind}-group">')[1:]
        assert len(groups) == len(counts)
        for group, count in zip(groups, counts):
            preview, extras = group.split('<details class="compact-list">', 1)
            assert preview.count(f'class="{kind}-item"') == 3
            contents, after = extras.split('</details>', 1)
            assert not after.count(f'class="{kind}-item"')
            assert contents.count(f'class="{kind}-item"') == count - 3
            assert f'Show {count - 3} more {noun}' in contents
            assert f'Hide {count - 3} additional {noun}' in contents
        assert fragment.count(f'class="{kind}-item"') == sum(counts)

check_compact_static()
def check_cert_marks():
    import json, base64
    root = Path(__file__).resolve().parent.parent
    html = root.joinpath('index.html').read_text()
    logos = json.loads(root.joinpath('cert-icons.json').read_text())
    marks = re.findall(r'data-cert-icon="([^"]+)"', html)
    assert len(marks)==27 and set(marks)<=set(logos)
    assert b'#FF3621' in base64.b64decode(logos['databricks']['data'].split(',')[1])
    assert re.search(r'\.cert-icon-placeholder\{[^}]*background:transparent;', html)
check_cert_marks()
def check_workflow():
    root=Path(__file__).resolve().parent.parent
    html=root.joinpath('index.html').read_text()
    assert html.count('id="ai-workflow"')==1
    workflow=html.split('id="ai-workflow"',1)[1].split('</section>',1)[0]
    assert workflow.count('class="workflow-node')==8 and 'workflow-feedback' in workflow
    assert html.index('id="about"')<html.index('id="ai-workflow"')<html.index('id="projects"')<html.index('id="github-activity"')<html.index('id="services"')
    assert html.index('id="analytics-settings"')<html.index('</footer>') and html.index('id="analytics-settings"')>html.index('<footer>')
    pages=[root/'index.html',root/'case-study.html',root/'privacy/index.html',*root.glob('work/*/index.html')]
    assert all('href="/favicon.svg"' in p.read_text() for p in pages)
check_workflow()
if '--static-only' in sys.argv:
    print('Static disclosure markup passed: 72 skills, 27 certifications, 11 groups.')
    raise SystemExit(0)

from playwright.sync_api import sync_playwright

CASES=json.loads(Path(__file__).resolve().parent.parent.joinpath("case-data.json").read_text())
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def date_key(value, *, end=False):
    match = re.fullmatch(r"(?:([A-Z][a-z]{2}) )?([1-9][0-9]{3})", value)
    assert match, "Expected a year or month and year"
    month, year = match.groups()
    if month:
        assert month in MONTHS, "Unknown month"
        return int(year), MONTHS.index(month) + 1
    return int(year), 12 if end else 1


def check_periods(cards):
    for labels in cards:
        assert len(labels) == 1, "Each card needs exactly one period"
        start, separator, end = labels[0].partition("–")
        first = date_key(start)
        if separator and end != "Present":
            assert first <= date_key(end, end=True), "End precedes start"


def check(page):
    assert page.locator('#projects [data-work-group=personal] .project-period').count()==0
    check_periods(page.locator('#projects [data-work-group=professional]').evaluate_all("""
        cards => cards.map(card => Array.from(
            card.querySelectorAll('.project-period'), el => el.textContent.trim()))
    """))
    titles = page.locator('#projects .project-title').all_text_contents()
    periods = page.locator('#projects .project-period').all_text_contents()
    assert periods == (
        ['2025–Dec 2026', '2025', '2025']
        + ['2024–Present'] * 4 + ['2024', '2024', '2020–2024', '2019–2020',
                                  '2018–2019', '2017–2018', '2016–2017']
    )
    assert page.locator('.project-card[data-work-group=professional]:visible').evaluate_all("""cards => cards.every(card => {
        const date = card.querySelector('.project-period').getBoundingClientRect()
        const box = card.getBoundingClientRect()
        const title = card.querySelector('.project-title').getBoundingClientRect()
        return date.width > 0 && date.height > 0 && date.left >= box.left &&
            date.right <= box.right && (date.top >= title.bottom || date.left >= title.right)
    })""")
    links = page.locator('#projects .project-detail')
    assert links.count() == len(CASES)==20
    assert len(set(links.evaluate_all("els => els.map(e => e.getAttribute('href'))"))) == len(CASES)
    assert not page.locator('#projects a:not(.project-detail), #projects [src]').count()
    skills = page.locator('#skills .skill-item').all_text_contents()
    assert titles==[a['title'] for a in CASES]
    assert len(titles) == len(set(titles)) == 20
    for title, detail in [
        ('AI Workflow & Project Operations Hub', 'fictional data'),
        ('AI Development Automation', 'overlapping work'),
        ('Hachenverse — Action RPG', 'versioned saves'),
        ('Vitala — Personal Health OS', 'synthetic records'),
        ('Horizon — Personal Travel OS', 'GPX import'),
        ('My Schedule — Personal Timebox', 'calendar reminders'),
        ('Business Hours Scheduling', 'original time'),
    ]:
        card = page.locator('.project-card').filter(has_text=title)
        assert detail in card.locator('.project-desc').text_content()
    assert len(skills) == len(set(skills)) == 72
    assert {'Dot', 'Duet', 'Copilot', 'WorkGuru', 'Zoho CRM', 'Multi-Agent Orchestration', 'GitHub-based Agent Handoffs', 'Independent QA & Quality Gates', 'PowerShell', 'Calendar Automation', 'Micro-batch Processing',
            'Pipeline Unit Testing', 'SharePoint', 'SQL', 'Codex', 'Claude (including Cowork)', 'ChatGPT'} <= set(skills)
    for selector in ['.project-card:visible', '.skill-item:visible', '.cert-item:visible']:
        assert page.locator(selector).evaluate_all(
            'els => els.every(e => e.innerText.trim() && e.scrollWidth <= e.clientWidth + 1)')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not page.locator('button:not([aria-label]):empty, img:not([alt])').count()



def check_compact(page):
    for section, kind, counts in [('#skills', 'skill', [8, 7, 5, 14, 10, 6, 6, 16]),
                                  ('#certifications', 'cert', [10, 11, 6])]:
        groups = page.locator(f'{section} .{kind}-group')
        assert groups.count() == len(counts)
        for group, count in zip(groups.all(), counts):
            details = group.locator('details.compact-list')
            summary = details.locator('summary')
            assert details.count() == 1
            assert details.get_attribute('open') is None
            assert group.locator(f'.{kind}-item:visible').count() == 3
            assert group.locator(f'.{kind}-item').count() == count
            assert summary.locator('.compact-show').is_visible()
            assert not summary.locator('.compact-hide').is_visible()
            summary.press('Enter')
            assert details.get_attribute('open') is not None
            assert group.locator(f'.{kind}-item:visible').count() == count
            assert summary.locator('.compact-hide').is_visible()
            assert not summary.locator('.compact-show').is_visible()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            summary.press('Space')
            assert details.get_attribute('open') is None
            assert group.locator(f'.{kind}-item:visible').count() == 3
    assert page.locator('#skills .skill-item:visible').count() == 24
    assert page.locator('#certifications .cert-item:visible').count() == 9
    assert page.locator('#certifications [data-cert-icon]').count() == 27
    assert page.locator('#certifications').inner_text().find('Certified SAFe® Agilist') != -1

with ThreadingHTTPServer(('127.0.0.1', 0), SimpleHTTPRequestHandler) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    for width in [320, 390, 1440]:
        page = browser.new_page(viewport={'width': width, 'height': 800})
        page.route('https://**/*', lambda route: route.abort())
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        # Keep anchor navigation deterministic while checking card geometry.
        page.add_style_tag(content="html { scroll-behavior: auto !important }")
        for theme in ['light', 'dark']:
            assert page.locator('html').get_attribute('data-theme') == theme
            for section in ['projects', 'skills', 'certifications']:
                if page.locator('#mobileToggle').is_visible():
                    page.locator('#mobileToggle').press('Enter')
                page.locator(f'nav a[href="#{section}"]').press('Enter')
                page.wait_for_url('**/#' + section)

                page.wait_for_function("""id => {
                    const el = document.getElementById(id)
                    return el.getBoundingClientRect().top < innerHeight &&
                        el.getBoundingClientRect().top >= -2 && !el.querySelector('.reveal:not(.visible)')
                }""", arg=section, timeout=5000)
                if section == 'projects':
                    page.locator('[data-work-filter=professional]').click()
                    buttons = page.locator('#work-pages button')
                    professional=page.locator('[data-work-group=professional] .project-title').all_text_contents()
                    for number in [1, 2, 3]:
                        assert buttons.first.is_disabled() == (number == 1)
                        assert buttons.last.is_disabled() == (number == 3)
                        assert page.locator('#work-pages span').inner_text() == f'Page {number} of 3'
                        assert page.locator('.project-card:visible .project-title').all_text_contents()==professional[(number-1)*6:number*6]
                        check(page)
                        if number==3:
                            buttons.first.press('Enter')
                            assert page.locator('#work-pages span').inner_text()=='Page 2 of 3'
                            break
                        buttons.last.press('Enter')
                        assert page.locator('#work-title:focus').count()
                    page.locator('[data-work-filter=personal]').click()
                    assert page.locator('.project-card:visible').count()==6
                    assert page.locator('.project-card[data-work-group=personal]:visible').count()==6
                    assert page.locator('#work-pages').is_hidden()
                    page.locator('[data-work-filter=professional]').click()
                    assert page.locator('#work-pages span').inner_text()=='Page 1 of 3'
            check(page)
            check_compact(page)
            if os.getenv("AXE_JS"):
                page.add_script_tag(path=os.environ["AXE_JS"])
                issues = page.evaluate("""async () => (await axe.run('#projects, #skills, #certifications'))
                    .violations.map(v => [v.id, v.nodes[0].target])""")
                assert not issues, issues
            print(width, theme, 'passed')
            page.locator('#themeToggle').press('Enter')
        # Verify each separate case study by its real deep link; diagrams and text must load.
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        hrefs = page.locator('.project-detail').evaluate_all("els => els.map(e=>e.href)")
        full_titles = page.locator('.project-title').all_text_contents()
        for index, href in enumerate(hrefs):
            page.goto(href)
            page.wait_for_function("document.documentElement.dataset.diagramReady === 'true'")
            assert page.locator('h1').inner_text() == full_titles[index]
            assert page.locator('#problem').inner_text().strip()
            assert page.locator('#solution').inner_text().strip()
            assert page.locator('#scope').inner_text().strip()
            assert page.locator('#impact').inner_text().strip()
            assert page.locator('#impact-label').inner_text() in ('Demonstrated capability','Qualitative outcome')
            assert page.locator('#diagram .node').count() >= 3
            assert page.locator('#diagram .link').count() >= 2
            assert page.locator('#diagram image').count() >= page.locator('#diagram .node').count()
            assert page.locator('.mobile-node:visible').count() >= 3 if width <= 600 else page.locator('#diagram').is_visible()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            category=CASES[index]['category']; group_index=sum(x['category']==category for x in CASES[:index])
            assert page.locator('#back').get_attribute('href') == f'../../index.html?workGroup={category}&workPage={group_index//6+1}#projects'
        page.locator('#back').click()
        page.wait_for_url('**/index.html?workGroup=personal&workPage=1#projects')
        assert page.locator('[data-work-filter=personal]').get_attribute('aria-pressed')=='true'
        assert page.locator('.project-card[data-work-group=personal]:visible').count()==6
        page.goto(f'http://127.0.0.1:{server.server_port}/case-study.html?work=unknown')
        page.wait_for_function("document.querySelector('h1').textContent === 'Case study not found'")
        assert page.locator('main ul a').count() == 20
        for href in hrefs:
            slug=href.rstrip('/').rsplit('/',1)[-1]
            page.goto(f'http://127.0.0.1:{server.server_port}/case-study.html?work={slug}')
            page.wait_for_url('**/work/'+slug+'/')
        no_js=browser.new_page(java_script_enabled=False,viewport={'width':width,'height':800})
        for index,href in enumerate(hrefs):
            no_js.goto(href)
            assert no_js.locator('h1').inner_text() == full_titles[index]
            assert no_js.locator('#problem').inner_text().strip()
            assert no_js.locator('#solution').inner_text().strip()
            assert no_js.locator('#impact').inner_text().strip()
            assert no_js.locator('.fallback-stage:visible').count() >= 3
            assert not no_js.locator('#theme').is_visible()
        no_js.close()
        print(width, 'all 20 case-study links and back navigation passed')
        page.close()
    browser.close()
    server.shutdown()
