"""Editorial source for VIPACH's one-page account of the 1956 film project."""
from html import escape

PAGE = '1956-a-jovo-szemevel.html'
LEGACY = "/post/56-a-jovo-szemevel"
ARCHIVE = "https://www.korosiprogram.hu/hirek/56-os-hosokkel-unnepelte-egyutt-forradalom-evfordulojat-new-york-i-magyarsag"
ORIGINAL = {lang: 'https://1956.vipach.at/?lang='+lang for lang in ('hu','en','de')}
WIX_BLOG = {
 'hu': 'https://blog.banhalmi.art/post/56-a-jovo-szemevel',
 'en': 'https://blog.banhalmi.art/en/post/when-1956-meets-artificial-intelligence-a-global-bridge-between-past-and-future',
 'de': 'https://blog.banhalmi.art/de/post/wenn-1956-auf-k%C3%BCnstliche-intelligenz-trifft-eine-globale-br%C3%BCcke-zwischen-vergangenheit-und-zukunft',
}
COVER = 'images/projects/1956/wix-1956-cover.webp'
SOCIAL_IMAGE = 'images/projects/1956/1956-share.jpg'
SOCIAL_DIMS = (1200, 630)
COVER_COPY = {
 'hu': ('Emberek szekerekkel egy havas úton', 'A projekt eredeti borítóképe'),
 'en': ('People with carts on a snow-covered road', 'The original project cover'),
 'de': ('Menschen mit Fuhrwerken auf einer verschneiten Straße', 'Das ursprüngliche Titelbild des Projekts'),
}
PRESS = 'https://rolunk.at/aktualis/a-fiataloknak-ma-mar-bizonyitek-kell-egy-becsi-kreativ-kozosseg-uj-generaciot-epit/'
PROGRAMME = 'https://www.kozpontiszovetseg.at/event-details/1956-elmeselve-egy-forradalom-kulturtortenete'
COMMUNITY = 'https://www.magyariskola.at/tamogatoink'
VFN = "https://mailchi.mp/viennafamilynetwork.com/vfn-november-newsletter-5147620"
PIANO = 'https://www.magyariskola.at/zongora-projekt'
ASSETS = ('images/projects/1956/bemutato.webp', 'images/projects/1956/marcell-es-judit.webp', 'images/projects/1956/premier.webp')
# Source JPEGs are not part of the public site; only these EXIF-free derivatives are.
DIMS = ((1200, 900), (1200, 900), (1179, 831))

COPY = {
 'hu': {
   'nav': ('Projektek', 'Közös alkotások és összefogások', '’56 a jövő szemével', 'New York-i interjúk, bécsi filmpremier', 'Támogatóink és közösségi projektjeink', 'Portrékkal a közösségi terekért', 'Zongora projekt', 'Összefogás egy zongoráért', 'Vienna Family Network × VIPACH', 'Nyári jótékonysági portréfotózás a MOMO javára'),
   'title': '’56 a jövő szemével',
   'subtitle': 'New York-i magyarok, akik a zsebükben hordják ’56-ot (elfeledett interjúk)',
   'description': 'New Yorkban felvett visszaemlékezésekből a Bécsi Magyar Iskola Be Smart Kids Clubjának fiataljai filmet készítettek. Bánhalmi Norbert a kezdetektől a bécsi premierig meséli el a projekt történetét.',
   'byline': 'Bánhalmi Norbert · Bécs, 2026. november 27.',
   'chapters': (
     ('A New York-i felvételek', ('New Yorkban magyarokkal ültem le beszélgetni, akik 1956-ban elhagyták az országot. Filmre vettem, ahogy a saját életükről meséltek: arról, mit éltek át, mit jelentett elindulni, és mit vittek magukkal Magyarországról. A 2016-os Mérföldkövek ’56 kiállításon a New York-i Magyar Házban a portrék és az életutak kerültek a középpontba. A felvételek egy évtizeddel később Bécsben kaptak új életet.',)),
     ('A kérdés, amit a fiataloknak adtam', ('2026 tavaszán a Bécsi Magyar Iskola részeként működő Be Smart Kids Clubban kezdtünk dolgozni az anyaggal. A forradalom hetvenedik évfordulójára olyan munkát szerettem volna, amelyben a fiatalok a saját kérdéseiket tehetik fel. Arra kértem őket, hogy figyeljenek azokra a történetekre, amelyek nekik, ma, Ausztriában élve jelentenek valamit.', 'Három, nagyjából tíz évvel korábban készült interjúból állt össze a film. A klubban a történelmi források mellett digitális eszközökkel és a mesterséges intelligencia lehetőségeivel is ismerkedtünk. A film alapját az eredeti visszaemlékezések adták; a fiatalok munkája abban állt, hogyan kapcsolják össze és adják tovább őket.')),
     ('Marcell és a bécsi premier', ('2026. november 27-én a bécsi Schwedenplatzon mutattuk be a filmet, az Ausztriai Magyar Kutatóintézet (ÖIUS / AMKI) 1956 elmesélve: Egy forradalom kultúrtörténete című konferenciáján. Mészáros Marcell képviselte a csapatot.', 'Amikor Marcell a közönség előtt elmondta, mi lett számára fontos ezekből a beszélgetésekből, lehetett igazán hallani, mit tett hozzá a csapat az anyaghoz. A New Yorkban rögzített hangok Bécsben már az ő korosztályukhoz is szóltak. Köszönöm a fiatalok munkáját és a családok támogatását.')),
   ),
   'photos': ('A bécsi bemutató képei', 'Marcell a Be Smart Kids Club nevében bemutatja a filmet.', 'Marcell és édesanyja, Judit a bemutatón.', 'A bécsi bemutató nagytotálja: Bánhalmi Norbert és Marcell a közönség előtt.'),
   'sources': ('A projekt forrásai', 'Az eredeti ’56-os emlékoldal', 'A Rólunk.at riportja a klub indulásáról', 'Az ÖIUS konferenciájának hivatalos programja', 'A 2016-os New York-i kiállítás beszámolója'),
 },
 'en': {
   'nav': ('Projects', 'Creative and community projects', '’56 through the eyes of the future', 'New York interviews, a Vienna premiere', 'Supporters and community projects', 'Portraits in support of shared spaces', 'Piano project', 'Coming together for a piano', 'Vienna Family Network × VIPACH', 'Summer charity portrait sessions for MOMO'),
   'title': '’56 through the eyes of the future',
   'subtitle': 'New York Hungarians who carry ’56 in their pockets (forgotten interviews)',
   'description': 'The Vienna Hungarian School’s Be Smart Kids Club turned interviews recorded in New York into a film. Norbert Bánhalmi tells the story from the first recordings to the Vienna premiere.',
   'byline': 'Norbert Bánhalmi · Vienna, 27 November 2026',
   'chapters': (
     ('The New York recordings', ('In New York, I sat down with Hungarians who had left the country in 1956. I filmed them telling their own stories: what they had lived through, what it meant to leave, and what they carried with them from Hungary. In 2016, the Milestones ’56 exhibition at the Hungarian House in New York brought those portraits and life stories together. A decade later, the recordings found a new audience in Vienna.',)),
     ('The question I gave the young filmmakers', ('We started working with the material in spring 2026 at Be Smart Kids Club, which is part of the Vienna Hungarian School. For the seventieth anniversary of the revolution, I wanted to make room for the students’ own questions. I asked them to listen for the stories that meant something to them as young people living in Austria today.', 'The film took shape around three interviews recorded roughly a decade earlier. Alongside historical sources, we explored digital tools and ways to use artificial intelligence. The original accounts remained the foundation of the film. The students decided how to bring them together and pass them on.')),
     ('Marcell and the Vienna premiere', ('We premiered the film near Schwedenplatz in Vienna on 27 November 2026 at the Austrian Institute for Hungarian Studies’ conference on the cultural history of 1956, 1956 elmesélve. Marcell Mészáros represented the team.', 'When Marcell told the audience what had stayed with him, you could hear what the team had brought to the material. In Vienna, the voices recorded in New York were reaching his generation, too. I’m grateful to the young filmmakers and to the families who supported them.')),
   ),
   'photos': ('Photographs from the Vienna premiere', 'Marcell presents the film on behalf of Be Smart Kids Club.', 'Marcell and his mother, Judit, at the premiere.', 'A wide view of the Vienna premiere: Norbert Bánhalmi and Marcell in front of the audience.'),
   'sources': ('Project sources', 'The original ’56 remembrance site', 'Rólunk.at on the early days of the club', 'The institute’s official conference programme', 'Report on the 2016 New York exhibition'),
 },
 'de': {
   'nav': ('Projekte', 'Kreative Projekte und Gemeinschaftsinitiativen', '’56 aus Sicht der Zukunft', 'Interviews aus New York, Premiere in Wien', 'Unterstützende und Gemeinschaftsprojekte', 'Porträts für gemeinsame Räume', 'Klavierprojekt', 'Gemeinsam für ein Klavier', 'Vienna Family Network × VIPACH', 'Sommer-Porträts zugunsten von MOMO'),
   'title': '’56 aus Sicht der Zukunft',
   'subtitle': 'Ungarinnen und Ungarn in New York, die ’56 in der Tasche tragen (vergessene Interviews)',
   'description': 'Der Be Smart Kids Club der Wiener Ungarischen Schule machte aus Interviews aus New York einen Film. Norbert Bánhalmi erzählt die Geschichte von den ersten Aufnahmen bis zur Wiener Premiere.',
   'byline': 'Norbert Bánhalmi · Wien, 27. November 2026',
   'chapters': (
     ('Die Aufnahmen aus New York', ('In New York setzte ich mich mit Ungarinnen und Ungarn zusammen, die 1956 das Land verlassen hatten. Vor meiner Kamera erzählten sie aus ihrem Leben: was sie erlebt hatten, was es bedeutete aufzubrechen und was sie aus Ungarn mitnahmen. 2016 brachte die Ausstellung Mérföldkövek ’56 im Ungarischen Haus in New York die Porträts und Lebensgeschichten zusammen. Ein Jahrzehnt später fanden die Aufnahmen in Wien ein neues Publikum.',)),
     ('Die Frage an die Jugendlichen', ('Im Frühjahr 2026 begannen wir im Be Smart Kids Club, der zur Wiener Ungarischen Schule gehört, mit dem Material zu arbeiten. Zum siebzigsten Jahrestag der Revolution wollte ich den Jugendlichen Raum für ihre eigenen Fragen geben. Ich bat sie, darauf zu achten, welche Geschichten ihnen als jungen Menschen im heutigen Österreich etwas bedeuten.', 'Der Film entstand aus drei Interviews, die rund zehn Jahre zuvor aufgenommen worden waren. Neben historischen Quellen lernten wir digitale Werkzeuge und Einsatzmöglichkeiten künstlicher Intelligenz kennen. Die ursprünglichen Erinnerungen blieben die Grundlage des Films. Die Jugendlichen entschieden, wie sie die Erzählungen zusammenführen und weitergeben wollten.')),
     ('Marcell und die Premiere in Wien', ('Am 27. November 2026 zeigten wir den Film am Schwedenplatz in Wien. Er hatte seine Premiere auf der Tagung 1956 elmesélve zur Kulturgeschichte der Revolution, veranstaltet vom Österreichischen Institut für Ungarische Studien (ÖIUS). Marcell Mészáros vertrat das Team.', 'Als Marcell vor dem Publikum davon erzählte, was ihm aus den Gesprächen geblieben war, wurde hörbar, was das Team zum Material beigetragen hatte. Die in New York aufgenommenen Stimmen erreichten in Wien auch seine Generation. Ich danke den Jugendlichen für ihre Arbeit und den Familien für ihre Unterstützung.')),
   ),
   'photos': ('Fotos von der Wiener Premiere', 'Marcell stellt den Film im Namen des Be Smart Kids Club vor.', 'Marcell und seine Mutter Judit bei der Premiere.', 'Die Wiener Premiere im Überblick: Norbert Bánhalmi und Marcell vor dem Publikum.'),
   'sources': ('Quellen zum Projekt', 'Die ursprüngliche Gedenkseite zu ’56', 'Rólunk.at über die Anfänge des Clubs', 'Das offizielle Tagungsprogramm des ÖIUS', 'Bericht über die New Yorker Ausstellung von 2016'),
 },
}

VOICES = {'hu': ('Marcell szavai a bemutatón', 'Mészáros Marcell', 'Valódi emberek személyes élményein keresztül számomra sokkal érthetőbbé vált a történelem.', 'Számunkra természetes a szabadság és az, hogy magunk dönthessünk az életünkről.', 'Marcell az ötvenes évek nehézségeiről, a kitelepítésekről, a munkatáborokról, a forradalomról és az emigrációról beszélt. Elmondta, hogy munka közben meglepte, mennyi mindent nem tudott erről az időszakról. Különösen megérintette, ahogyan Ausztriában segítettek a magyar menekülteknek. Szerinte a saját korosztályának is fontos megértenie, milyen árat fizettek mások azért a szabadságért, amely ma magától értetődőnek tűnik.', 'Arra voltam kíváncsi, hogy az elhangzott történetekből számukra, ma, Bécsben élve mi a fontos, mi az, ami ingerküszöb feletti.', 'Bánhalmi Norbert · Rólunk.at'), 'en': ('Marcell in his own words', 'Marcell Mészáros · translated from Hungarian', 'The personal experiences of real people made history much easier for me to understand.', 'For us, freedom and being able to make our own decisions about our lives feel natural.', 'Marcell spoke about the hardships of the 1950s, forced resettlement, labour camps, the revolution and emigration. While working on the film, he was surprised by how much he had not known about the period. He was especially moved by the help that Hungarian refugees received in Austria. He wants his generation to understand what others paid for freedoms that can seem self-evident today.', 'I wanted to know which of the stories they heard mattered to them as young people living in Vienna today, and which ones made them stop and pay attention.', 'Norbert Bánhalmi · Rólunk.at · translated from Hungarian'), 'de': ('Marcell über den Film', 'Marcell Mészáros · aus dem Ungarischen übersetzt', 'Durch die persönlichen Erlebnisse echter Menschen wurde Geschichte für mich viel verständlicher.', 'Für uns sind Freiheit und die Möglichkeit, selbst über unser Leben zu entscheiden, selbstverständlich.', 'Marcell sprach über die schwierigen Jahre der 1950er, über Zwangsumsiedlungen und Arbeitslager, über die Revolution und die Emigration. Bei der Arbeit am Film überraschte ihn, wie wenig er zuvor über diese Zeit gewusst hatte. Besonders berührte ihn die Hilfe, die ungarische Geflüchtete in Österreich erhielten. Seiner Generation möchte er vermitteln, welchen Preis andere für die Freiheit gezahlt haben, die heute selbstverständlich erscheint.', 'Ich wollte wissen, welche der erzählten Geschichten ihnen heute, als junge Menschen in Wien, wichtig sind und welche sie besonders aufhorchen lassen.', 'Norbert Bánhalmi · Rólunk.at · aus dem Ungarischen übersetzt')}

def render(locale, hero, block, ext, asset):
    c = COPY[locale]
    label = c['photos'][0]
    figures = []
    for src, (width,height), caption in zip(ASSETS, DIMS, c['photos'][1:], strict=True):
        figures.append(f'<figure><img src="{escape(asset(src),quote=True)}" width="{width}" height="{height}" alt="" loading="lazy" decoding="async"><figcaption>{escape(caption)}</figcaption></figure>')
    title, description = c['title'], c['description']
    # The visible caption supplies the equivalent image description for screen readers.
    cover_alt, cover_label = COVER_COPY[locale]
    cover = f'<figure class="vip-project-cover"><img src="{escape(asset(COVER),quote=True)}" width="1440" height="958" alt="{escape(cover_alt,quote=True)}" fetchpriority="high" decoding="async"><figcaption>{ext(WIX_BLOG[locale],cover_label)}</figcaption></figure>'
    opening = hero(title, description).replace('class="hero club-hero"', 'class="hero club-hero vip-project-hero"',1)
    body = opening.replace('</section>', cover+'</section>',1) + '<div class="wrap vip-project-byline"><p>' + escape(c['subtitle']) + '</p><p><strong>' + escape(c['byline']) + '</strong></p></div>'
    title_m, who_m, quote_m1, quote_m2, summary_m, quote_n, who_n = VOICES[locale]
    def quotation(lines, person, source=None):
        what = ''.join(f'<p>{escape(line)}</p>' for line in lines)
        credit = ext(source,person,fallback_lang='hu' if locale!='hu' else None) if source else escape(person)
        cite = f' cite="{escape(source,quote=True)}"' if source else ''
        return f'<figure class="vip-project-quote"><blockquote{cite}>{what}</blockquote><figcaption>{credit}</figcaption></figure>'
    ids = ['new-york','workshop','premiere']
    for section, (heading, paras) in zip(ids,c['chapters'],strict=True):
        paragraphs = ''.join('<p>'+escape(p)+'</p>' for p in paras)
        if section=='workshop':
            paragraphs += quotation((quote_n,),who_n,PRESS)
        body += block(heading, paragraphs, section)
    voice = '<div class="vip-project-speaker">'+figures[0]+'<div>'+quotation((quote_m1,quote_m2),who_m)+'<p>'+escape(summary_m)+'</p></div></div>'
    body += block(title_m, voice, 'marcell', True)
    body += block(label, '<div class="vip-project-photos">'+''.join(figures[1:])+'</div>', 'photos')
    sources = ''.join('<li>'+ext(url, txt, fallback_lang='hu' if locale!='hu' and url!=ORIGINAL[locale] else None, strong_external=True)+'</li>' for url,txt in zip((ORIGINAL[locale],PRESS,PROGRAMME,ARCHIVE),c['sources'][1:],strict=True))
    body += block(c['sources'][0], '<ul role="list">'+sources+'</ul>','sources')
    return body, title, description
