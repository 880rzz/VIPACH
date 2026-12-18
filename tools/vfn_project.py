"""Localized editorial page for VIPACH's 2026 VFN charity portrait project."""
from html import escape

from project_1956 import VFN as JUNE_REPORT

PAGE = 'bring-out-the-woman-in-you.html'
INSTAGRAM = 'https://www.instagram.com/p/DhGvONAFD58/'
TITLE = 'Bring Out the Woman in You'

COPY = {
    'hu': {
        'nav': 'Vienna Family Network × VIPACH',
        'nav_description': 'Jótékonysági portrék a MOMO javára',
        'lead': '2026-ban ez volt a második jótékonysági fotós projektünk a Vienna Family Networkkel. A kameránk elé ezúttal a közösség édesanyái álltak.',
        'section': 'Három alkalom, egy közös ügy',
        'story': 'A Bring Out the Woman in You portrésorozatot Bánhalmi Norbert és a VIPACH vezette. A Vienna Family Network az első alkalmakról szóló beszámolójában két júniusi fotózást emel ki, június 23-án és 30-án. A későbbi összesítésük már három portréalkalomról számol be.',
        'fundraising': 'A Vienna Family Network szerint két tagvállalkozás kezdeményezései összesen 1325 eurót gyűjtöttek a bécsi MOMO gyermekpalliatív központ javára. Ebbe beletartozott a portréprojekt mellett egy külön halloweeni adománygyűjtés is, amelyet Neta Arubas Photography örökített meg.',
        'source_heading': 'A Vienna Family Network beszámolói',
        'newsletter': 'Beszámoló a júniusi fotózásokról',
        'instagram': 'A Vienna Family Network Instagram-bejegyzése',
    },
    'de': {
        'nav': 'Vienna Family Network × VIPACH',
        'nav_description': 'Benefizporträts zugunsten von MOMO',
        'lead': '2026 war dies unser zweites Benefiz-Fotoprojekt mit dem Vienna Family Network. Diesmal standen die Mütter aus der Community vor unserer Kamera.',
        'section': 'Drei Termine für einen guten Zweck',
        'story': 'Norbert Bánhalmi und VIPACH leiteten die Porträtreihe Bring Out the Woman in You. Der erste Bericht des Vienna Family Network nennt zwei Fototermine am 23. und 30. Juni. Im späteren Rückblick berichtet das Netzwerk von insgesamt drei Porträtterminen.',
        'fundraising': 'Laut Vienna Family Network kamen durch Initiativen von zwei Mitgliedsunternehmen insgesamt 1.325 Euro für das Wiener Kinderpalliativzentrum MOMO zusammen. Dazu zählten dieses Porträtprojekt und eine eigene Halloween-Spendenaktion, die Neta Arubas Photography fotografisch begleitete.',
        'source_heading': 'Die Berichte des Vienna Family Network',
        'newsletter': 'Bericht über die Fototermine im Juni',
        'instagram': 'Instagram-Beitrag des Vienna Family Network',
    },
    'en': {
        'nav': 'Vienna Family Network × VIPACH',
        'nav_description': 'Charity portraits in support of MOMO',
        'lead': 'This was our second charity photography project with the Vienna Family Network in 2026. This time, mums from the community stepped in front of our camera.',
        'section': 'Three sessions, one shared cause',
        'story': 'Norbert Bánhalmi and VIPACH led the Bring Out the Woman in You portrait series. The Vienna Family Network first reported on two sessions, held on 23 and 30 June. Its later recap records three portrait sessions in total.',
        'fundraising': 'The Vienna Family Network reported that initiatives by two member businesses raised a combined €1,325 for Vienna’s MOMO Children’s Palliative Care Center. The total includes this portrait project and a separate Halloween fundraiser covered by Neta Arubas Photography.',
        'source_heading': 'The Vienna Family Network’s coverage',
        'newsletter': 'Report on the June portrait sessions',
        'instagram': 'Vienna Family Network’s Instagram post',
    },
}


def render(locale, hero, block, ext):
    c = COPY[locale]
    story = (
        '<div class="vip-chapter-content">'
        f'<p>{escape(c["story"])}</p><p>{escape(c["fundraising"])}</p></div>'
    )
    sources = (
        '<div class="vip-chapter-content"><ul>'
        f'<li>{ext(JUNE_REPORT, c["newsletter"], fallback_lang="en" if locale != "en" else None, strong_external=True)}</li>'
        f'<li>{ext(INSTAGRAM, c["instagram"], strong_external=True)}</li></ul></div>'
    )
    return (hero(TITLE, c['lead'])
            + block(c['section'], story, 'project')
            + block(c['source_heading'], sources, 'sources', alt=True),
            TITLE, c['lead'])
