#!/usr/bin/env python3
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BLOG = 'https://blog.banhalmi.art'
# Re-runnable final cutover normalizer; this file is the workflow trigger surface.

LEGACY_CARD = re.compile(r'\s*<div class="card">\s*<img[^>]*exhibit-femmefatale\.jpg[^>]*>.*?</div>\s*</div>', re.S)

for rel in ('build.py','tools/generate_i18n.py'):
    p = ROOT / rel
    s = p.read_text(encoding='utf-8')
    original = s

    # Blog stays external; no Wix-blog migration into VIPACH.
    s = s.replace('href="blog.html"', f'href="{BLOG}" target="_blank" rel="noopener"')
    s = s.replace('A korábbi Wix-blog 40 publikált bejegyzésének URL-megőrző migrációja külön tartalmi rétegben készül.', 'A VIPACH-hoz kapcsolódó cikkek és fotótörténeti írások a blog.banhalmi.art oldalon érhetők el.')
    s = s.replace('The legacy Wix blog contains 40 published articles whose original URLs are being preserved during the migration.', 'VIPACH-related articles and photography-history features are published at blog.banhalmi.art.')
    s = s.replace('Die 40 veröffentlichten Beiträge des bisherigen Wix-Blogs werden in einer eigenen Inhaltsschicht URL-treu migriert.', 'Artikel rund um VIPACH und Fotogeschichte erscheinen auf blog.banhalmi.art.')

    # The active multilingual generator had no news link at all; add the external blog explicitly.
    if rel == 'tools/generate_i18n.py' and BLOG not in s:
        anchor = '<a class="top-link" href="{local(\'bemutatkozas.html\')}">{c[\'about\']}</a>\n'
        news = anchor + '<a class="top-link" href="https://blog.banhalmi.art" target="_blank" rel="noopener">{\'Hírek / beszámolók\' if lang==\'hu\' else \'News\' if lang==\'en\' else \'Aktuelles\'}</a>\n'
        if anchor not in s:
            raise SystemExit('Active navigation anchor missing; refusing blind blog injection')
        s = s.replace(anchor, news, 1)

    # Remove only the legacy exhibition tuple; preserve the surrounding Python list closure.
    s = re.sub(r'\("Femme Fatale · Én a NŐ · Touch 2\.0",\s*"[^"]*"\)', '', s)

    # Main HU legacy content must also reflect the two-project archive.
    s = s.replace('<div class="stat"><h3>5+</h3><p>Kiállítás Bécsben</p></div>', '<div class="stat"><h3>2</h3><p>Dokumentált kiállítási projekt</p></div>')
    s = LEGACY_CARD.sub('', s)
    s = s.replace('href="eletemkepe.html"', 'href="/eletemkepe/"')
    s = s.replace('href="asilikeit.html"', 'href="/asilikeit/"')

    if s != original:
        p.write_text(s, encoding='utf-8')

for p in [*ROOT.glob('*.html'), *ROOT.glob('en/*.html'), *ROOT.glob('de/*.html')]:
    s = p.read_text(encoding='utf-8')
    original = s
    s = s.replace('href="blog.html"', f'href="{BLOG}" target="_blank" rel="noopener"')
    s = s.replace('href="eletemkepe.html"', 'href="/eletemkepe/"')
    s = s.replace('href="asilikeit.html"', 'href="/asilikeit/"')
    s = s.replace('<div class="stat"><h3>5+</h3><p>Kiállítás Bécsben</p></div>', '<div class="stat"><h3>2</h3><p>Dokumentált kiállítási projekt</p></div>')
    s = LEGACY_CARD.sub('', s)
    s = s.replace('A korábbi Wix-blog 40 publikált bejegyzésének URL-megőrző migrációja külön tartalmi rétegben készül.', 'A VIPACH-hoz kapcsolódó cikkek és fotótörténeti írások a blog.banhalmi.art oldalon érhetők el.')
    s = s.replace('The legacy Wix blog contains 40 published articles whose original URLs are being preserved during the migration.', 'VIPACH-related articles and photography-history features are published at blog.banhalmi.art.')
    s = s.replace('Die 40 veröffentlichten Beiträge des bisherigen Wix-Blogs werden in einer eigenen Inhaltsschicht URL-treu migriert.', 'Artikel rund um VIPACH und Fotogeschichte erscheinen auf blog.banhalmi.art.')
    if s != original:
        p.write_text(s, encoding='utf-8')

active = (ROOT/'tools/generate_i18n.py').read_text(encoding='utf-8')
for forbidden in ('href="blog.html"', '40 published articles', '40 publikált bejegyzés', 'Femme Fatale · Én a NŐ · Touch 2.0'):
    if forbidden in active:
        raise SystemExit(f'Active cutover content survived: {forbidden}')
if BLOG not in active:
    raise SystemExit('External blog destination missing from active generator')
print('VIPACH final cutover source normalization OK')
