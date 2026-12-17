from render_public_links import css_path
from pathlib import Path
import json,re
from urllib.parse import urljoin
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'data/contact-team.json').read_text())
calendar=json.loads((root/'data/events-calendar.json').read_text())
contact_config=json.loads((root/'data/community-contact.json').read_text())
for k in ('en','de','hu'):
 d=root/(k if k!='hu' else '')
 home=(root/k/'index.html').read_text()
 contact=(d/'kapcsolat.html').read_text()
 events=(d/'events.html').read_text()
 for s in home,contact,events:
  assert s.count('class="vipach-wa"')==1
  assert 'href="https://wa.me/4367761655592"' in s
  css = css_path(int(k != 'hu' or s == home))
  assert s.count(f'href="{css}"') == 1
  assert '/events.html"' in s
  assert s.count('id="vip-privacy-panel"')==1 and s.count('data-consent-open')==0
  assert 'data-consent-all="allow"' in s and 'data-consent-all="reject"' in s
  assert 'name="youtube"' in s and 'name="calendar"' in s
  assert s.index('club-consent.js?v=20261209-consent-policy')<s.index('</head>')
 assert contact.count('class="club-card contact-team-person"')==6
 assert contact.count('class="team-portrait"')==6
 assert 'club.css?v=contact-portrait-full-20261127-paper-masthead' in contact
 assert '.team-portrait img{width:100%}' in (root/'css/club.css').read_text()
 assert 'mariann-kobzi' not in contact
 prefix='' if k=='en' else k+'/'
 for p in data['people']:
  url='https://exhibition.vipach.at/'+prefix+p['exhibition']+'/#'+p['anchor']
  assert url in contact
  for entry in p.get('additionalExhibitions',[]):
   assert 'https://exhibition.vipach.at/'+prefix+entry['show']+'/#'+entry['anchor'] in contact
  card=re.search(r'<article class="club-card contact-team-person" id="team-'+re.escape(p['id'])+r'">(.*?)</article>',contact,re.S)[1]
  assert re.search(r'</h3>\s*<figure class="team-portrait"><img\b[^>]*>',card)
  assert card.index('</figure>') < card.index('<p>')
  if p.get('portrait'):
   assert p['portrait']['path'] in card and 'CC BY-SA 4.0' in card
  else:
   assert p['exhibitionPortrait']['displayUrl'] in card and 'referrerpolicy="no-referrer"' in card
 assert data['people'][0]['primary'][k] in contact
 assert 'vipach@ukkv.at' in events and events.count('<iframe')==1
 assert '<div id="vip-calendar-panel" class="google-calendar-responsive"></div>' in events
 assert re.search(r'<template><iframe\b(?:(?!\bsrc=)[^>])*referrerpolicy="no-referrer"></iframe></template>', events)
 assert 'data-vip-calendar=' in events and '&amp;hl='+k in events and '&amp;mode=AGENDA' in events
 assert re.search(r'<script src="(?:\./|\.\./)js/calendar\.js\?v=consent-20261128" defer>',events)
 assert re.search(r'<script src="(?:\./|\.\./)js/community-contact\.js\?v=ukkv-20261217-mail" defer>',contact)
 assert events.index('class="btn btn-solid" data-calendar-toggle') < events.index('class="btn btn-outline vip-event-signup"')
 assert events.count('href="#calendar"')==1 and 'id="calendar"' in events
 assert 'class="vip-calendar-actions"' in events
 assert calendar['localized'][k]['privacyLink'] in events
 hero=contact.split('<section class="hero club-hero">',1)[1].split('</section>',1)[0]
 assert hero.count('href="#inquiry"')==1 and 'mailto:' not in hero
 assert 'id="contact-channels"' in contact
 privacy=(d/'adatvedelem.html').read_text()
 assert 'static.wixstatic.com' in privacy
 assert 'adatvedelem.html#google-calendar' in events
 assert privacy.count('id="google-calendar"') == 1
 assert privacy.count('id="youtube-video"') == 1
 assert privacy.count('id="optional-content"') == 1
 assert 'https://policies.google.com/privacy?hl='+k in privacy
 assert 'js/home-video-whatsapp.js?v=video-consent-20261128' in home
 assert 'home-video-whatsapp.js' not in contact and 'home-video-whatsapp.js' not in events
 cta = re.search(r'<a class="btn btn-outline vip-event-signup" href="([^"]+)"',events)[1]
 suffix='' if k=='hu' else k+'/'
 for base in ('https://vipach.at/','https://880rzz.github.io/VIPACH/'):
  assert urljoin(base+suffix+'events.html',cta) == base+suffix+'kapcsolat.html?topic=event#inquiry'
 assert 'magyariskola.at/event-details/' not in events
 assert 'id="inquiry"' in contact and 'data-event-context hidden' in contact and 'data-contact-fallback' in contact
 assert data['people'][0]['primary'][k] in contact
 assert ('data-release="yes"' in contact) == contact_config['enabled']
 assert 'data-contact-context="vipach-community-contact-v1"' in contact
 assert calendar['localized'][k]['title'] in events
 if contact_config.get('mode') == 'mailto':
  assert not contact_config['enabled'] and not contact_config['endpoint']
  assert 'data-vipach-contact=""' in contact
  assert 'data-contact-mode="mailto"' in contact
  assert 'href="mailto:vipach@ukkv.at"' in contact
  assert 'data-contact-subject=' in contact
  for policy in (privacy, (d/'impresszum.html').read_text()):
   assert 'Bánhalmi Norbert' in policy and 'Hierholcz Anna' in policy
   assert '079797621' not in policy and 'office@vipach.at' not in policy
print('PASS: six live-sourced roles, exact profile links and portraits in three languages, opt-in calendar and direct WhatsApp.')

calendar_css=(root/'css/spontan-editorial.css').read_text()
assert 'aspect-ratio:4 / 3' in calendar_css and 'aspect-ratio:10 / 13' in calendar_css

# Every public page using this consent panel keeps the three documents and the
# preferences trigger inside the privacy policy, where it stays available.
for page in root.rglob('*.html'):
    if not any(sub in page.parts for sub in ('private-build', 'public-dist', '.git')):
        markup = page.read_text()
        if 'id="vip-privacy-panel"' not in markup:
            continue
        footer = re.search(r'<footer\b[^>]*>.*?</footer>', markup, re.S)
        assert footer, page
        legal = re.search(r'<nav class="vip-footer-legal"[^>]*>.*?</nav>', footer[0], re.S)
        assert legal, page
        assert legal[0].count('data-consent-open') == 0, page
        assert markup.count('data-consent-open') == (1 if page.name=='adatvedelem.html' else 0), page
        if page.name=='adatvedelem.html':
            optional = re.search(r'<section id="optional-content">.*?</section>',markup,re.S)
            assert optional and 'data-consent-open' in optional[0], page
        paths = re.findall(r'<a href="([^"]+)"', legal[0])
        assert [p.rsplit('/', 1)[-1] for p in paths] == ['adatvedelem.html', 'impresszum.html', 'ai-trust.html'], page
        assert all((page.parent / p).is_file() for p in paths), page
        assert 'id="vip-privacy-panel"' not in footer[0], page
print('PASS: localized legal footer and accessible consent trigger on the privacy policies.')
