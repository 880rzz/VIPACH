from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import json,re,xml.etree.ElementTree as ET
from datetime import date
from zoneinfo import ZoneInfo
from heritage_exhibitions import AS_OF, SHOWS, status_at
from render_club_editorial import file
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'data/club-editorial.json').read_text())
H=json.loads((R/'data/hungarian-photographers.json').read_text())
class Page(HTMLParser):
 def __init__(self):
  super().__init__(); self.nav=False; self.links=[]; self.nav_languages=[]; self.als={}; self.h1=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='nav' and 'vip-language-nav' in a.get('class','').split():self.nav=True
  if tag=='h1':self.h1+=1
  if tag=='a' and 'href' in a:
   self.links.append(a['href'])
   if self.nav and a.get('hreflang'):self.nav_languages.append(a['hreflang'])
  if tag=='link' and a.get('hreflang'):self.als[a['hreflang']]=a['href']
 def handle_endtag(self,tag):
  if tag=='nav':self.nav=False

assert len(H['photographers'])==18
birth_order=lambda r:r.get('birthDate',r['dates'][:4])
assert all(re.fullmatch(r'\d{4}(?:-\d{2}-\d{2})?',birth_order(r)) and birth_order(r)[:4]==r['dates'][:4] for r in H['photographers'])
assert H['photographers']==sorted(H['photographers'],key=birth_order)
profiles=[r['id'] for r in H['photographers']]
assert len(set(profiles))==18
assert profiles.index('eva-besnyo') < profiles.index('lucien-herve')
assert date.fromisoformat(AS_OF)
assert len(SHOWS)==len({s['id'] for s in SHOWS})
for show in SHOWS:
 assert show['photographers'] and set(show['photographers'])<=set(profiles)
 assert show['venue'] and all(show['city'].get(l) for l in ['hu','en','de'])
 assert urlsplit(show['url']).scheme=='https' and urlsplit(show['url']).path not in ('','/')
 assert ZoneInfo(show['timezone'])
 if 'closes' in show:
  assert date.fromisoformat(show['opens'])<=date.fromisoformat(show['closes'])
  assert status_at(show,show['opens'])==status_at(show,show['closes'])=='current'
  assert status_at(show,'9998-01-01')=='expired'
 else:
  assert date.fromisoformat(show['reviewThrough'])>=date.fromisoformat(AS_OF)
  assert status_at(show,AS_OF) in ('announced','permanent')
  assert status_at(show,'9998-01-01')=='expired'
for r in H['photographers']:
 assert len(r['sources'])>=2 and all(r['description'].get(k) for k in ['en','de','hu'])
 assert all('wikipedia.org/wiki/' in u for u in r['wikipedia'].values())
for l in ['en','de','hu']:
 folder=R/('' if l=='hu' else l)
 for p in ['index.html','fotoklub.html','bemutatkozas.html','kapcsolat.html','events.html','magyar-fotografusok.html']:
  path=file(l,p); s=path.read_text(); a=Page(); a.feed(s)
  assert a.h1==1 and a.nav_languages==['en','de-AT','hu'],(l,p,a.h1,a.nav_languages)
  assert a.als['x-default']==a.als['en'],(l,p,a.als)
  assert '18:30–20:30' not in s,(l,p,'old hours')
  if p!='kapcsolat.html': assert '<form' not in s,(l,p,'unexpected form')
  if p in ('index.html','bemutatkozas.html'):
   origin=re.search(r'<div class="vip-institutional-origin">(.*?)</div>',s,re.S)[1]
   assert all(str(year) in origin for year in (1980,1987,2024,2027,40))
   assert 'https://www.kozpontiszovetseg.at/r%C3%B3lunk' in origin
   assert 'IBM' not in origin
  if p=='index.html':
   assert 'vip-founder-intro' in s and 'bemutatkozas.html#founder' in s
  if p=='bemutatkozas.html':
   founder=re.search(r'<section[^>]*id="founder".*?</section>',s,re.S)[0]
   assert all(x in founder for x in ('OM SYSTEM','https://www.milcclub.com/ambassadors','https://mfvsz.com/hu/tagsag/uj-tagok/825','2026'))

  for target in a.links:
   u=urlsplit(target)
   if u.scheme or not u.path:continue
   f=(R/u.path.lstrip('/')) if u.path.startswith('/') else (path.parent/u.path)
   assert ((f/'index.html') if f.is_dir() else f).exists(), (l,p,target)
  if p == 'fotoklub.html':
   assert set(D['channels'].values())<=set(a.links)
   assert '18:30' in s and '21:00' in s
   assert not any('magyariskola.at/event-details/' in link for link in a.links)
  if p == 'fotoklub.html':
   assert {b[-1] for b in D['blog'][l]['stories']}<=set(a.links)
  if p=='magyar-fotografusok.html':
   assert s.count('<h3>')==18
   title=D['localized'][l]['heritageTitle']
   assert f'<h1>{title}</h1>' in s and f'<title>{title} | VIPACH</title>' in s
   assert re.findall(r'<article class="club-card heritage-profile" id="([^"]+)">',s)==profiles
   assert 'class="heritage-frame"' not in s
   assert s.count('<div class="heritage-featured"><h4>')==18
   assert s.count('class="heritage-venues"')==18
   assert s.count('heritage-exhibitions.js')==1
   for profile,article in re.findall(r'<article class="club-card heritage-profile" id="([^"]+)">(.*?)</article>',s,re.S):
    actual=set(re.findall(r'data-exhibition="([^"]+)"',article))
    expected={show['id'] for show in SHOWS if profile in show['photographers'] and status_at(show,AS_OF)!='expired'}
    assert actual==expected,(l,profile,actual,expected)
    anchored=Page(); anchored.feed(article)
    assert all(show['url'] in anchored.links for show in SHOWS if show['id'] in actual)
    assert ('class="heritage-venue-empty" hidden' in article)==bool(expected)
   assert set(D['quoteSources'])<=set(a.links)
   for h in H['photographers']:assert {src['url'] for src in h['sources']}<=set(a.links)
  assert 'id="vipach-entry-language"' not in s
s=ET.parse(R/'sitemap.xml').getroot()
assert len(s)==42 and len({u[0].text for u in s})==42
print('PASS: localized club layout and schedule, two exact community channels, nine blog examples, 18 photographer cards, 42 sitemap pages.')
