"""Exercise the static homepage through a loopback server."""
import os
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright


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
    check_periods(page.locator('#projects .project-card').evaluate_all("""
        cards => cards.map(card => Array.from(
            card.querySelectorAll('.project-period'), el => el.textContent.trim()))
    """))
    titles = page.locator('#projects .project-title').all_text_contents()
    periods = page.locator('#projects .project-period').all_text_contents()
    assert periods == (
        ['Dec 2026–Present'] * 5 + ['2025–Dec 2026', '2025', '2025']
        + ['2024–Present'] * 4 + ['2024', '2024', '2020–2024', '2019–2020',
                                  '2018–2019', '2017–2018', '2016–2017']
    )
    assert page.locator('.project-card:visible').evaluate_all("""cards => cards.every(card => {
        const date = card.querySelector('.project-period').getBoundingClientRect()
        const box = card.getBoundingClientRect()
        const title = card.querySelector('.project-title').getBoundingClientRect()
        return date.width > 0 && date.height > 0 && date.left >= box.left &&
            date.right <= box.right && (date.top >= title.bottom || date.left >= title.right)
    })""")
    links = page.locator('#projects .project-detail')
    assert links.count() == 19
    assert len(set(links.evaluate_all("els => els.map(e => e.getAttribute('href'))"))) == 19
    assert not page.locator('#projects a:not(.project-detail), #projects [src]').count()
    skills = page.locator('#skills .skill-item').all_text_contents()
    assert titles[:3] == ['AI-Assisted Project Operations Dashboard', 'Schedule Automation', 'Game Prototyping']
    assert len(titles) == len(set(titles)) == 19
    for title, detail in [
        ('AI-Assisted Project Operations Dashboard', 'save checkpoints locally'),
        ('Schedule Automation', '30 minutes'),
        ('Game Prototyping', 'versioned saves'),
        ('Health Record Dashboard', 'upcoming screenings'),
        ('Travel Track Import & Export', 'repeat GPX uploads'),
        ('Business Hours Scheduling', 'original time'),
    ]:
        card = page.locator('.project-card').filter(has_text=title)
        assert detail in card.locator('.project-desc').text_content()
    assert len(skills) == len(set(skills)) == 57
    assert {'PowerShell', 'Calendar Automation', 'Micro-batch Processing',
            'Pipeline Unit Testing', 'SharePoint', 'SQL', 'Codex', 'Claude (including Cowork)', 'ChatGPT'} <= set(skills)
    for selector in ['.project-card:visible', '.skill-item']:
        assert page.locator(selector).evaluate_all(
            'els => els.every(e => e.innerText.trim() && e.scrollWidth <= e.clientWidth + 1)')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not page.locator('button:not([aria-label]):empty, img:not([alt])').count()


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
            for section in ['projects', 'skills']:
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
                    backwards = False
                    buttons = page.locator('#work-pages button')
                    for number in [1, 2, 3, 4, 3, 2, 1]:
                        assert buttons.first.is_disabled() == (number == 1)
                        assert buttons.last.is_disabled() == (number == 4)
                        assert page.locator('#work-pages span').inner_text() == f'Page {number} of 4'
                        visible = page.locator('.project-card:visible .project-title')
                        assert visible.all_text_contents() == page.locator('.project-title').all_text_contents()[(number-1)*6:number*6]
                        check(page)
                        if number == 4:
                            backwards = True
                        if number == 1 and backwards:
                            break
                        (buttons.first if backwards else buttons.last).press('Enter')
                        assert page.locator('#work-title:focus').count()
            check(page)
            if os.getenv("AXE_JS"):
                page.add_script_tag(path=os.environ["AXE_JS"])
                issues = page.evaluate("""async () => (await axe.run('#projects, #skills'))
                    .violations.map(v => [v.id, v.nodes[0].target])""")
                assert not issues, issues
            print(width, theme, 'passed')
            page.locator('#themeToggle').press('Enter')
        page.evaluate("showWorkPage(4)")
        for size in [7, 6, 0]:
            page.evaluate("""size => {
                grid.replaceChildren(...Array.from(grid.children).slice(0, size))
                showWorkPage()
            }""", size)
            assert page.locator("#work-pages").is_hidden() == (size <= 6)
            assert page.locator(".project-card:visible").count() == min(size, 6)
            assert page.locator("#work-pages button").first.is_disabled()
        # Verify each separate case study by its real deep link; diagrams and text must load.
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        hrefs = page.locator('.project-detail').evaluate_all("els => els.map(e=>e.href)")
        full_titles = page.locator('.project-title').all_text_contents()
        for index, href in enumerate(hrefs):
            page.goto(href)
            page.wait_for_selector('#content')
            assert page.locator('h1').inner_text() == full_titles[index]
            assert page.locator('#problem').inner_text().strip()
            assert page.locator('#solution').inner_text().strip()
            assert page.locator('#scope').inner_text().strip()
            assert page.locator('#diagram .node').count() >= 3
            assert page.locator('#diagram .link').count() >= 2
            assert page.locator('.mobile-node:visible').count() >= 3 if width <= 600 else page.locator('#diagram').is_visible()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.locator('#back').get_attribute('href') == f'index.html?workPage={index//6+1}#projects'
        page.locator('#back').click()
        page.wait_for_url('**/index.html?workPage=4#projects')
        assert page.locator('#work-pages span').inner_text() == 'Page 4 of 4'
        page.goto(f'http://127.0.0.1:{server.server_port}/case-study.html?work=unknown')
        page.wait_for_function("document.querySelector('h1').textContent === 'Case study not found'")
        assert page.locator('#content').is_hidden()
        print(width, 'all 19 case-study links and back navigation passed')
        page.close()
    browser.close()
    server.shutdown()
