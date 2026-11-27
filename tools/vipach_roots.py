"""Render the VIPACH Roots gallery from verified exhibition profile records."""
from html import escape
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data' / 'vipach-roots.json'
EXHIBITION = 'https://exhibition.vipach.at'
TITLES = {
    'spontan-2026': {'hu': 'SPONTÁN', 'en': 'SPONTANEOUS', 'de': 'SPONTAN'},
    'eletem-kepe': {'hu': 'Életem képe', 'en': 'The Image of My Life', 'de': 'Das Bild meines Lebens'},
    'as-i-like-it-austria': dict.fromkeys(('hu','en','de'), 'As I Like It Austria'),
}
INTRO = {
    'hu': 'A VIPACH magcsapata. Ismerd meg azokat az alkotókat, akik a klub közösségét formálják, és nézd meg a műveiket a kiállításainkon.',
    'en': 'The core team at VIPACH. Meet the people who shape the club and discover their work in our exhibitions.',
    'de': 'Das Kernteam von VIPACH. Lernen Sie die Menschen kennen, die den Fotoclub prägen, und entdecken Sie ihre Arbeiten in unseren Ausstellungen.',
}

def content(lang, ext):
    people = json.loads(DATA.read_text(encoding='utf-8'))['people']
    locale_path = '' if lang == 'en' else f'/{lang}'
    cards = []
    for person in people:
        name = person['names'][lang]
        portrait = person['portrait']
        links = [
            (f"{EXHIBITION}{locale_path}/{link['show']}/#{link['anchor']}", TITLES[link['show']][lang])
            for link in person['profiles']
        ]
        # The adjacent linked name identifies the portrait; avoid repeating it to screen readers.
        photo = ('<img src="' + escape(portrait['url'], quote=True) + '" width="' + str(portrait['width'])
                 + '" height="' + str(portrait['height'])
                 + '" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer">')
        heading = '<h3>' + ext(links[0][0], name, 'vip-roots-name') + '</h3>'
        other = ''
        if len(links) > 1:
            other = '<ul class="vip-roots-profiles" role="list">' + ''.join(
                '<li>' + ext(url, label, 'vip-roots-profile', strong_external=True) + '</li>'
                for url, label in links
            ) + '</ul>'
        cards.append(f'<li class="vip-roots-card" id="roots-{person["id"]}">{photo}{heading}{other}</li>')
    return '<p class="vip-roots-intro">' + escape(INTRO[lang]) + '</p><ul class="vip-roots-grid" role="list">' + ''.join(cards) + '</ul>'
