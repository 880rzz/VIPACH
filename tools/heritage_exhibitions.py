"""Render the sourced, date-aware 'where to see the work' panel on heritage profiles."""
from datetime import date
from html import escape as e
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'data/heritage-exhibitions.json').read_text())
AS_OF = DATA['verifiedOn']
SHOWS = DATA['exhibitions']
COPY = {
    'hu': ('Hol láthatók a munkái?', 'Most látogatható', 'Hamarosan', 'Bejelentve, pontos dátum még nincs', 'Állandó kiállítás', 'Jelenleg nincs ellenőrzött kiállítási információnk.', 'A dátumokat a szervezők közlése alapján ellenőriztük:', 'Indulás előtt nézd meg a nyitvatartást. A lista válogatás, nem teljes körű.', 'Hivatalos bejelentés'),
    'en': ('Where to see the work', 'On view', 'Upcoming', 'Announced, dates to be confirmed', 'Permanent exhibition', 'We do not have a verified exhibition listing at present.', 'Dates checked against the organisers’ listings on', 'Check opening hours before visiting. This is a selection, not a complete list.', 'Official announcement'),
    'de': ('Wo sind die Werke zu sehen?', 'Derzeit zu sehen', 'Demnächst', 'Angekündigt, genaue Termine folgen', 'Dauerausstellung', 'Derzeit liegt uns kein bestätigter Ausstellungstermin vor.', 'Termine anhand der Veranstalterangaben geprüft am', 'Bitte vor dem Besuch die Öffnungszeiten prüfen. Die Auswahl ist nicht vollständig.', 'Offizielle Ankündigung'),
}
ONLINE_LABEL = {'hu':'Képek online', 'en':'View work online', 'de':'Werke online ansehen'}
MONTHS = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')


def day(value, lang):
    d = date.fromisoformat(value)
    rendered = {'hu': d.strftime('%Y. %m. %d.'), 'en': f'{d.day} {MONTHS[d.month-1]} {d.year}', 'de': d.strftime('%d.%m.%Y')}[lang]
    return f'<time datetime="{value}">{rendered}</time>'


def start_key(show):
    return (show.get('opens', str(show.get('year', '9999'))), show.get('closes', '9999'))


def status_at(show, today):
    if today > show.get('reviewThrough', show.get('closes', '9999')):
        return 'expired'
    if 'year' in show:
        return 'announced'
    if show.get('permanent'):
        return 'permanent'
    return 'upcoming' if today < show['opens'] else 'current'


def editorial_note(lang):
    c = COPY[lang]
    return '<p class="heritage-visit-note">'+e(c[6])+' '+day(AS_OF, lang)+('' if lang == 'hu' else '.')+' '+e(c[7])+'</p>'


def venues_for(person, lang, link):
    c = COPY[lang]
    shows = sorted((s for s in SHOWS if person in s['photographers']), key=lambda s: (
        {'current': 0, 'permanent': 1, 'upcoming': 2, 'announced': 3, 'expired': 4}[status_at(s, AS_OF)],
        start_key(s),
    ))
    rows, active = [], 0
    for s in shows:
        status = status_at(s, AS_OF)
        if status == 'expired':
            continue
        active += 1
        place = f"{s['venue']} · {s['city'][lang]}"
        attrs = ''.join(f' data-{k}="{e(s[v], quote=True)}"' for k, v in (('opens','opens'),('closes','closes'),('review-through','reviewThrough')) if v in s)
        if 'timezone' in s:
            attrs += f' data-timezone="{e(s["timezone"], quote=True)}"'
        label = {'current':c[1], 'upcoming':c[2], 'announced':c[3], 'permanent':c[4]}[status]
        dates = (day(s['opens'],lang)+' – '+day(s['closes'],lang)) if 'closes' in s else str(s.get('year', ''))
        title = s['title'][lang] if isinstance(s['title'],dict) else s['title']
        official = s['url'][lang] if isinstance(s['url'],dict) else s['url']
        rows.append(
            f'<li class="heritage-venue" data-exhibition="{e(s["id"],quote=True)}" data-status="{status}"{attrs}>'
            f'<span class="heritage-venue-status" data-current="{e(c[1],quote=True)}" data-upcoming="{e(c[2],quote=True)}">{e(label)}</span>'
            +link(official, f'{title} · {c[8]}' if s.get('announcement') else title, 'heritage-venue-link')
            +f'<span class="heritage-venue-place">{e(place)}</span>'
            +(f'<span class="heritage-venue-dates">{dates}</span>' if dates else '')
            +(f'<span class="heritage-venue-detail">{e(s['note'][lang])}</span>' if 'note' in s else '')
            +'</li>'
        )
    online = DATA.get('online', {}).get(person)
    return (
        '<div class="heritage-venues"><h4 class="heritage-venues-heading">'+e(c[0])+'</h4>'
        +('<ul class="heritage-venue-list">'+''.join(rows)+'</ul>' if rows else '')
        +'<p class="heritage-venue-empty"'+(' hidden' if active else '')+'>'+e(c[5])+'</p>'
        +(link(online['url'], f'{ONLINE_LABEL[lang]} · {online['label']}', 'heritage-venue-link') if online else '')
        +'</div>'
    )
