#!/usr/bin/env python3
"""Check generated drafts for broken navigation and common reservation drift."""
from html.parser import HTMLParser
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.h1 = 0
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs: self.ids.append(attrs['id'])
        if tag == 'a': self.links.append(attrs.get('href', ''))
        if tag == 'h1': self.h1 += 1

base = (ROOT / 'index.html').read_text()
popup = base[base.index('    <div class="reservation-modal'):base.index('    <main id="content">')]
titles = set()
for n in range(1, 11):
    ident = f'{n:02}'
    folder = ROOT / 'dist' / ident
    source = (folder / 'index.html').read_text()
    page = Page(); page.feed(source)
    assert page.h1 == 1, f'{ident}: H1 count'
    assert len(page.ids) == len(set(page.ids)), f'{ident}: duplicate IDs'
    for link in page.links:
        if link.startswith('#'): assert link[1:] in page.ids, f'{ident}: broken anchor {link}'
    assert popup in source, f'{ident}: reservation changed'
    assert 'tel:16005184' in page.links and 'https://naver.me/5kPfqK7x' in page.links
    assert '<meta name="robots" content="noindex,follow"' in source, f'{ident}: draft exposed'
    assert 'X-Robots-Tag: noindex' in (folder / '_headers').read_text()
    assert '<loc>' not in (folder / 'sitemap.xml').read_text()
    for asset in ['styles.css','script.js','reservation-config.js','consent-policy.js']:
        assert (folder / asset).read_bytes() == (ROOT / asset).read_bytes(), f'{ident}: shared asset drift'
    config = json.loads((ROOT / 'projects' / ident / 'site.json').read_text())
    assert config['title'] not in titles, f'{ident}: duplicate title'
    titles.add(config['title'])
    assert '<i></i><i></i><i></i>' in source, f'{ident}: missing hamburger icon'
    print(f'{ident}: shared form / assets / navigation / draft indexing passed')

blocked = subprocess.run([sys.executable, str(ROOT / 'scripts/build_projects.py'), '--project', '01', '--production'], capture_output=True, text=True)
assert blocked.returncode != 0 and 'public_url' in blocked.stderr, 'Unset domain must block production'
print('Production without a real domain is blocked. No live booking was submitted.')
