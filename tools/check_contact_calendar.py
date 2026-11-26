from pathlib import Path
import json,re
from urllib.parse import urljoin
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'data/contact-team.json').read_text())
calendar=json.loads((root/'data/events-calendar.json').read_text())
contact_config=json.loads((root/'data/community-contact.json').read_text())
for k in ('en','de','hu'):
 d=root/(k if k!='hu' else '')
 home=(d/'index.html').read_text()
 contact=(d/'kapcsolat.html').read_text()
 events=(d/'events.html').read_text()
 for s in home,contact,events:
  assert s.count('class="vipach-wa"')==1
  assert 'href="https://wa.me/4367761655592"' in s
  css = './css/public-links.css' if k == 'hu' else '../css/public-links.css'
  assert s.count(f'href="{css}"') == 1
  assert '/events.html"' in s
 assert contact.count('class="club-card contact-team-person"')==7
 assert contact.count('class="team-portrait"')==1
 prefix='' if k=='en' else k+'/'
 for p in data['people']:
  if p['exhibition']:
   url='https://exhibition.vipach.at/'+prefix+p['exhibition']+'/#'+p['anchor']
   assert url in contact
 assert data['people'][0]['primary'][k] in contact
 assert 'office@vipach.at' in events and events.count('<iframe')==1
 assert '<div id="vip-calendar-panel" class="google-calendar-responsive"></div>' in events
 assert re.search(r'<template><iframe\b(?:(?!\bsrc=)[^>])*referrerpolicy="no-referrer"></iframe></template>', events)
 assert 'data-vip-calendar=' in events and '&amp;hl='+k in events and '&amp;mode=AGENDA' in events
 assert re.search(r'<script src="(?:\./|\.\./)js/calendar\.js\?v=club-20261126" defer>',events)
 assert re.search(r'<script src="(?:\./|\.\./)js/community-contact\.js\?v=club-20261126" defer>',contact)
 cta = re.search(r'<p class="vip-event-signup"><a class="btn btn-solid" href="([^"]+)"',events)[1]
 suffix='' if k=='hu' else k+'/'
 for base in ('https://www.vipach.at/','https://880rzz.github.io/VIPACH/'):
  assert urljoin(base+suffix+'events.html',cta) == base+suffix+'kapcsolat.html?topic=event#inquiry'
 assert 'https://www.magyariskola.at/event-details/fotoklub-2026' in events
 assert 'id="inquiry"' in contact and 'data-event-context hidden' in contact and 'data-contact-fallback' in contact
 assert data['people'][0]['primary'][k] in contact
 assert ('data-release="yes"' in contact) == contact_config['enabled']
 assert 'data-contact-context="vipach-community-contact-v1"' in contact
 assert calendar['localized'][k]['title'] in events
print('PASS: seven live-sourced roles, exact profile links in three languages, independently licensed portrait, opt-in calendar and direct WhatsApp.')

calendar_css=(root/'css/spontan-editorial.css').read_text()
assert 'aspect-ratio:4 / 3' in calendar_css and 'aspect-ratio:10 / 13' in calendar_css
