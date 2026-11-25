#!/usr/bin/env python3
from pathlib import Path
from html import escape
from datetime import date
import json

ROOT = Path(__file__).resolve().parents[1]
PAYMENT = "https://www.magyariskola.at/event-details/fotoklub-2026"
BASE = "https://www.vipach.at"
BLOG_CATEGORY = {'hu': 'https://blog.banhalmi.art/blog/categories/vipach-fotografiai-kozosseg', 'en': 'https://blog.banhalmi.art/en/blog/categories/vipach-photography-community', 'de': 'https://blog.banhalmi.art/de/blog/categories/vipach-fotografie-community'}

PAGES = [
    ("index.html", "home"),
    ("bemutatkozas.html", "about"),
    ("fotokiallitasok.html", "exhibitions"),
    ("media-megjelenesek.html", "media"),
    ("photostudio.html", "photostudio"),
    ("events.html", "events"),
    ("fotoklub.html", "club"),
    ("ajanlatkeres.html", "photography"),
    ("galeria.html", "gallery"),
    ("csapatepites.html", "teambuilding"),
    ("kapcsolat.html", "contact"),
    ("impresszum.html", "legal"),
]

COMMON = {
"hu": {
  "lang":"hu", "label":"HU", "skip":"Ugrás a tartalomhoz", "menu":"Menü megnyitása",
  "about":"Rólunk", "events":"Események", "club":"Heti Fotóklub", "services":"Szolgáltatások", "contact":"Kapcsolat",
  "photography":"Fotózás", "gallery":"Eseményfotózás", "team":"Csapatépítés", "business":"VIPACH for Business",
  "cta":"Regisztráció / 15 € hozzájárulás", "footer":"Vienna Photo Art & Creative Hub — kreatív fotós közösség Bécsben, budapesti kapcsolódással.",
  "legal":"Impresszum · Adatvédelem · ÁSZF", "language":"Nyelv"
},
"en": {
  "lang":"en", "label":"EN", "skip":"Skip to content", "menu":"Open menu",
  "about":"About", "events":"Events", "club":"Weekly Photo Club", "services":"Services", "contact":"Contact",
  "photography":"Photography", "gallery":"Event photography", "team":"Team building", "business":"VIPACH for Business",
  "cta":"Register / €15 contribution", "footer":"Vienna Photo Art & Creative Hub — a creative photography community in Vienna with connections to Budapest.",
  "legal":"Legal notice · Privacy · Terms", "language":"Language"
},
"de": {
  "lang":"de-AT", "label":"DE", "skip":"Zum Inhalt springen", "menu":"Menü öffnen",
  "about":"Über uns", "events":"Veranstaltungen", "club":"Wöchentlicher Fotoclub", "services":"Leistungen", "contact":"Kontakt",
  "photography":"Fotografie", "gallery":"Eventfotografie", "team":"Teambuilding", "business":"VIPACH for Business",
  "cta":"Anmelden / 15 € Beitrag", "footer":"Vienna Photo Art & Creative Hub — eine kreative Fotografie-Community in Wien mit Verbindung nach Budapest.",
  "legal":"Impressum · Datenschutz · AGB", "language":"Sprache"
}}

CONTENT = {
"hu": {
"home": ("VIPACH | Vienna Photo Art & Creative Hub", "Hozd elő magadból a Művészt!", "A Bécsi Magyar Iskola Fotóklubjából kinőtt nemzetközi kreatív közösség Bécsben és Budapesten.", [
("Heti alkotói közösség", "Minden csütörtökön 18:30–20:30 között találkozunk Bécsben. A rendszeres Fotóklub 18+ résztvevőknek szól."),
("Művészet és tanulás", "A technika mellett a látásmódot, a fotótörténetet, a vizuális történetmesélést és az alkotói önismeretet fejlesztjük."),
("Közösségi érték", "A heti alkalmak 15 € hozzájárulásából a Bécsi Magyar Iskola fejlesztését támogatjuk.")]),
"about": ("A VIPACH története | Bécsi kreatív fotóközösség", "A VIPACH története", "2024 őszén a Bécsi Magyar Iskolában néhány szülő fotós közösségeként indultunk. A BMI Fotoklubból 2026-ra Vienna Photo Art & Creative Hub lett.", [
("Közösségből alkotóműhely", "A VIPACH célja, hogy a fotográfián keresztül közösséget, tudást és társadalmi értéket teremtsen."),
("Szakmai vezetés", "A közösség alapítója és vezetője Bánhalmi Norbert fotóművész; a fotótörténeti és művészettörténeti programokat Balogh Dávid művészettörténész-muzeológus támogatja."),
("Bécs és Budapest", "Ausztriai és magyarországi alkotókat, fotósokat, videósokat, vállalkozókat és érdeklődőket kapcsolunk össze.")]),
"exhibitions": ("Kiállításaink | VIPACH", "Kiállításaink", "Közösségi és kurált fotókiállítások Bécsben és nemzetközi partnereknél.", [
("Életem képe", "CITYgalleryVIENNA — közösségi kiállítás, 2025."),
("As I Like It Austria", "CITYgalleryVIENNA — osztrák-magyar vizuális párbeszéd, 2025."),
]),
"media": ("Sajtó és hírek | VIPACH", "VIPACH a médiában", "Sajtómegjelenések, beszámolók és a közösség fejlődését dokumentáló hírek.", [("Sajtókapcsolat", "Interjú- és sajtómegkeresések: office@vipach.at."), ("Hírek", "A VIPACH-hoz kapcsolódó cikkek és fotótörténeti írások a blog.banhalmi.art oldalon érhetők el.")]),
"photostudio": ("VIPACH PHOTOSTUDIO", "VIPACH PHOTOSTUDIO", "Díjmentes, böngészőben használható fotóretusáló és kreatív eszköz.", [("Nyitott kreatív eszköz", "A cél, hogy a minőségi képszerkesztés ne legyen anyagi akadály az alkotásban."), ("Használat", "A PHOTOSTUDIO a photostudio.vipach.at címen érhető el.")]),
"events": ("Események | VIPACH", "Események és programok", "Kiállítások, workshopok, fotótörténeti alkalmak és közösségi programok Bécsben és online.", [("Állandó program", "VIPACH Felnőtt Fotóklub — minden csütörtökön 18:30–20:30, az ausztriai munkaszüneti és iskolaszüneti napok kivételével."), ("Aktuális események", "A konkrét regisztrációs és fizetési lehetőségeket a Bécsi Magyar Iskola eseményoldalai kezelik.")]),
"club": ("VIPACH Felnőtt Fotóklub Bécs | Csütörtök 18:30", "Láss a Mesterek Szemével", "Állandó VIPACH Felnőtt Fotóklub Bécsben: minden csütörtökön 18:30–20:30, 18+ résztvevőknek.", []),
"photography": ("Fotós és videós ajánlatkérés | VIPACH", "Fotózás és videó", "Közel 50 fős szakmai hálózat Ausztriában és Magyarországon portré-, esemény-, brand-, esküvő- és egyéb fotós/videós feladatokra.", [("Személyre szabott párosítás", "Az igényhez illeszkedő szakembert választunk a közösségből."), ("Átlátható együttműködés", "A projekt kereteit, felhasználási jogait, határidőit és díjazását előre rögzítjük.")]),
"gallery": ("Eseményfotózás Bécsben | VIPACH", "Eseményfotózás", "Vállalati, kulturális és diplomáciai események vizuális dokumentációja Bécsben és Magyarországon.", [("Vizuális történetmesélés", "Nem pusztán dokumentálunk: következetes, elegáns vizuális narratívát készítünk."), ("Szakmai hálózat", "A projekt jellegéhez megfelelő fotóst vagy videóst delegálunk.")]),
"teambuilding": ("Kreatív céges csapatépítés | VIPACH", "Hozd elő magadból a Művészt", "Fotóalapú, művészeti szemléletű céges csapatépítés Bécsben és Budapesten.", [("Perspektívaváltás", "A kamera eszköz az empátia, a megfigyelés és a kreatív együttműködés fejlesztéséhez."), ("Közös kiállítás", "A program igény szerint közös alkotói folyamattal és céges kiállítással zárható.")]),
"contact": ("Kapcsolat | VIPACH", "Kapcsolat", "VIPACH — Vienna Photo Art & Creative Hub, Bécs.", [("Cím", "Schwedenplatz 2, 1010 Wien, Ausztria"), ("E-mail", "office@vipach.at"), ("Telefon", "+43 677 616 55592"), ("Alapító és vezető", "Bánhalmi Norbert")]),
"legal": ("Impresszum és adatvédelem | VIPACH", "Impresszum, adatvédelem és ÁSZF", "A VIPACH az Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetségének keretében működő szakmai közösség.", [("Fenntartó", "Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetsége · ZVR 079797621."), ("Adatvédelem", "A statikus oldal alapértelmezetten nem használ marketing- vagy analitikai sütit. Külső regisztráció esetén a céloldal adatvédelmi feltételei érvényesek."), ("Kapcsolat", "office@vipach.at")])
},
"en": {
"home": ("VIPACH | Vienna Photo Art & Creative Hub", "Bring out the Artist in You", "An international creative community that grew out of the Vienna Hungarian School Photo Club, connecting Vienna and Budapest.", [("A weekly creative community", "We meet every Thursday from 18:30 to 20:30 in Vienna. The regular Photo Club is open to adults aged 18+."), ("Art and learning", "Beyond technique, we develop visual perception, photographic history, storytelling and creative self-awareness."), ("Community value", "The €15 contribution for each weekly session supports the development of the Vienna Hungarian School.")]),
"about": ("About VIPACH | Vienna creative photography community", "The VIPACH story", "We began in autumn 2024 at the Vienna Hungarian School as a small photography group for parents. By 2026, the BMI Photo Club had evolved into the Vienna Photo Art & Creative Hub.", [("From community to creative hub", "VIPACH uses photography to create knowledge, relationships and social value."), ("Professional direction", "VIPACH was founded and is led by photographic artist Norbert Bánhalmi. Art historian and museologist Dávid Balogh supports the photography-history and art-history programme."), ("Vienna and Budapest", "We connect photographers, filmmakers, creators, entrepreneurs and curious people in Austria and Hungary.")]),
"exhibitions": ("Exhibitions | VIPACH", "Our exhibitions", "Community and curated photography exhibitions in Vienna and with international partners.", [("Életem képe — The Image of My Life", "CITYgalleryVIENNA — community exhibition, 2025."), ("As I Like It Austria", "CITYgalleryVIENNA — Austrian-Hungarian visual dialogue, 2025."), ]),
"media": ("Press and news | VIPACH", "VIPACH in the media", "Press coverage, reports and news documenting the development of the community.", [("Press contact", "For interviews and press enquiries: office@vipach.at."), ("News archive", "VIPACH-related articles and photography-history features are published at blog.banhalmi.art.")]),
"photostudio": ("VIPACH PHOTOSTUDIO", "VIPACH PHOTOSTUDIO", "A free browser-based photo-retouching and creative tool.", [("Open creative tool", "Our aim is to remove financial barriers to high-quality image editing."), ("Use it", "PHOTOSTUDIO is available at photostudio.vipach.at.")]),
"events": ("Events | VIPACH", "Events and programmes", "Exhibitions, workshops, photography-history sessions and community programmes in Vienna and online.", [("Permanent programme", "VIPACH Adult Photo Club — every Thursday, 18:30–20:30, except Austrian public holidays and school-holiday days."), ("Current registration", "Registration and payment for current programmes are handled on the Vienna Hungarian School event pages.")]),
"club": ("VIPACH Adult Photo Club Vienna | Thursdays 18:30", "See Through the Masters’ Eyes", "The permanent VIPACH Adult Photo Club in Vienna: every Thursday from 18:30 to 20:30 for participants aged 18+.", []),
"photography": ("Photography and video enquiries | VIPACH", "Photography and video", "A professional network of nearly 50 photographers and filmmakers in Austria and Hungary for portraits, events, branding, weddings and other assignments.", [("Matched to the brief", "We select a professional whose approach fits the assignment."), ("Clear framework", "Scope, usage rights, deadlines and fees are defined before production.")]),
"gallery": ("Event photography Vienna | VIPACH", "Event photography", "Visual coverage of corporate, cultural and diplomatic events in Vienna and Hungary.", [("Visual storytelling", "We do more than document an event: we create a coherent and elegant visual narrative."), ("Professional network", "We delegate the photographer or filmmaker best suited to the project.")]),
"teambuilding": ("Creative corporate team building | VIPACH", "Bring out the Artist in You", "Photography-based creative team building for companies in Vienna and Budapest.", [("Change of perspective", "The camera becomes a tool for empathy, observation and creative collaboration."), ("Shared exhibition", "The programme can culminate in a collective creative process and an exhibition at the company.")]),
"contact": ("Contact | VIPACH", "Contact", "VIPACH — Vienna Photo Art & Creative Hub, Vienna.", [("Address", "Schwedenplatz 2, 1010 Vienna, Austria"), ("Email", "office@vipach.at"), ("Phone", "+43 677 616 55592"), ("Founder and lead", "Norbert Bánhalmi")]),
"legal": ("Legal notice and privacy | VIPACH", "Legal notice, privacy and terms", "VIPACH is a professional community operating within the Central Association of Hungarian Associations and Organisations in Austria.", [("Supporting organisation", "Zentralverband der ungarischen Vereine und Organisationen in Österreich · ZVR 079797621."), ("Privacy", "The static site does not use marketing or analytics cookies by default. External registration pages are governed by the privacy terms of the destination service."), ("Contact", "office@vipach.at")])
},
"de": {
"home": ("VIPACH | Vienna Photo Art & Creative Hub", "Entdecke den Künstler in dir", "Eine internationale Kreativ-Community, entstanden aus dem Fotoclub der Wiener Ungarischen Schule, mit Verbindungen zwischen Wien und Budapest.", [("Wöchentliche Kreativ-Community", "Wir treffen uns jeden Donnerstag von 18:30 bis 20:30 Uhr in Wien. Der regelmäßige Fotoclub richtet sich an Erwachsene ab 18 Jahren."), ("Kunst und Lernen", "Neben Technik entwickeln wir fotografisches Sehen, Fotogeschichte, visuelles Storytelling und kreative Selbstwahrnehmung."), ("Wert für die Gemeinschaft", "Der Beitrag von 15 € pro wöchentlicher Teilnahme fließt in die Weiterentwicklung der Wiener Ungarischen Schule.")]),
"about": ("Über VIPACH | Kreative Fotografie-Community Wien", "Die Geschichte von VIPACH", "Im Herbst 2024 starteten wir an der Wiener Ungarischen Schule als kleine Fotogruppe für Eltern. Bis 2026 entwickelte sich der BMI Fotoclub zum Vienna Photo Art & Creative Hub.", [("Von der Community zum Creative Hub", "VIPACH schafft durch Fotografie Wissen, Begegnung und gesellschaftlichen Mehrwert."), ("Fachliche Leitung", "VIPACH wurde vom Fotokünstler Norbert Bánhalmi gegründet und wird von ihm geleitet. Der Kunsthistoriker und Museologe Dávid Balogh begleitet die foto- und kunsthistorischen Programme."), ("Wien und Budapest", "Wir vernetzen Fotograf:innen, Filmschaffende, Kreative, Unternehmer:innen und Interessierte in Österreich und Ungarn.")]),
"exhibitions": ("Ausstellungen | VIPACH", "Unsere Ausstellungen", "Gemeinschaftliche und kuratierte Fotoausstellungen in Wien und mit internationalen Partnern.", [("Életem képe — Das Bild meines Lebens", "CITYgalleryVIENNA — Gemeinschaftsausstellung, 2025."), ("As I Like It Austria", "CITYgalleryVIENNA — österreichisch-ungarischer visueller Dialog, 2025."), ]),
"media": ("Presse und News | VIPACH", "VIPACH in den Medien", "Presseberichte, Rückblicke und Nachrichten zur Entwicklung der Community.", [("Pressekontakt", "Interviews und Presseanfragen: office@vipach.at."), ("News-Archiv", "Der bisherige Wix-Blog umfasst 40 veröffentlichte Beiträge; die bestehenden URLs werden bei der Migration erhalten.")]),
"photostudio": ("VIPACH PHOTOSTUDIO", "VIPACH PHOTOSTUDIO", "Ein kostenloses, browserbasiertes Werkzeug für Fotoretusche und kreative Bildbearbeitung.", [("Offenes Kreativwerkzeug", "Hochwertige Bildbearbeitung soll keine finanzielle Hürde für Kreativität sein."), ("Nutzung", "PHOTOSTUDIO ist unter photostudio.vipach.at verfügbar.")]),
"events": ("Veranstaltungen | VIPACH", "Veranstaltungen und Programme", "Ausstellungen, Workshops, Fotogeschichte und Community-Programme in Wien und online.", [("Dauerprogramm", "VIPACH Erwachsenen-Fotoclub — jeden Donnerstag 18:30–20:30 Uhr, ausgenommen österreichische Feiertage und schulfreie Ferientage."), ("Aktuelle Anmeldung", "Anmeldung und Zahlung für aktuelle Programme erfolgen über die Veranstaltungsseiten der Wiener Ungarischen Schule.")]),
"club": ("VIPACH Erwachsenen-Fotoclub Wien | Donnerstag 18:30", "Mit den Augen der Meister sehen", "Der permanente VIPACH Erwachsenen-Fotoclub in Wien: jeden Donnerstag von 18:30 bis 20:30 Uhr für Teilnehmer:innen ab 18 Jahren.", []),
"photography": ("Foto- und Videoanfrage | VIPACH", "Fotografie und Video", "Ein professionelles Netzwerk von fast 50 Fotograf:innen und Filmschaffenden in Österreich und Ungarn für Porträt, Event, Branding, Hochzeit und weitere Produktionen.", [("Passend zum Briefing", "Wir wählen die Fachperson aus, deren Arbeitsweise zum Auftrag passt."), ("Klare Rahmenbedingungen", "Leistungsumfang, Nutzungsrechte, Fristen und Honorar werden vor der Produktion festgelegt.")]),
"gallery": ("Eventfotografie Wien | VIPACH", "Eventfotografie", "Visuelle Dokumentation von Corporate-, Kultur- und Diplomatieveranstaltungen in Wien und Ungarn.", [("Visuelles Storytelling", "Wir dokumentieren nicht nur, sondern entwickeln eine konsistente und elegante Bildgeschichte."), ("Professionelles Netzwerk", "Für jedes Projekt wählen wir passende Foto- oder Videoprofis aus.")]),
"teambuilding": ("Kreatives Firmen-Teambuilding | VIPACH", "Entdecke den Künstler in dir", "Fotobasiertes, kreatives Teambuilding für Unternehmen in Wien und Budapest.", [("Perspektivwechsel", "Die Kamera wird zum Werkzeug für Empathie, Beobachtung und kreative Zusammenarbeit."), ("Gemeinsame Ausstellung", "Das Programm kann mit einem gemeinsamen kreativen Prozess und einer Ausstellung im Unternehmen abgeschlossen werden.")]),
"contact": ("Kontakt | VIPACH", "Kontakt", "VIPACH — Vienna Photo Art & Creative Hub, Wien.", [("Adresse", "Schwedenplatz 2, 1010 Wien, Österreich"), ("E-Mail", "office@vipach.at"), ("Telefon", "+43 677 616 55592"), ("Gründer und Leitung", "Norbert Bánhalmi")]),
"legal": ("Impressum und Datenschutz | VIPACH", "Impressum, Datenschutz und AGB", "VIPACH ist eine Fach-Community im Rahmen des Zentralverbands der ungarischen Vereine und Organisationen in Österreich.", [("Trägerorganisation", "Zentralverband der ungarischen Vereine und Organisationen in Österreich · ZVR 079797621."), ("Datenschutz", "Die statische Website verwendet standardmäßig keine Marketing- oder Analytics-Cookies. Für externe Anmeldeseiten gelten die Datenschutzbestimmungen des jeweiligen Zielsystems."), ("Kontakt", "office@vipach.at")])
}}

CLUB = {
"hu": {
 "kicker":"Állandó program · 18+", "intro":"Kapcsolódj ki a hétköznapi rohanásból, szánj időt magadra, és tanulj történetet mesélni a fotográfia nagy mestereinek látásmódján keresztül — akár egyetlen okostelefonnal.",
 "when":"Minden csütörtökön 18:30–20:30", "exception":"Az ausztriai munkaszüneti napokon és iskolaszüneti napokon nincs klubtalálkozó.",
 "where":"Bécsi Magyar Iskola · Schwedenplatz 2, Top 9 · 1010 Wien", "age":"18+", "capacity":"Maximum 25 fő", "gear":"Bármilyen fényképezőgép vagy okostelefon", "leaders":"Bánhalmi Norbert fotóművész és Balogh Dávid művészettörténész, muzeológus",
 "contribution":"15 € / fő / alkalom hozzájárulás", "purpose":"A hozzájárulást a Bécsi Magyar Iskola fejlesztésére fordítjuk.",
 "why":"Nem hagyományos technikai tanfolyam. A cél a látásmód, a kreativitás, a vizuális történetmesélés és a közösségi alkotás fejlesztése.",
 "modules":["A fotográfia kezdetei — Daguerre és Talbot","Fotó és képzőművészet — az impresszionizmustól","Tájélmény és városi fotográfia","Piktorializmus és Alfred Stieglitz","Dokumentarista fotográfia és társadalmi történetmesélés","Stúdió-, világítástechnikai és gyakorlati modulok, vendégelőadók"],
 "pay":"Regisztráció és hozzájárulás befizetése"
},
"en": {
 "kicker":"Permanent programme · 18+", "intro":"Step away from the weekly rush, make time for yourself, and learn to tell stories through the vision of photography’s great masters — even with nothing more than a smartphone.",
 "when":"Every Thursday, 18:30–20:30", "exception":"There is no club meeting on Austrian public holidays or school-holiday days.",
 "where":"Vienna Hungarian School · Schwedenplatz 2, Top 9 · 1010 Vienna", "age":"18+", "capacity":"Maximum 25 participants", "gear":"Any camera or smartphone", "leaders":"Photographic artist Norbert Bánhalmi and art historian/museologist Dávid Balogh",
 "contribution":"€15 per person, per session contribution", "purpose":"The contribution is used to support the development of the Vienna Hungarian School.",
 "why":"This is not a conventional technical photography course. The focus is visual perception, creativity, visual storytelling and creating together as a community.",
 "modules":["The beginnings of photography — Daguerre and Talbot","Photography and fine art — from Impressionism onward","Landscape experience and urban photography","Pictorialism and Alfred Stieglitz","Documentary photography and social storytelling","Studio, lighting and practical modules, including guest speakers"],
 "pay":"Register and pay the contribution"
},
"de": {
 "kicker":"Dauerprogramm · 18+", "intro":"Raus aus dem Alltagsrhythmus, Zeit für dich selbst und lernen, Geschichten durch die Sichtweise der großen Meister der Fotografie zu erzählen — auch nur mit dem Smartphone.",
 "when":"Jeden Donnerstag, 18:30–20:30 Uhr", "exception":"An österreichischen Feiertagen und schulfreien Ferientagen findet kein Clubtreffen statt.",
 "where":"Wiener Ungarische Schule · Schwedenplatz 2, Top 9 · 1010 Wien", "age":"Ab 18 Jahren", "capacity":"Maximal 25 Teilnehmer:innen", "gear":"Jede Kamera oder ein Smartphone ist geeignet", "leaders":"Fotokünstler Norbert Bánhalmi und Kunsthistoriker/Museologe Dávid Balogh",
 "contribution":"15 € Beitrag pro Person und Termin", "purpose":"Der Beitrag wird für die Weiterentwicklung der Wiener Ungarischen Schule verwendet.",
 "why":"Kein klassischer Technikkurs. Im Mittelpunkt stehen fotografisches Sehen, Kreativität, visuelles Storytelling und gemeinsames künstlerisches Arbeiten.",
 "modules":["Die Anfänge der Fotografie — Daguerre und Talbot","Fotografie und bildende Kunst — ab dem Impressionismus","Landschaftserlebnis und urbane Fotografie","Piktorialismus und Alfred Stieglitz","Dokumentarfotografie und gesellschaftliches Storytelling","Studio-, Licht- und Praxismodule mit Gastvortragenden"],
 "pay":"Anmelden und Beitrag bezahlen"
}}


def prefix(lang): return "" if lang == "hu" else "../"
def page_url(lang, filename):
    if lang == "hu": return BASE + ("/" if filename == "index.html" else "/" + filename)
    return f"{BASE}/{lang}/" + ("" if filename == "index.html" else filename)

def alt_url(lang, filename): return page_url(lang, filename)

def nav(lang, filename):
    c=COMMON[lang]; p=prefix(lang)
    local=lambda f: f
    home = "/?lang=hu" if lang == "hu" else f"/{lang}/"
    links = [(l, alt_url(l,filename) + ('?lang=hu' if l=='hu' and filename=='index.html' else '')) for l in ('hu','en','de')]
    names = {'hu':'Magyar','en':'English','de':'Deutsch'}
    switches = ''.join(f'<a href="{url}" hreflang="{COMMON[l]["lang"]}" lang="{COMMON[l]["lang"]}">{names[l]}</a>' for l,url in links)
    menu_label = {'hu':'Fő navigáció','en':'Main navigation','de':'Hauptnavigation'}[lang]
    return f'''<header class="site-header"><div class="wrap nav-bar">
<a class="brand" href="{home}"><span class="brand-mark" aria-hidden="true">V</span>V I P A C H</a>
<button class="menu-toggle" type="button" aria-label="{c['menu']}" aria-expanded="false" aria-controls="site-nav">☰</button>
<nav class="nav-links" id="site-nav" aria-label="{menu_label}">
<a class="top-link" href="{local('bemutatkozas.html')}">{c['about']}</a>
<a class="top-link" href="{BLOG_CATEGORY[lang]}" target="_blank" rel="noopener">{'Hírek / beszámolók' if lang=='hu' else 'News' if lang=='en' else 'Aktuelles'}</a>
<a class="top-link" href="{local('events.html')}">{c['events']}</a>
<a class="top-link" href="{local('fotoklub.html')}">{c['club']}</a>
<div class="has-sub"><button class="top-link" type="button" aria-expanded="false">{c['services']} ▾</button><div class="sub-menu">
<a href="{local('ajanlatkeres.html')}">{c['photography']}</a><a href="{local('galeria.html')}">{c['gallery']}</a><a href="{local('csapatepites.html')}">{c['team']}</a><a href="https://business.vipach.at">{c['business']}</a></div></div>
<a class="top-link" href="{local('kapcsolat.html')}">{c['contact']}</a>
<div class="has-sub language-switcher"><button class="top-link" type="button" aria-expanded="false">{c['label']} ▾</button><div class="sub-menu">
{switches}</div></div>
</nav></div></header>'''

def footer(lang):
    c=COMMON[lang]; p=prefix(lang); legal = "impresszum.html"
    return f'''<footer class="site-footer"><div class="wrap"><div class="footer-grid"><div><h4>VIPACH</h4><p>{c['footer']}</p></div><div><h4>{c['contact']}</h4><p>Schwedenplatz 2, 1010 Wien</p><a href="mailto:office@vipach.at">office@vipach.at</a><a href="tel:+4367761655592">+43 677 616 55592</a></div><div><h4>{c['club']}</h4><a href="{PAYMENT}">{c['cta']}</a></div><div><h4>{c['legal'].split(' · ')[0]}</h4><a href="{legal}">{c['legal']}</a></div></div><div class="footer-bottom"><span>© 2026 VIPACH · ZVR 079797621</span><span>Vienna · Budapest</span></div></div></footer>'''

def schemas(lang, key, title, description):
    org={"@context":"https://schema.org","@type":"Organization","name":"VIPACH – Vienna Photo Art & Creative Hub","url":BASE,"email":"office@vipach.at","telephone":"+43 677 616 55592","address":{"@type":"PostalAddress","streetAddress":"Schwedenplatz 2","postalCode":"1010","addressLocality":"Wien","addressCountry":"AT"},"sameAs":["https://www.facebook.com/groups/vipach","https://www.linkedin.com/company/vipach","https://www.instagram.com/vipachaustria","https://www.youtube.com/@vipachaustria"]}
    data=[org]
    if key=="club":
        cl=CLUB[lang]
        data.append({"@context":"https://schema.org","@type":"Event","name":title,"description":description+" "+cl["exception"],"eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode","eventStatus":"https://schema.org/EventScheduled","location":{"@type":"Place","name":"Bécsi Magyar Iskola / Wiener Ungarische Schule","address":{"@type":"PostalAddress","streetAddress":"Schwedenplatz 2, Top 9","postalCode":"1010","addressLocality":"Wien","addressCountry":"AT"}},"organizer":{"@type":"Organization","name":"VIPACH – Vienna Photo Art & Creative Hub","url":BASE},"offers":{"@type":"Offer","price":"15","priceCurrency":"EUR","url":PAYMENT,"availability":"https://schema.org/InStock"},"eventSchedule":{"@type":"Schedule","repeatFrequency":"P1W","byDay":"https://schema.org/Thursday","startTime":"18:30","endTime":"20:30","scheduleTimezone":"Europe/Vienna"}})
    return '<script type="application/ld+json">'+json.dumps(data if len(data)>1 else data[0],ensure_ascii=False,separators=(',',':'))+'</script>'

def club_body(lang):
    cl=CLUB[lang]
    labels={"hu":["Mikor","Kivétel","Hol","Korosztály","Létszám","Eszköz","Vezetők","Hozzájárulás","Mire fordítjuk?","Mit tanulunk?"],"en":["When","Exception","Where","Age","Capacity","Equipment","Leaders","Contribution","What does it support?","What we explore"],"de":["Wann","Ausnahmen","Wo","Alter","Teilnehmerzahl","Ausrüstung","Leitung","Beitrag","Wofür wird er verwendet?","Inhalte"]}[lang]
    values=[cl["when"],cl["exception"],cl["where"],cl["age"],cl["capacity"],cl["gear"],cl["leaders"],cl["contribution"],cl["purpose"],cl["why"]]
    facts=''.join(f'<div class="person"><span class="role">{escape(k)}</span><span class="name">{escape(v)}</span></div>' for k,v in zip(labels,values))
    mods=''.join(f'<li>{escape(x)}</li>' for x in cl['modules'])
    return f'''<section class="hero"><div class="wrap hero-content"><span class="eyebrow">{cl['kicker']}</span><h1>{CONTENT[lang]['club'][1]}</h1><p class="lead">{cl['intro']}</p><div class="hero-actions"><a class="btn btn-solid" href="{PAYMENT}">{cl['pay']}</a></div></div></section>
<section><div class="wrap"><div class="people">{facts}</div></div></section>
<section class="section-alt"><div class="wrap prose"><h2>{labels[-1]}</h2><ul>{mods}</ul><p><strong>{escape(cl['contribution'])}.</strong> {escape(cl['purpose'])}</p><p><a class="btn btn-solid" href="{PAYMENT}">{cl['pay']}</a></p></div></section>'''

PHOTO_SPLITS = {
    "about": {
        "img": "photo-community-duo.jpg",
        "hu": ("Nem tanárok és diákok — alkotótársak",
               "A VIPACH-ot nem egy tanterv, hanem egymás iránti kíváncsiság tartja életben. "
               "Aki egyszer bejön csütörtökön, hamar rájön: itt mindenki tanít is, tanul is."),
        "en": ("Not teachers and students — fellow creators",
               "VIPACH is held together not by a curriculum but by curiosity about each other. "
               "Anyone who comes on a Thursday soon notices: everyone teaches and everyone learns."),
        "de": ("Nicht Lehrende und Lernende — Kreativpartner:innen",
               "VIPACH lebt nicht von einem Lehrplan, sondern von gegenseitiger Neugier. "
               "Wer donnerstags kommt, merkt schnell: Alle lehren und alle lernen."),
        "reverse": False,
    },
    "events": {
        "img": "photo-events-icerink.jpg",
        "hu": ("Bécs a mi kültéri műtermünk",
               "A klubtalálkozók mellett szezonális fotósétákat is szervezünk — "
               "a Rathausplatz korcsolyapályájától a Duna-parti őszi fényekig. "
               "A cél: együtt nézni ugyanarra a városra, és mindenki mást lásson meg benne."),
        "en": ("Vienna is our outdoor studio",
               "Alongside club sessions we organise seasonal photo walks — "
               "from the Rathausplatz ice rink to the autumn light along the Danube. "
               "The aim: to look at the same city together, and for everyone to see something different."),
        "de": ("Wien ist unser Freilichtatelier",
               "Neben den Clubtreffen organisieren wir saisonale Fotowalks — "
               "von der Eisbahn am Rathausplatz bis zum Herbstlicht an der Donau. "
               "Das Ziel: gemeinsam auf dieselbe Stadt blicken und Verschiedenes entdecken."),
        "reverse": False,
    },
    "gallery": {
        "img": "photo-gallery-opera.jpg",
        "hu": ("Egy este, egy történet",
               "Nem csupán dokumentáljuk az eseményeket — vizuális narratívákat alkotunk. "
               "Bécs legreprezentánsabb helyszínein, a legmagasabb diplomáciai és vállalati elvárásokra."),
        "en": ("One evening, one story",
               "We do not merely document events — we craft visual narratives. "
               "At Vienna's most prestigious venues, meeting the highest diplomatic and corporate standards."),
        "de": ("Ein Abend, eine Geschichte",
               "Wir dokumentieren nicht nur — wir entwickeln visuelle Narrative. "
               "An Wiens renommiertesten Locations, für höchste diplomatische und unternehmerische Ansprüche."),
        "reverse": True,
    },
    "photostudio": {
        "img": "photo-studio-interior.jpg",
        "hu": ("A stúdió ugyanúgy nyitott, mint a szoftver",
               "A PHOTOSTUDIO mögött nem egy elvont márka áll, hanem az a bécsi tér, "
               "ahol a klub valóban dolgozik — világítással, háttérrel, egymás mellett ülve a monitorok előtt."),
        "en": ("The studio is as open as the software",
               "Behind PHOTOSTUDIO there is no abstract brand — just the Vienna space "
               "where the club actually works: with lights, backdrops, side by side at the monitors."),
        "de": ("Das Studio ist so offen wie die Software",
               "Hinter PHOTOSTUDIO steckt keine abstrakte Marke — "
               "sondern der Wiener Raum, in dem der Club tatsächlich arbeitet: "
               "mit Licht, Hintergründen und Seite an Seite vor den Monitoren."),
        "reverse": False,
    },
    "teambuilding": {
        "img": "photo-exhibit-framed.jpg",
        "hu": ("A telefonos fotóból kiállítási tárgy lesz",
               "Egy hónappal a program után a csapat saját képei kerülnek fel a falra — "
               "habkartonra nyomtatva. A legtöbb résztvevő ekkor szembesül először azzal, "
               "hogy amit ő látott, azt más is látni akarja."),
        "en": ("A phone photo becomes an exhibition piece",
               "A month after the programme the team's own images go on the wall — "
               "printed on foam board. Most participants face for the first time the fact "
               "that what they saw, others want to see too."),
        "de": ("Das Handyfoto wird zum Ausstellungsstück",
               "Einen Monat nach dem Programm hängen die eigenen Bilder des Teams an der Wand — "
               "auf Forex gedruckt. Die meisten Teilnehmenden stellen erstmals fest: "
               "Was sie gesehen haben, wollen andere auch sehen."),
        "reverse": True,
    },
}

SPLIT_ALT = {
    "photo-community-duo.jpg":   {"hu":"VIPACH tagok alkotás közben","en":"VIPACH members creating together","de":"VIPACH-Mitglieder beim gemeinsamen Schaffen"},
    "photo-events-icerink.jpg":  {"hu":"Téli fotóséta a Rathausplatzon","en":"Winter photo walk at Rathausplatz","de":"Winter-Fotowalk am Rathausplatz"},
    "photo-gallery-opera.jpg":   {"hu":"Eseményfotózás a Burgtheater előtt","en":"Event photography at the Burgtheater","de":"Eventfotografie vor dem Burgtheater"},
    "photo-studio-interior.jpg": {"hu":"VIPACH stúdiótér Bécsben","en":"VIPACH studio space in Vienna","de":"VIPACH-Studioraum in Wien"},
    "photo-exhibit-framed.jpg":  {"hu":"Keretezett kiállítási nyomat","en":"Framed exhibition print","de":"Gerahmter Ausstellungsdruck"},
}

EYEBROW_SPLIT = {
    "about":       {"hu":"Kik vagyunk?",         "en":"Who we are",           "de":"Wer wir sind"},
    "events":      {"hu":"Nem csak a stúdióban", "en":"Beyond the studio",    "de":"Nicht nur im Studio"},
    "gallery":     {"hu":"Egyedi látásmód",       "en":"A distinctive eye",   "de":"Ein unverwechselbarer Blick"},
    "photostudio": {"hu":"Fizikai és digitális",  "en":"Physical and digital","de":"Physisch und digital"},
    "teambuilding":{"hu":"A meglepetés ereje",    "en":"The power of surprise","de":"Die Kraft der Überraschung"},
}

def generic_body(lang, key, h1, desc, blocks):
    if key == "club": return club_body(lang)
    ip = prefix(lang)  # "" for hu, "../" for en/de
    from html import escape as _e
    cards = "".join(
        f'<div class="card"><div class="card-body"><h3>{_e(h)}</h3><p>{_e(b)}</p></div></div>'
        for h, b in blocks
    )
    cta = ""
    if key in ("home", "events"):
        cta = (
            f'<div class="hero-actions">'
            f'<a class="btn btn-solid" href="fotoklub.html">{COMMON[lang]["club"]}</a>'
            f'<a class="btn btn-outline" href="{PAYMENT}">{COMMON[lang]["cta"]}</a>'
            f'</div>'
        )
    hero = (
        f'<section class="hero"><div class="wrap hero-content">'
        f'<span class="eyebrow">Vienna Photo Art &amp; Creative Hub</span>'
        f'<h1>{_e(h1)}</h1><p class="lead">{_e(desc)}</p>{cta}'
        f'</div></section>'
    )
    split_html = ""
    if key in PHOTO_SPLITS:
        sp = PHOTO_SPLITS[key]
        img_file = sp["img"]
        img_alt  = SPLIT_ALT[img_file][lang]
        eyebrow  = EYEBROW_SPLIT[key][lang]
        split_h2, split_p = sp[lang]
        rev = " reverse" if sp["reverse"] else ""
        split_html = (
            f'<section class="section-alt"><div class="wrap split{rev}">'
            f'<div class="split-img">'
            f'<img src="{ip}images/{img_file}" alt="{_e(img_alt)}" loading="lazy" decoding="async">'
            f'</div><div class="split-text">'
            f'<span class="eyebrow">{_e(eyebrow)}</span>'
            f'<h2>{_e(split_h2)}</h2>'
            f'<p>{_e(split_p)}</p>'
            f'</div></div></section>'
        )
    cards_html = f'<section><div class="wrap"><div class="grid grid-3">{cards}</div></div></section>' if cards else ""
    return hero + split_html + cards_html

def render(lang, filename, key):
    title,h1,desc,blocks=CONTENT[lang][key]; url=page_url(lang,filename); p=prefix(lang)
    alternates=''.join(f'<link rel="alternate" hreflang="{("de-AT" if l=="de" else l)}" href="{alt_url(l,filename)}">' for l in ('hu','en','de'))+f'<link rel="alternate" hreflang="x-default" href="{alt_url("en",filename)}">'
    return f'''<!doctype html><html lang="{COMMON[lang]['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><meta name="description" content="{escape(desc)}"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1"><link rel="canonical" href="{url}">{alternates}<meta property="og:type" content="website"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary"><link rel="stylesheet" href="{p}css/style.css">{schemas(lang,key,title,desc)}</head><body><a class="skip-link" href="#main">{COMMON[lang]['skip']}</a>{nav(lang,filename)}<main id="main">{generic_body(lang,key,h1,desc,blocks)}</main>{footer(lang)}<script src="{p}js/main.js" defer></script></body></html>'''

# Hungarian permanent programme page plus full English/German core-site mirrors.
# Preserve the canonical Hungarian photo-club page; previous generator output may contain retired navigation.
for lang in ('en','de'):
    d=ROOT/lang; d.mkdir(exist_ok=True)
    for filename,key in PAGES:
        # Preserve hand-edited cultural pages and separately generated exhibition catalogues.
        if filename in ("index.html", "bemutatkozas.html", "media-megjelenesek.html", "fotokiallitasok.html", "events.html", "fotoklub.html", "photostudio.html", "kapcsolat.html", "impresszum.html", "adatvedelem.html", "ai-trust.html", "ajanlatkeres.html", "galeria.html", "csapatepites.html"):
            continue
        (d/filename).write_text(render(lang,filename,key),encoding='utf-8')

# The complete sitemap (including individual exhibition archives) is maintained
# by tools/generate_exhibitions.py. Do not overwrite it from a partial i18n page list.
print('generated HU weekly club + EN/DE core site; sitemap preserved')
