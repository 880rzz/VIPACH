#!/usr/bin/env python3
"""Idempotent structural migration for the VIPACH Wix -> static cutover."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build.py"
text = BUILD.read_text(encoding="utf-8")
original = text


def replace_once(old: str, new: str, label: str):
    global text
    if new in text:
        return
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one source anchor, found {count}")
    text = text.replace(old, new, 1)


replace_once(
    '      <img src="{img}logo.png" alt="VIPACH logo">\n      V I P A C H',
    '      <span class="brand-mark" aria-hidden="true">V</span>\n      V I P A C H',
    "header logo",
)
replace_once(
    '<button class="menu-toggle" aria-label="Menü">&#9776;</button>',
    '<button class="menu-toggle" type="button" aria-label="Menü megnyitása" aria-expanded="false" aria-controls="site-nav">&#9776;</button>',
    "menu button",
)
replace_once(
    '<nav class="nav-links">',
    '<nav class="nav-links" id="site-nav" aria-label="Fő navigáció">',
    "nav landmark",
)
replace_once(
    '          <a href="bemutatkozas.html">Bemutatkozás</a>\n          <a href="fotokiallitasok.html">Kiállításaink</a>',
    '          <a href="bemutatkozas.html">Bemutatkozás</a>\n          <a href="blog.html">Hírek / beszámolók</a>\n          <a href="fotokiallitasok.html">Kiállításaink</a>',
    "news navigation",
)
replace_once(
    '      <a href="events.html" class="top-link {a_events}">Eseményeink</a>\n      <div class="has-sub">\n        <a href="#" class="top-link">Szolgáltatásaink ▾</a>',
    '''      <a href="events.html" class="top-link {a_events}">Eseményeink</a>
      <a href="fotoklub.html" class="top-link">Heti Fotóklub</a>
      <div class="has-sub">
        <button class="top-link" type="button" aria-expanded="false">Projektek 25/26 ▾</button>
        <div class="sub-menu">
          <a href="post/56-a-jovo-szemevel/">'56 a Jövő Szemével | 2026</a>
          <a href="eletemkepe.html">Életem képe | 2025</a>
          <a href="asilikeit.html">As I Like It Austria | 2025</a>
          <a href="https://www.magyariskola.at" target="_blank" rel="noopener">Iskolafelújítás | 2025</a>
          <a href="https://www.magyariskola.at" target="_blank" rel="noopener">Zongora kampány | 2025</a>
        </div>
      </div>
      <div class="has-sub">
        <button class="top-link" type="button" aria-expanded="false">Művészeti képzéseink ▾</button>
        <div class="sub-menu">
          <a href="https://www.magyariskola.at" target="_blank" rel="noopener">10–18 éveseknek</a>
          <a href="https://www.magyariskola.at" target="_blank" rel="noopener">Felnőtteknek</a>
        </div>
      </div>
      <div class="has-sub">
        <button class="top-link" type="button" aria-expanded="false">Közösségünk ▾</button>
        <div class="sub-menu">
          <a href="https://www.facebook.com/groups/vipach" target="_blank" rel="noopener">Nemzetközi Facebook csoport</a>
          <a href="https://chat.whatsapp.com/J5c9XmB0TF86ScXZJMOX2V" target="_blank" rel="noopener">Bécsi WhatsApp csoport</a>
        </div>
      </div>
      <div class="has-sub">
        <button class="top-link" type="button" aria-expanded="false">Szolgáltatásaink ▾</button>''',
    "expanded Wix navigation",
)
replace_once(
    '      <a href="kapcsolat.html" class="top-link {a_kapcsolat}">Kapcsolat</a>\n      <div class="nav-cta">',
    '''      <a href="kapcsolat.html" class="top-link {a_kapcsolat}">Kapcsolat</a>
      <div class="has-sub language-switcher">
        <button class="top-link" type="button" aria-expanded="false" aria-label="Nyelvválasztó">HU ▾</button>
        <div class="sub-menu">
          <a href="index.html" lang="hu" hreflang="hu">Magyar</a>
          <a href="en/" lang="en" hreflang="en">English</a>
          <a href="de/" lang="de" hreflang="de">Deutsch</a>
        </div>
      </div>
      <div class="nav-cta">''',
    "language switcher",
)
replace_once(
    '<body>\n"""',
    '<body>\n<a class="skip-link" href="#main">Ugrás a tartalomhoz</a>\n"""',
    "skip link",
)
replace_once(
    '        + nav(current)\n        + body\n        + FOOTER',
    '        + nav(current)\n        + \'<main id="main">\'\n        + body\n        + \'</main>\'\n        + FOOTER',
    "main landmark",
)

text = re.sub(r'\n\s*<div class="hero-bg" style="background-image:url\([^\n]+\"></div>', '', text)
text = re.sub(r'<img src="\{IMG\}([^\"]+)" alt="([^\"]+)">',
              r'<img src="{IMG}\1" alt="\2" loading="lazy" decoding="async">', text)

if text != original:
    BUILD.write_text(text, encoding="utf-8")

namespace = {"__name__": "__main__", "__file__": str(BUILD)}
exec(compile(BUILD.read_text(encoding="utf-8"), str(BUILD), "exec"), namespace)

html_files = sorted(ROOT.glob("*.html"))
if not html_files:
    raise SystemExit("No generated HTML files found")
for path in html_files:
    html = path.read_text(encoding="utf-8")
    required = ['id="main"', 'class="skip-link"', 'aria-controls="site-nav"']
    missing = [token for token in required if token not in html]
    if missing:
        raise SystemExit(f"{path.name}: missing {missing}")
    if 'class="hero-bg"' in html:
        raise SystemExit(f"{path.name}: heavy hero background survived migration")
    # favicon may intentionally use the legacy logo file; only reject it in page content.
    if '<img src="images/logo.png"' in html:
        raise SystemExit(f"{path.name}: heavyweight logo survived visible header/content")

print(f"Wix static structural migration OK: {len(html_files)} pages")
