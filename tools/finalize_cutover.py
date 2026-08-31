#!/usr/bin/env python3
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BLOG = 'https://blog.banhalmi.art'
# Re-runnable final cutover normalizer; this file is the workflow trigger surface.

# Durable source generators: remove legacy blog-migration wording and legacy exhibition references.
for rel in ('build.py','tools/generate_i18n.py'):
    p = ROOT / rel
    s = p.read_text(encoding='utf-8')
    original = s

    # Blog is intentionally external and not part of the VIPACH migration.
    s = s.replace('href="blog.html"', f'href="{BLOG}" target="_blank" rel="noopener"')
    s = s.replace('A korábbi Wix-blog 40 publikált bejegyzésének URL-megőrző migrációja külön tartalmi rétegben készül.', 'A VIPACH-hoz kapcsolódó cikkek és fotótörténeti írások a blog.banhalmi.art oldalon érhetők el.')
    s = s.replace('The legacy Wix blog contains 40 published articles whose original URLs are being preserved during the migration.', 'VIPACH-related articles and photography-history features are published at blog.banhalmi.art.')
    s = s.replace('Die 40 veröffentlichten Beiträge des bisherigen Wix-Blogs werden in einer eigenen Inhaltsschicht URL-treu migriert.', 'Artikel rund um VIPACH und Fotogeschichte erscheinen auf blog.banhalmi.art.')

    # Only the two explicitly retained exhibition projects remain public in the VIPACH archive.
    # Remove the whole source line regardless of quote/spacing representation.
    s = re.sub(r'^.*Femme Fatale · Én a NŐ · Touch 2\.0.*\n?', '', s, flags=re.M)

    # Main HU build legacy counters/cards.
    s = s.replace('<div class="stat"><h3>5+</h3><p>Kiállítás Bécsben</p></div>', '<div class="stat"><h3>2</h3><p>Dokumentált kiállítási projekt</p></div>')
    s = re.sub(r'\n\s*<div class="card">\s*<img src="\{IMG\}exhibit-femmefatale\.jpg".*?</div>\s*</div>', '', s, flags=re.S)
    s = s.replace('href="eletemkepe.html"', 'href="/eletemkepe/"')
    s = s.replace('href="asilikeit.html"', 'href="/asilikeit/"')

    if s != original:
        p.write_text(s, encoding='utf-8')

# Patch already-generated HTML surfaces as a final safety net.
for p in [*ROOT.glob('*.html'), *ROOT.glob('en/*.html'), *ROOT.glob('de/*.html')]:
    s = p.read_text(encoding='utf-8')
    original = s
    s = s.replace('href="blog.html"', f'href="{BLOG}" target="_blank" rel="noopener"')
    s = s.replace('href="eletemkepe.html"', 'href="/eletemkepe/"')
    s = s.replace('href="asilikeit.html"', 'href="/asilikeit/"')
    s = s.replace('A korábbi Wix-blog 40 publikált bejegyzésének URL-megőrző migrációja külön tartalmi rétegben készül.', 'A VIPACH-hoz kapcsolódó cikkek és fotótörténeti írások a blog.banhalmi.art oldalon érhetők el.')
    s = s.replace('The legacy Wix blog contains 40 published articles whose original URLs are being preserved during the migration.', 'VIPACH-related articles and photography-history features are published at blog.banhalmi.art.')
    s = s.replace('Die 40 veröffentlichten Beiträge des bisherigen Wix-Blogs werden in einer eigenen Inhaltsschicht URL-treu migriert.', 'Artikel rund um VIPACH und Fotogeschichte erscheinen auf blog.banhalmi.art.')
    if s != original:
        p.write_text(s, encoding='utf-8')

# Cutover safety checks.
combined = '\n'.join(p.read_text(encoding='utf-8') for p in [ROOT/'build.py', ROOT/'tools/generate_i18n.py'])
for forbidden in ('href="blog.html"', '40 published articles', '40 publikált bejegyzés', 'Femme Fatale · Én a NŐ · Touch 2.0'):
    if forbidden in combined:
        raise SystemExit(f'Legacy cutover content survived: {forbidden}')
if BLOG not in combined:
    raise SystemExit('External blog destination missing')
print('VIPACH final cutover source normalization OK')
