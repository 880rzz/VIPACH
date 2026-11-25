from pathlib import Path
import re, json
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'data/digital-gallery-vienna.json').read_text())
M={'hu':'fototortenelem','en':'photography-history','de':'fotogeschichte'}
B=json.loads((R/'data/club-editorial.json').read_text())
for l,t in D['localized'].items():
 p=R/(l if l!='hu' else '')
 s=(p/'digital-gallery-vienna.html').read_text()
 for name in ['index.html','digital-gallery-vienna.html','kapcsolat.html','events.html','fotoklub.html']:
  h=(p/name).read_text()
  n=re.search(r'<nav\b[^>]*id="site-nav".*?</nav>',h,re.S)[0]
  assert B['blog'][l]['category'] in n and '/blog/categories/'+M[l] in n and 'digital-gallery-vienna.html' in n
 assert t['title'] in s and t['status'] in s and '/css/public-links.css' in s
 assert s.count('<h1>')==1
 assert 'href="mailto:office@vipach.at"' in s
 assert all(i['url'] in s for i in D['primarySources'].values())
 assert all(query not in s.lower() for query in ('decision case','executive proposal','no client venue yet'))
 assert 'vipach-entry-language' not in s
 print('PASS gallery '+l+' (only approved outward claims, localized navigation, genuine source links).')

# Event albums are an external link, not an embedded Flickr resource.
albums = 'https://www.flickr.com/photos/vipach/albums/'
album_labels = {"hu":"Eseményfotók","en":"Event photo albums","de":"Veranstaltungsfotos"}
album_pages = (
 'index.html', 'fotoklub.html', 'bemutatkozas.html', 'events.html',
 'kapcsolat.html', 'digital-gallery-vienna.html', 'photostudio.html',
 'magyar-fotografusok.html', 'fotokiallitasok.html', 'media-megjelenesek.html',
 'impresszum.html', 'adatvedelem.html', 'ai-trust.html',
 'eletemkepe/index.html', 'asilikeit/index.html',
)
for locale, label in album_labels.items():
 folder = R if locale == 'hu' else R / locale
 for page in album_pages:
  html = (folder / page).read_text(encoding='utf-8')
  menus = re.findall(r'<nav\b[^>]*>.*?</nav>', html, re.S)
  nav = next((menu for menu in menus if 'id="site-nav"' in menu), menus[0])
  assert nav.count(f'href="{albums}"') == 1, (locale, page)
  assert re.search(rf'<a\b[^>]*href="{re.escape(albums)}"[^>]*>{re.escape(label)}</a>', nav), (locale, page)
  depth = len((folder / page).relative_to(R).parts) - 1
  stylesheet = ('../' * depth or './') + 'css/public-links.css'
  assert html.count(f'href="{stylesheet}"') == 1 and html.count(albums) == 1, (locale, page)
css = (R/'css/public-links.css').read_text(encoding='utf-8')
assert '--vip-external-arrow:url("data:image/svg+xml,' in css and 'mask:var(--vip-external-arrow)' in css
print('PASS Flickr event album navigation (45 localized menus; existing SVG arrow).')
