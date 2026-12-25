# Personal website

The site uses static HTML, CSS and JavaScript in index.html. No build is required.
Run `python -m http.server 8000 --bind 127.0.0.1` and open http://127.0.0.1:8000/.
Use Work Log and Skills in the navigation. Review the narrow menu and both themes.

Keep Work Log cards in display order. Use generic capabilities, confirmed periods
and non-sensitive outcomes. Review tags, icons, comments and attributes as well as
visible copy. Leave out identifying combinations of details and private links.
The grid shows six cards per page. After replacing the list, call
`showWorkPage()` to return to the first page.

## Checks

With Python Playwright and Chromium installed, run `python tests/site.py`.
Set CHROMIUM to use a local browser executable and AXE_JS to a local axe-core
script for the optional accessibility scan. External assets are blocked during tests.
Update expected content and page counts when adding projects.

GitHub Pages serves the site. Treat changes to main as a deployment.
