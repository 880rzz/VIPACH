from render_public_links import css_path
from render_club_editorial import file, href
from pathlib import Path
import re, json
from html import unescape
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'data/digital-gallery-vienna.json').read_text())
M={'hu':'fototortenelem','en':'photography-history','de':'fotogeschichte'}
B=json.loads((R/'data/club-editorial.json').read_text())
for l,t in D['localized'].items():
 p=R/(l if l!='hu' else '')
 s=(p/'digital-gallery-vienna.html').read_text()
 for name in ['index.html','digital-gallery-vienna.html','kapcsolat.html','events.html','fotoklub.html']:
  h=file(l,name).read_text()
  n=re.search(r'<nav\b[^>]*id="site-nav".*?</nav>',h,re.S)[0]
  assert B['blog'][l]['category'] in n and '/blog/categories/'+M[l] in n and 'digital-gallery-vienna.html' in n
 assert t['title'] in s and t['status'] in re.sub(r'</?strong>', '', s) and '/css/public-links.css' in s
 assert s.count('<h1>')==1
 assert 'href="mailto:office@vipach.at"' in s
 assert all(i['url'] in s for i in D['primarySources'].values())
 tihany = next(section for section in t['sections'] if section['id']=='tihany')
 visible = unescape(re.sub(r'<[^>]+>', '', s))
 assert all(paragraph in visible for paragraph in tihany['paragraphs'])
 assert [section['id'] for section in t['sections']] == ['vision', 'programme', 'magazine', 'tihany', 'invitation']
 for section in t['sections']:
  assert f'id="{section["id"]}"' in s and section['title'] in unescape(s)
  assert all(paragraph in visible for paragraph in section['paragraphs'])
 assert not re.search(r'\b(?:IBM|Samsung|ViewSonic|AmCham)\b', visible, re.I)
 assert s.count(t['description']) == 3
 visual = re.search(r'<figure class="vip-gallery-concept">.*?</figure>', s, re.S)
 assert visual and D['conceptImage']['path'] in visual[0]
 assert t['conceptImage']['alt'] in unescape(visual[0])
 assert t['conceptImage']['caption'] in unescape(visual[0])
 assert 'width="1440" height="810" loading="lazy"' in visual[0]
 assert all(term in visible for term in ('2021', '2027', 'Oravetz', 'Bittman'))
 assert not re.search(r'revenue[- ]share|case for decision|confirmed venue partner', s, flags=re.I)
 assert all(query not in s.lower() for query in ('decision case','executive proposal','no client venue yet'))
 assert 'vipach-entry-language' not in s
 print('PASS gallery '+l+' (only approved outward claims, localized navigation, genuine source links).')

# Event albums are an external link, not an embedded Flickr resource.
albums = 'https://www.flickr.com/photos/vipach/albums/'
album_labels = {"hu":"Eseményfotók","en":"Event photo albums","de":"Veranstaltungsfotos"}
album_pages = (
 'index.html', 'fotoklub.html', 'bemutatkozas.html', 'events.html',
 'kapcsolat.html', 'digital-gallery-vienna.html', 'photostudio.html',
 'magyar-fotografusok.html', 'media-megjelenesek.html',
 'impresszum.html', 'adatvedelem.html', 'ai-trust.html', '1956-a-jovo-szemevel.html',
)
for locale, label in album_labels.items():
 folder = R if locale == 'hu' else R / locale
 for page in album_pages:
  selected=file(locale,page)
  html = selected.read_text(encoding='utf-8')
  menus = re.findall(r'<nav\b[^>]*>.*?</nav>', html, re.S)
  nav = next((menu for menu in menus if 'id="site-nav"' in menu), next((menu for menu in menus if 'class="vip-nav-compact"' in menu), None))
  assert nav.count(f'href="{albums}"') == 1, (locale, page)
  album = re.search(rf'<a\b[^>]*href="{re.escape(albums)}"[^>]*>(.*?)</a>', nav, re.S)
  assert album and '<span class="vip-nav-name">'+label+'</span>' in album[1], (locale, page)
  depth = len(selected.relative_to(R).parts) - 1
  stylesheet = css_path(depth)
  assert html.count(f'href="{stylesheet}"') == 1 and html.count(f'href="{albums}"') == 1, (locale, page)
css = (R/'css/public-links.css').read_text(encoding='utf-8')
assert '--vip-external-arrow:url("data:image/svg+xml,' in css and 'mask:var(--vip-external-arrow)' in css
print('PASS Flickr event album navigation (39 localized menus; existing SVG arrow).')

from urllib.parse import urljoin, urlsplit
from render_club_editorial import menu_groups, replace_menu

subscriptions = {
 'hu': ('Programnaptár', 'Eseményfotók'),
 'en': ('Events calendar', 'Event photo albums'),
 'de': ('Veranstaltungskalender', 'Veranstaltungsfotos'),
}
for locale, groups in menu_groups.items():
 prefix = '' if locale == 'hu' else locale+'/'
 for page in album_pages:
  html = file(locale,page).read_text(encoding='utf-8')
  header = re.search(r'<header\b[^>]*>.*?</header>', html, re.S)[0]
  menu = next(n for n in re.findall(r'<nav\b[^>]*>.*?</nav>', header, re.S)
              if 'id="site-nav"' in n or 'class="vip-nav-compact"' in n)
  languages = re.search(r'<nav class="language-links vip-language-nav" aria-label="[^"]+">(.*?)</nav>', header, re.S)
  assert languages and header.count('vip-language-nav') == 1 and 'vip-language-nav' not in menu, (locale,page)
  assert 'id="site-nav"' in menu, (locale,page)
  if 'id="site-nav"' in menu:
   assert re.search(r'<div class="vip-masthead-tools"><nav.*?</nav><button class="menu-toggle"[^>]*aria-controls="site-nav"', header, re.S), (locale,page)
   assert 'main.js?v=vipach-masthead-archive-20261127' in html, (locale,page)
  else:
   assert re.search(r'<div class="vip-compact-masthead"><a\b.*?</a><nav class="language-links vip-language-nav"', header, re.S), (locale,page)
  switches = re.findall(r'<a href="([^"]+)" hreflang="([^"]+)" lang="([^"]+)" aria-label="([^"]+)"( aria-current="page")?>', languages[1])
  assert [(row[1],row[2],row[3]) for row in switches] == [ ('en','en','English'),('de-AT','de-AT','Deutsch'),('hu','hu','Magyar') ], (locale,page)
  assert [row[1] for row in switches if row[4]] == [{'en':'en','de':'de-AT','hu':'hu'}[locale]], (locale,page)
  for link, target, *_ in switches:
   site_path = page.removesuffix('index.html')
   dest = {'hu':'hu','en':'en','de-AT':'de'}[target]
   expected=href(dest,site_path)
   for site_base in ('https://vipach.at/', 'https://880rzz.github.io/VIPACH/'):
    assert urljoin(site_base+href(locale,site_path)[1:],link) == site_base+expected[1:], (locale,page,link,expected)
  details = re.findall(r'<details class="vip-nav-group" name="vipach-navigation">(.*?)</details>', menu, re.S)
  assert len(details) == 4 and menu.count('vip-nav-direct') == 3, (locale,page)
  direct_rows = re.findall(r'<a class="top-link vip-nav-direct vip-nav-row" href="([^"]+)"[^>]*><span class="vip-nav-bullet" aria-hidden="true">•</span>', menu)
  assert len(direct_rows) == 2 and direct_rows[0].startswith('https://exhibition.vipach.at/') and direct_rows[1].endswith('/kapcsolat.html'), (locale,page,direct_rows)
  assert sum('class="top-link vip-nav-summary vip-nav-row"' in group for group in details) == 4, (locale,page)
  assert 'vip-nav-row' not in menu.split('class="vip-nav-business"',1)[1], (locale,page)
  assert [len(re.findall('vip-nav-bullet', row)) for row in details] == [4,2,5,3]
  years = re.findall(r'<li class="vip-nav-year"><span aria-hidden="true">(’[0-9]{2})</span><span class="vishidden">([0-9]{4})</span><ul>(.*?)</ul></li>', details[2], re.S)
  assert [(short,full) for short,full,_ in years] == [('’27','2027'),('’26','2026'),('’25','2025')], (locale,page,years)
  for (_,_,contents), expected_links in zip(years,(('digital-gallery-vienna.html',),('1956-a-jovo-szemevel.html','mailchi.mp/viennafamilynetwork.com'),('magyariskola.at/tamogatoink','magyariskola.at/zongora-projekt')),strict=True):
   assert contents.count('class="vip-nav-sub-link"')==len(expected_links)
   assert all(target in contents for target in expected_links), (locale,page,expected_links)
  assert {'hu':'tervezett','en':'planned','de':'geplant'}[locale] in years[0][2]
  for heading, row in zip(groups, details):
   assert 'aria-hidden="true">+</span>' in row and '<span class="vip-nav-name">'+heading+'</span>' in row
   assert 'open>' not in row and 'aria-hidden="true">•</span>' in row
  assert all('>'+label+'</span>' in details[1] for label in subscriptions[locale])
  assert menu.count('vip-nav-description') == 21 and menu.count('vip-nav-business-label') == 1
  assert all(('magyariskola.at/' in tag or 'mailchi.mp/viennafamilynetwork.com/' in tag) for tag in re.findall(r'<a [^>]*hreflang=[^>]*>',menu))
  assert sum(row.count(f'href="https://photostudio.vipach.at/?lang={locale}"') for row in details[:1]) == 1, (locale,page)
  assert replace_menu(html,locale,page) == html
  for link in re.findall(r'href="([^"]+)"',menu):
   if link.startswith('https://'):continue
   for base in ('https://vipach.at/', 'https://880rzz.github.io/VIPACH/'):
    target = urljoin(base+href(locale,page.removesuffix('index.html'))[1:], link)
    assert target.startswith(base), (locale,page,link)
    relative = urlsplit(target.removeprefix(base)).path
    assert (R/(relative+'index.html' if not relative or relative.endswith('/') else relative)).is_file(), (locale,page,link)
print('PASS 39 independent localized masthead switchers, preserving exact destination and host; four dropdowns and direct exhibition links.')
