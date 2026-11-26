"""Editorial emphasis by locale; applies only to visible text nodes in main."""
from html import escape
import re

common = ('Bánhalmi Norbert','Norbert Bánhalmi','Balogh Dávid','Dávid Balogh','CITYgalleryVIENNA','BANHALMI Photography','WhatsApp','18:30–21:00','18:30 és 21:00','18:30 to 21:00','18:30 bis 21:00','Google Apps Script','Google Calendar','OM SYSTEM','As I Like It Austria')
terms = {
 'hu': ('Bécsi Magyar Iskola','A közös nyelvünk az angol.','Bécsben és Budapesten','Fotótörténet és képelemzés','A naptárbejegyzés nem jelent visszaigazolást.','A Google Naptár csak akkor töltődik be, ha megnyitod.','Életem képe','a művészetek városában','fotótörténeti műhelyben','Adatvédelem','személyes adatok','emberi ellenőrzés','mesterséges intelligencia','Kapcsolat','Adatkezelő','2027'),
 'en': ('Vienna Hungarian School','English is our shared language.','Vienna and Budapest','Photography history and image analysis','A calendar entry does not confirm your place.','Google Calendar loads only when you choose to open it.','The Image of My Life','photography history','personal data','human oversight','artificial intelligence','Data controller','Central Association of Hungarian Associations and Organisations in Austria','2027'),
 'de': ('Wiener Ungarischen Schule','Unsere gemeinsame Sprache ist Englisch.','Wien und Budapest','Fotogeschichte und Bildanalyse','Ein Kalendereintrag bestätigt noch keinen Platz.','Google Kalender wird erst geladen, wenn du ihn öffnest.','Das Bild meines Lebens','personenbezogene Daten','menschliche Prüfung','künstliche Intelligenz','Verantwortlicher','Zentralverband der ungarischen Vereine und Organisationen in Österreich','Datenminimierung, Transparenz, menschliche Kontrolle und Kinderschutz','2027'),
}

def highlight(body, locale):
    # Preserve existing strong text and the exact serialization of attributes and markup.
    words = tuple(dict.fromkeys((*terms[locale], *common)))
    pattern = re.compile(r'(?<!\w)(?:' + '|'.join(re.escape(escape(x, quote=False)) for x in sorted(words,key=len,reverse=True)) + r')(?!\w)',re.I)
    tokens = re.split(r'(<[^<>]+>)',body)
    seen=set()
    blocked=[]
    containers=re.compile(r'^</?([a-zA-Z][a-zA-Z0-9-]*)\b')
    reserve={'strong','a','script','style','textarea','button','template','label','summary','h1','h2','h3','h4','figcaption'}
    for i,t in enumerate(tokens):
        tag=containers.match(t)
        if tag:
            name=tag[1].lower()
            if name in reserve:
                if t.startswith('</'):
                    if blocked and blocked[-1]==name:blocked.pop()
                elif not t.endswith('/>'):blocked.append(name)
            continue
        if blocked:
            if 'strong' in blocked:
                seen.update(m[0].casefold() for m in pattern.finditer(t))
            continue
        if t.startswith('<'):continue
        def show(m):
            key=m[0].casefold()
            if key in seen:return m[0]
            seen.add(key)
            return '<strong>'+m[0]+'</strong>'
        tokens[i]=pattern.sub(show,t)
    return ''.join(tokens)
