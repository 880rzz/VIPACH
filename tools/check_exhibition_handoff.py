"""Regression: archives live only on the Exhibition domain, and every old URL forwards."""
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from legacy_redirects import ROOT, EXHIBITION_ARCHIVE, route_map, verify
from render_club_editorial import file, menu_pages, menu_exhibitions
import re

routes = route_map()
verify()
sitemap = ET.parse(ROOT / 'sitemap.xml')
locs = [n.text for n in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
for lang, archive in EXHIBITION_ARCHIVE.items():
    prefix = '' if lang == 'hu' else lang+'/'
    for name, target in {
        'fotokiallitasok': archive,
        'eletemkepe': archive.removesuffix('archive/')+'eletem-kepe/',
        'asilikeit': archive.removesuffix('archive/')+'as-i-like-it-austria/',
    }.items():
        for alias in (prefix+name+'.html',prefix+name+'/index.html'):
            assert routes[alias]==target, alias
            local = '/'+alias.removesuffix('index.html')
            assert not any(urlsplit(loc).path==local for loc in locs), alias
            html = (ROOT/alias).read_text()
            assert '<h1' not in html and 'vipach-works-gallery' not in html, alias
    for page in menu_pages:
        html = file(lang,page).read_text()
        header = re.search(r'<header\b.*?</header>',html,re.S)[0]
        assert 'aria-controls="site-nav"' in header and 'id="site-nav"' in header, (lang,page)
        assert header.count(f'href="{archive}"')==1, (lang,page)
        direct = re.search(r'<a class="top-link vip-nav-direct vip-nav-row" href="'+re.escape(archive)+r'"(?P<attrs>[^>]*)>(?P<body>.*?)</a>',header,re.S)
        assert direct and f'>{menu_exhibitions[lang]}</span>' in direct["body"], (lang,page)
        assert 'target=' not in direct["attrs"] and direct["body"].startswith('<span class="vip-nav-bullet" aria-hidden="true">•</span>'), (lang,page)
        assert all(archive not in group for group in re.findall(r'<details\b.*?</details>',header,re.S)), (lang,page)
        assert not re.search(r'href="[^"]*fotokiallitasok[.]html',html), (lang,page)
    home = file(lang,'index.html').read_text()
    assert re.search(r'class="vip-home-tile" [^>]*href="'+re.escape(archive)+r'"',home), lang
assert '<loc>https://vipach.at/fotokiallitasok' not in (ROOT/'sitemap.xml').read_text()
print('PASS: local exhibition mirrors removed, old routes forward to localized Exhibition and all club mastheads have a hamburger.')
