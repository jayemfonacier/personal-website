"""Exercise the static homepage through a loopback server."""
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright


def check(page):
    titles = page.locator('#projects .project-title').all_text_contents()
    assert page.locator('.project-card').filter(has_text='Marketing Automation').locator('.project-period').inner_text() == '2025–Dec 2026'
    assert not page.locator('#projects a, #projects [href], #projects [src]').count()
    skills = page.locator('#skills .skill-item').all_text_contents()
    assert titles[:2] == ['Schedule Automation', 'Game Prototyping']
    assert len(titles) == len(set(titles)) == 18
    for title, detail in [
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
                    for number in [1, 2, 3, 2, 1]:
                        assert buttons.first.is_disabled() == (number == 1)
                        assert buttons.last.is_disabled() == (number == 3)
                        assert page.locator('#work-pages span').inner_text() == f'Page {number} of 3'
                        visible = page.locator('.project-card:visible .project-title')
                        assert visible.all_text_contents() == page.locator('.project-title').all_text_contents()[(number-1)*6:number*6]
                        check(page)
                        if number == 3:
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
        page.evaluate("showWorkPage(3)")
        for size in [7, 6, 0]:
            page.evaluate("""size => {
                grid.replaceChildren(...Array.from(grid.children).slice(0, size))
                showWorkPage()
            }""", size)
            assert page.locator("#work-pages").is_hidden() == (size <= 6)
            assert page.locator(".project-card:visible").count() == min(size, 6)
            assert page.locator("#work-pages button").first.is_disabled()
        page.close()
    browser.close()
    server.shutdown()
