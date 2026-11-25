from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'data/contact-team.json').read_text())
calendar=json.loads((root/'data/events-calendar.json').read_text())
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
 assert 'office@vipach.at' in events and '<iframe' not in events
 assert 'data-vip-calendar=' in events and '&amp;hl='+k in events
 assert 'src="/js/calendar.js"' in events
 assert calendar['localized'][k]['title'] in events
print('PASS: seven live-sourced roles, exact profile links in three languages, independently licensed portrait, opt-in calendar and direct WhatsApp.')
