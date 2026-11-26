"""Localized homepage wayfinding and original line illustrations."""
from html import escape

COPY = {
 'hu': {
  'heading': 'Fedezd fel a VIPACH-ot',
  'how': 'Hogyan működik a klub?',
  'meet': 'A bécsi csapat általában csütörtökönként, 18:30 és 21:00 között találkozik. Budapesten külön programokat szervezünk. A következő találkozó helyét a városhoz tartozó WhatsApp-csoportban tesszük közzé.',
  'activities': 'Fotósétákon, workshopokon, múzeumlátogatásokon és közös képnézéseken tanulunk egymástól. A közös nyelvünk az angol. Telefonnal és fényképezőgéppel is jöhetsz, akár most kezdesz, akár régóta fotózol.',
  'labels': ('Világhírű magyar fotográfusok','Kiállításaink','Programjaink','Beszámolóink','Fotótörténelem','Kapcsolat'),
  'descriptions': ('Ismerd meg a magyar fotográfia úttörőit és mai alkotóit, valamint egy-egy meghatározó művüket.','A SPONTÁN, az Életem képe, az As I Like It Austria és a többi tárlatunk egy helyen.','Nézd meg a programnaptárt, és tudd meg, hogyan csatlakozhatsz Bécsben vagy Budapesten.','Fotóséták, workshopok és találkozások a VIPACH blogján.','Fotográfusok, képek és történetek, amelyek alakították a fotográfiát.','Írj nekünk, vagy ismerd meg a klubot működtető csapatot.'),
 },
 'en': {
  'heading': 'Explore VIPACH',
  'how': 'How the club works',
  'meet': 'The Vienna team usually meets on Thursdays from 6:30 to 9 pm. Our Budapest team runs its own programme. We share the next meeting place in each city’s WhatsApp group.',
  'activities': 'We learn from one another on photo walks, in workshops, on museum visits and by looking at pictures together. Our shared language is English. Bring a phone or a camera, whether you’re just starting out or have been taking pictures for years.',
  'labels': ('World-renowned Hungarian photographers','Our exhibitions','Our events','Stories from the club','Photography history','Contact'),
  'descriptions': ('Meet the pioneers and contemporary voices of Hungarian photography and discover a defining work by each.','Find SPONTANEOUS, The Image of My Life, As I Like It Austria and our other exhibitions in one place.','See what’s on and find out how to join us in Vienna or Budapest.','Photo walks, workshops and encounters from the VIPACH blog.','The photographers, images and stories that shaped photography.','Send us a message or meet the people who run the club.'),
 },
 'de': {
  'heading': 'VIPACH entdecken',
  'how': 'So funktioniert der Fotoclub',
  'meet': 'Das Wiener Team trifft sich in der Regel donnerstags von 18:30 bis 21:00 Uhr. Unser Budapester Team organisiert eigene Veranstaltungen. Den nächsten Treffpunkt geben wir in der WhatsApp-Gruppe der jeweiligen Stadt bekannt.',
  'activities': 'Bei Fotospaziergängen, Workshops, Museumsbesuchen und gemeinsamen Bildbesprechungen lernen wir voneinander. Unsere gemeinsame Sprache ist Englisch. Ob du mit dem Handy oder der Kamera fotografierst, gerade anfängst oder schon lange dabei bist: Du bist willkommen.',
  'labels': ('Weltberühmte ungarische Fotografinnen und Fotografen','Unsere Ausstellungen','Unsere Veranstaltungen','Berichte aus dem Club','Fotogeschichte','Kontakt'),
  'descriptions': ('Lerne Wegbereiter und zeitgenössische Stimmen der ungarischen Fotografie kennen und entdecke je ein prägendes Werk.','SPONTAN, Das Bild meines Lebens, As I Like It Austria und unsere weiteren Ausstellungen auf einen Blick.','Schau in den Kalender und erfahre, wie du in Wien oder Budapest mitmachen kannst.','Fotospaziergänge, Workshops und Begegnungen im VIPACH-Blog.','Menschen, Bilder und Geschichten, die die Fotografie geprägt haben.','Schreib uns oder lerne das Team hinter dem Club kennen.'),
 },
}

# Entire illustrations are original vectors; they neither copy nor load source photography.
DRAWINGS = {
 'photographers': '<path d="M37 47h24l8-10h22l8 10h24v39H37zM45 40h12M80 57a13 13 0 1 0 0 26 13 13 0 0 0 0-26zM109 56h5M26 36V25h11m86 0h11v11m0 52v11h-11m-86 0H26V88"/><path class="vip-tile-accent" d="M80 62a8 8 0 0 1 8 8m-61-5H16m128 0h-11"/>',
 'exhibitions': '<path d="M21 87h118M31 34h56v44H31zm8 7h40v29H39zm57 7h31v30H96zm5 5h21v20h-21"/><path class="vip-tile-accent" d="m41 66 11-12 8 7 8-9 9 10M59 25v5m48 7v5m0 21 4-4 5 6"/><circle cx="50" cy="48" r="2"/>',
 'events': '<rect x="33" y="30" width="76" height="57" rx="4"/><path d="M33 45h76M52 24v12m38-12v12M45 57h6m11 0h6m11 0h6M45 69h6m11 0h6m11 0h6M45 80h6m11 0h6"/><path class="vip-tile-accent" d="M104 60a14 14 0 1 0 0 28 14 14 0 0 0 0-28zm-5 14 4 4 7-9"/>',
 'stories': '<path d="M42 25h67v62H42zM34 34v61h66M52 35h30v23H52zm37 2h11m-11 7h11m-11 7h11M52 66h47m-47 7h47m-47 7h32"/><path class="vip-tile-accent" d="m54 55 8-8 5 5 5-6 8 9m29-34 7-5m1 16h9"/>',
 'history': '<path d="M80 88c-13-12-27-14-48-11V35c20-3 35 2 48 12 13-10 28-15 48-12v42c-21-3-35-1-48 11zm0-41v40M23 46v38c21-4 41 0 57 11 16-11 36-15 57-11V46M41 49c12 0 23 4 31 9m-31 0c12 0 23 4 31 9"/><path class="vip-tile-accent" d="M91 54c8-4 16-6 27-6m-27 13c8-4 16-6 27-6m-27 13c8-4 16-6 27-6"/>',
 'contact': '<path d="M29 50h72v37H29zm1 1 35 23 35-23M30 86l24-19m46 19L76 67M72 44V29a4 4 0 0 1 4-4h52a4 4 0 0 1 4 4v27a4 4 0 0 1-4 4h-10l-11 8v-8h-3"/><path class="vip-tile-accent" d="M85 39h33m-33 8h24"/>',
}
IDS = tuple(DRAWINGS)
ARROW = '<svg class="vip-tile-arrow" viewBox="0 0 20 20" width="20" height="20" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="%s"/></svg>'


def tile_grid(l, urls):
 copy = COPY[l]
 items = []
 for key, title, description, url in zip(IDS, copy['labels'], copy['descriptions'], urls, strict=True):
  external = url.startswith('https://')
  # Strip the directional cue from internal tiles; the entire framed tile is the action.
  arrow = ARROW % 'M5 15 15 5M7 5h8v8' if external else ''
  attrs = ' rel="noopener noreferrer"' if external else ''
  items.append(f'<li><a class="vip-home-tile" data-topic="{key}" href="{escape(url,quote=True)}"{attrs} aria-labelledby="tile-{key}" aria-describedby="tile-{key}-copy">'
               f'<svg class="vip-tile-art" viewBox="0 -24 160 160" width="160" height="160" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">{DRAWINGS[key]}</svg>'
               f'<h3 id="tile-{key}">{escape(title)}</h3><p id="tile-{key}-copy">{escape(description)}</p>{arrow}</a></li>')
 return f'<section class="vip-home-directory" id="explore" aria-labelledby="vip-directory-heading"><div class="wrap"><div class="section-head left"><h2 id="vip-directory-heading">{escape(copy["heading"])}</h2></div><ul class="vip-home-grid" role="list">{"".join(items)}</ul></div></section>'
