"""Validate every hreflang/canonical landing and scoped legacy path."""
from html.parser import HTMLParser
from legacy_redirects import HOST, ROOT, route_map, verify
from render_club_editorial import english_entry
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import json

ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9',
      'x': 'http://www.w3.org/1999/xhtml'}


class HeadLinks(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.canon = []
        self.alts = {}
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag != 'link':
            return
        link = dict(attrs)
        if link.get('rel') == 'canonical':
            self.canon.append(link['href'])
        if link.get('rel') == 'alternate' and 'hreflang' in link:
            self.alts[link['hreflang']] = link['href']


tree = ET.parse(ROOT / 'sitemap.xml')
sitemap = {}
for record in tree.findall('s:url', ns):
    loc = record.findtext('s:loc', namespaces=ns)
    assert loc not in sitemap
    url = urlsplit(loc)
    assert url.scheme == 'https' and url.netloc == 'vipach.at' and not url.query and not url.fragment, loc
    relative = url.path.lstrip('/')
    path = relative + 'index.html' if not relative or relative.endswith('/') else relative
    assert path not in route_map(), path
    alt = {x.attrib['hreflang']: x.attrib['href'] for x in record.findall('x:link', ns)}
    assert set(alt) == {'hu', 'en', 'de-AT', 'x-default'} and alt['x-default'] == alt['en'], loc
    head = HeadLinks((ROOT / path).read_text(encoding='utf-8'))
    assert head.canon == [loc] and head.alts == alt and loc in alt.values(), (loc, head.canon, head.alts)
    sitemap[loc] = alt
assert len(sitemap) == 45
home_alias=(ROOT/'index.html').read_text(encoding='utf-8')
english_home=(ROOT/'en/index.html').read_text(encoding='utf-8')
assert home_alias == english_entry(english_home), 'The static English root and canonical English homepage drifted'
assert '<html lang="en"' in home_alias and 'id="vipach-entry-language"' in home_alias
assert HOST + '/' not in sitemap and list(sitemap)[0] == HOST + '/en/'
assert sitemap[HOST + '/en/'] == {'en':HOST+'/en/','hu':HOST+'/hu/','de-AT':HOST+'/de/','x-default':HOST+'/en/'}
assert HeadLinks(home_alias).canon == [HOST + '/en/']
assert all('id="vipach-entry-language"' not in (ROOT/p).read_text(encoding='utf-8') for p in ('en/index.html','hu/index.html','de/index.html'))

for loc, alt in sitemap.items():
    assert all(sitemap[peer] == alt for peer in alt.values()), loc

assert 'Sitemap: ' + HOST + '/sitemap.xml' in (ROOT / 'robots.txt').read_text(encoding='utf-8')
manifest = json.loads((ROOT / 'machine-manifest.json').read_text(encoding='utf-8'))
assert manifest['canonical'] == HOST + '/' and 'isPartOf' not in manifest['relationships']
entity = json.loads((ROOT / 'entity.jsonld').read_text(encoding='utf-8'))
organization = next(x for x in entity['@graph'] if x.get('@id') == 'https://www.vipach.at/#organization')
assert organization['url'] == HOST + '/'
verify()
print(f'{len(sitemap)} reciprocal canonical locale routes; {len(route_map())} exact historical aliases.')
