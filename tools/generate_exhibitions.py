#!/usr/bin/env python3
from pathlib import Path
from html import escape
import json

ROOT = Path(__file__).resolve().parents[1]
ALL = json.loads((ROOT / 'data/exhibitions.json').read_text(encoding='utf-8'))['exhibitions']
# Only fully documented local archive pages are generated here.
# Historical inventory + planned + Exhibition-hosted SPONTÁN stay listed, not fabricated as local detail pages.
DATA = [e for e in ALL if e.get('slug') in ('eletemkepe', 'asilikeit') and e.get('artists') and e.get('dateStart') and e.get('curator')]
BASE = 'https://www.vipach.at'
LANGS = {'en':('en', 'English'), 'de':('de', 'Deutsch'), 'hu':('', 'Magyar')}
LABELS = {
 'hu': {'archive':'Kiállításaink','artists':'Kiállító művészek','details':'Kiállítás részletei','domains':'Kapcsolódó domainek és forrásoldalak','curator':'Kurátor','organizer':'Szervező','venue':'Helyszín','date':'Időpont','admission':'Részvétel','profile':'Művészprofil','website':'Saját weboldal','back':'Vissza a kiállításokhoz','works':'kiállított mű','legacy':'Korábbi projekt URL-ek'},
 'en': {'archive':'Exhibitions','artists':'Exhibiting artists','details':'Exhibition details','domains':'Related domains and source pages','curator':'Curator','organizer':'Organiser','venue':'Venue','date':'Dates','admission':'Admission','profile':'Artist profile','website':'Website','back':'Back to exhibitions','works':'works exhibited','legacy':'Legacy project URLs'},
 'de': {'archive':'Ausstellungen','artists':'Ausstellende Künstler:innen','details':'Ausstellungsdetails','domains':'Verknüpfte Domains und Quellseiten','curator':'Kurator','organizer':'Organisation','venue':'Ort','date':'Zeitraum','admission':'Eintritt','profile':'Künstlerprofil','website':'Webseite','back':'Zurück zu den Ausstellungen','works':'ausgestellte Werke','legacy':'Frühere Projekt-URLs'}
}

SKIP = {'hu': 'Ugrás a tartalomhoz', 'en': 'Skip to content', 'de': 'Zum Inhalt springen'}
MENU = {'hu':'Menü megnyitása','en':'Open menu','de':'Menü öffnen'}
NAV = {'hu':'Fő navigáció','en':'Main navigation','de':'Hauptnavigation'}
CLUB = {'hu':'Fotóklub','en':'Photo club','de':'Fotoclub'}
CONTACT = {'hu':'Kapcsolat','en':'Contact','de':'Kontakt'}
ARCHIVE_COPY = {'en': {'művészettörténész és muzeológus': 'art historian and museologist', 'Bánhalmi Norbert és a Bécsi Magyar Iskola (BMI) Fotoklubjának csapata': 'Norbert Bánhalmi and the Vienna Hungarian School (BMI) Photo Club team', 'díjmentes, regisztrációhoz kötött': 'Free admission; registration required', 'BMI Fotóklub korábbi projekt URL': 'Former BMI Photo Club project page', 'Bécsi Magyar Iskola —': 'Vienna Hungarian School —', 'Központi Szövetség —': 'Central Federation —'}, 'de': {'művészettörténész és muzeológus': 'Kunsthistoriker und Museologe', 'Bánhalmi Norbert és a Bécsi Magyar Iskola (BMI) Fotoklubjának csapata': 'Norbert Bánhalmi und das Fotoclub-Team der Ungarischen Schule Wien (BMI)', 'díjmentes, regisztrációhoz kötött': 'Eintritt frei; Anmeldung erforderlich', 'BMI Fotóklub korábbi projekt URL': 'Frühere Projektseite des BMI-Fotoclubs', 'Bécsi Magyar Iskola —': 'Ungarische Schule Wien —', 'Központi Szövetség —': 'Zentralverband —', '1010 Wien, Austria': '1010 Wien, Österreich'}, 'hu': {'1010 Wien, Austria': '1010 Bécs, Ausztria', 'Fotoklubjának': 'Fotóklubjának', 'provenance-alapú': 'az eredeti közzététellel igazolt', 'provenance': 'forráselőzmény'}}

def local(text, lang):
    for old, new in ARCHIVE_COPY[lang].items():
        text = text.replace(old, new)
    return text

def source_link(d, lang):
    label = local(d['label']+' —', lang)[:-2]
    url = d['url']
    foreign = lang != 'hu' and any(x in url for x in ('bmifotoklub.at/', 'fotinfo.hu'))
    attrs = ' hreflang="hu"' if foreign else ''
    note = ' <span lang="hu">(HU)</span>' if foreign else ''
    domain = url.split('//',1)[-1].split('/',1)[0]
    return f'<li><a href="{escape(url)}" target="_blank" rel="noopener"{attrs}>{escape(label)} — {escape(domain)}{note}</a></li>'

FAVICON = '<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22><rect width=%2232%22 height=%2232%22 rx=%2216%22 fill=%22%231d1d1f%22/><text x=%2216%22 y=%2222%22 text-anchor=%22middle%22 font-size=%2218%22 fill=%22white%22>V</text></svg>">'

def rel_prefix(lang): return '../' if lang in ('en','de') else ''

def nav(lang, depth=0, slug=None):
    p = '../' * depth
    home = p + ('index.html' if lang=='hu' else f'{lang}/index.html' if depth==0 else 'index.html')
    if depth:
        home = '../index.html'
        archive = '../fotokiallitasok.html'
    else:
        archive = 'fotokiallitasok.html'
    switches=[]
    for code,(folder,label) in LANGS.items():
        if depth:
            target = '../../' + ('' if code=='hu' else code + '/')
        else:
            target = ('index.html' if code=='hu' else f'../{code}/index.html' if lang!='hu' else f'{code}/index.html')
        if slug:
            target = '/' + ('' if code=='hu' else code+'/') + slug + '/'
        switches.append(f'<a href="{target}" hreflang="{("de-AT" if code=="de" else code)}">{label}</a>')
    logo_src = ("../" if lang == "hu" else "../../") + "images/logo-wikimedia.webp"
    return f'''<header class="site-header"><div class="wrap nav-bar"><a class="brand" href="{home}"><img class="brand-logo" src="{logo_src}" alt="" width="44" height="44" decoding="async"> V I P A C H</a><button class="menu-toggle" type="button" aria-label="{MENU[lang]}" aria-expanded="false" aria-controls="site-nav">☰</button><nav class="nav-links" id="site-nav" aria-label="{NAV[lang]}"><a class="top-link" href="{archive}">{LABELS[lang]['archive']}</a><a class="top-link" href="{p}fotoklub.html">{CLUB[lang]}</a><a class="top-link" href="{p}kapcsolat.html">{CONTACT[lang]}</a><div class="language-links">{' · '.join(switches)}</div></nav></div></header>'''

def head(lang,title,desc,canonical,alts):
    level = '../' if lang == 'hu' else '../../'
    logo_icon = f'<link rel="icon" type="image/webp" href="{level}images/logo-wikimedia.webp">'
    return f'''<!doctype html><html lang="{'de-AT' if lang=='de' else lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><meta name="description" content="{escape(desc)}"><meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large"><link rel="canonical" href="{canonical}">{''.join(f'<link rel="alternate" hreflang="{c}" href="{u}">' for c,u in alts.items())}<meta property="og:type" content="article"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="VIPACH – Vienna Photo Art & Creative Hub"><meta name="twitter:card" content="summary">{logo_icon}<link rel="stylesheet" href="{level}css/style.css"></head><body><a class="skip-link" href="#main">{SKIP[lang]}</a>'''

def exhibition_schema(ex, lang, canonical):
    c=ex['copy'][lang]
    obj={
      '@context':'https://schema.org','@type':'ExhibitionEvent','@id':canonical+'#event','name':c['title'],
      'description':c['lead'],'startDate':ex['dateStart'],'endDate':ex['dateEnd'],'eventStatus':'https://schema.org/EventCompleted',
      'location':{'@type':'Place','name':ex['venue'],'address':{'@type':'PostalAddress','streetAddress':'Mahlerstraße 11','postalCode':'1010','addressLocality':'Wien','addressCountry':'AT'}},
      'organizer':{'@type':'Organization','name':'VIPACH – Vienna Photo Art & Creative Hub','url':BASE},
      'performer':[{'@type':'Person','name':a['name'],'url':a['profile']} for a in ex['artists']],
      'url':canonical
    }
    return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'</script>'

def page(ex,lang):
    c=ex['copy'][lang]; L=LABELS[lang]; slug=ex['slug']
    path = f'{lang}/{slug}/index.html' if lang!='hu' else f'{slug}/index.html'
    canonical = BASE + (f'/{lang}/{slug}/' if lang!='hu' else f'/{slug}/')
    alts={('de-AT' if code=='de' else code): BASE+(f'/{code}/{slug}/' if code!='hu' else f'/{slug}/') for code in LANGS}
    alts['x-default'] = BASE + f'/en/{slug}/'
    artist_cards=[]
    for a in ex['artists']:
        src_attrs = ' hreflang="hu"' if lang != 'hu' and 'www.vipach.at/artist/' in a['profile'] else ''
        src_note = ' <span lang="hu">(HU)</span>' if src_attrs else ''
        links=[f'<a href="{escape(a["profile"])}" target="_blank" rel="noopener"{src_attrs}>{L["profile"]}{src_note}</a>']
        if a.get('website'): links.append(f'<a href="{escape(a["website"])}" target="_blank" rel="noopener">{L["website"]}: {escape(a["website"].split("//",1)[-1].split("/",1)[0])}</a>')
        artist_cards.append(f'<article class="person"><span class="name">{escape(a["name"])}</span><p>{" · ".join(links)}</p></article>')
    domains=''.join(source_link(d,lang) for d in ex['domains'])
    legacy=''.join(f'<li><code>{escape(u)}</code></li>' for u in ex['legacyUrls'])
    body=''.join(f'<p>{escape(p)}</p>' for p in c['body'])
    date=f'{ex["dateStart"]} – {ex["dateEnd"]}'
    works=f'<p><strong>{ex["works"]}</strong> {L["works"]}</p>' if ex.get('works') else ''
    notes = {
      'hu': 'Az eredeti VIPACH-oldal 19 alkotói profilt sorol fel, köztük Bánhalmi Norbertet; a Rólunk.at 18 kiállító fotósról számolt be. A teljes műjegyzék ellenőrzése folyamatban.',
      'en': 'The original VIPACH site lists 19 artist profiles, including Norbert Bánhalmi; Rólunk.at reported 18 exhibiting photographers. The complete inventory of works remains under review.',
      'de': 'Die ursprüngliche VIPACH-Seite listet 19 Künstlerprofile einschließlich Norbert Bánhalmi; Rólunk.at berichtete über 18 ausstellende Fotografierende. Das vollständige Werkverzeichnis wird noch geprüft.'
    }
    count_note = ('<p class="source-note">' + escape(notes[lang]) + ' <a href="' + escape(ex['publicReportExhibitorCountSource']) + '" rel="noopener noreferrer" target="_blank">Rólunk.at</a></p>') if ex.get('artistRegistryCount') else ''

    html=head(lang,f'{c["title"]} | VIPACH',c['lead'],canonical,alts)+nav(lang,1,slug)+f'''<main id="main"><section class="hero" style="min-height:34vh"><div class="wrap hero-content"><span class="eyebrow">{escape(L['archive'])} · 2025</span><h1>{escape(c['title'])}</h1><p class="lead">{escape(c['subtitle'])}</p></div></section><section><div class="wrap"><div class="prose"><p class="lead">{escape(c['lead'])}</p>{body}<h2>{escape(L['details'])}</h2><dl class="contact-info"><dt>{L['date']}</dt><dd>{date}</dd><dt>{L['venue']}</dt><dd>{escape(ex['venue'])}<br>{escape(local(ex['address'],lang))}</dd><dt>{L['curator']}</dt><dd>{escape(ex['curator'])} — {escape(local(ex['curatorRole'],lang))}</dd><dt>{L['organizer']}</dt><dd>{escape(local(ex['organizer'],lang))}</dd><dt>{L['admission']}</dt><dd>{escape(local(ex['admission'],lang))}</dd></dl>{works}<h2>{escape(L['artists'])}</h2>{count_note}</div><div class="people">{''.join(artist_cards)}</div><div class="prose"><h2>{escape(L['domains'])}</h2><ul>{domains}</ul><h3>{escape(L['legacy'])}</h3><ul>{legacy}</ul><p><a href="../fotokiallitasok.html">← {escape(L['back'])}</a></p></div></div></section></main>{exhibition_schema(ex,lang,canonical)}<script src="{'../' if lang=='hu' else '../../'}js/main.js" defer></script></body></html>'''
    out=ROOT/path; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(html,encoding='utf-8')

def listing(lang):
    prefix='' if lang=='hu' else f'{lang}/'; L=LABELS[lang]
    canonical=BASE+(f'/{lang}/fotokiallitasok.html' if lang!='hu' else '/fotokiallitasok.html')
    alts={code:BASE+(f'/{code}/fotokiallitasok.html' if code!='hu' else '/fotokiallitasok.html') for code in LANGS}
    cards=[]
    for ex in DATA:
        c=ex['copy'][lang]; href=f'{ex["slug"]}/'
        cards.append(f'<article class="card"><div class="card-body"><span class="card-tag">2025 · CITYgalleryVIENNA</span><h2 style="font-size:1.45rem"><a href="{href}">{escape(c["title"])}</a></h2><p>{escape(c["lead"])}</p><a href="{href}">{escape(c["subtitle"])} →</a></div></article>')
    desc={'hu':'A VIPACH két dokumentált 2025-ös közösségi fotókiállítása: Életem képe és As I Like It Austria. Részletes leírások, kiállítók és kapcsolódó domainek.', 'en':'VIPACH’s two documented 2025 community photography exhibitions: The Image of My Life and As I Like It Austria, with full descriptions, exhibitors and related domains.', 'de':'Die zwei dokumentierten VIPACH-Gemeinschaftsausstellungen 2025: Das Bild meines Lebens und As I Like It Austria – mit Beschreibungen, Ausstellenden und verknüpften Domains.'}[lang]
    title={'hu':'Kiállításaink','en':'Our exhibitions','de':'Unsere Ausstellungen'}[lang]
    html=head(lang,f'{title} | VIPACH',desc,canonical,alts)+nav(lang,0)+f'''<main id="main"><section class="hero" style="min-height:34vh"><div class="wrap hero-content"><span class="eyebrow">VIPACH · 2025</span><h1>{title}</h1><p class="lead">{escape(desc)}</p></div></section><section><div class="wrap"><div class="grid grid-2">{''.join(cards)}</div></div></section></main><script src="{'../' if lang!='hu' else ''}js/main.js"></script></body></html>'''
    out=ROOT/(prefix+'fotokiallitasok.html'); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(html,encoding='utf-8')

def redirects():
    labels={'hu':('Átirányítás','Tovább'),'en':('Redirect','Continue'),'de':('Weiterleitung','Weiter')}
    for ex in DATA:
      for lang in LANGS:
        base=(ROOT/lang) if lang!='hu' else ROOT
        target=f'/{lang}/{ex["slug"]}/' if lang!='hu' else f'/{ex["slug"]}/'
        p=base/f'{ex["slug"]}.html'; p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(f'<!doctype html><html lang="{("de-AT" if lang=="de" else lang)}"><head><meta charset="utf-8"><meta name="robots" content="noindex"><link rel="canonical" href="{BASE}{target}"><meta http-equiv="refresh" content="0;url={target}"><title>{labels[lang][0]}</title>{FAVICON}</head><body><a href="{target}">{labels[lang][1]}</a></body></html>',encoding='utf-8')

def sitemap():
    # One canonical source: public editorials, event pages, legal pages and documented exhibitions.
    # Never index the retired service routes.
    from html import escape as xml_escape
    pages=['','bemutatkozas.html','fotokiallitasok.html','media-megjelenesek.html','photostudio.html','events.html','fotoklub.html','magyar-fotografusok.html','kapcsolat.html','impresszum.html','adatvedelem.html','ai-trust.html']
    locs=[]
    groups=[]
    for p in pages:
        group={lang:BASE+'/'+(f'{lang}/{p}' if lang!='hu' else p) for lang in LANGS}
        groups.append(group)
    for ex in DATA:
        group={lang:BASE+'/'+(f'{lang}/{ex["slug"]}/' if lang!='hu' else f'{ex["slug"]}/') for lang in LANGS}
        groups.append(group)
    for group in groups:
        alternatives=''.join(f'<xhtml:link rel="alternate" hreflang="{("de-AT" if lang=="de" else lang)}" href="{xml_escape(url)}"/>' for lang,url in group.items())
        alternatives+=f'<xhtml:link rel="alternate" hreflang="x-default" href="{xml_escape(group["en"])}"/>'
        for url in group.values():
            locs.append(f'<url><loc>{xml_escape(url)}</loc>{alternatives}</url>')
    xml='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'+'\n'.join(locs)+'\n</urlset>\n'
    (ROOT/'sitemap.xml').write_text(xml,encoding='utf-8')

for lang in LANGS:
    # Preserve the editorial three-language listing, including SPONTÁN.
    # Legacy generator can only regenerate a missing listing, never replace its newer source.
    out = ROOT / (f'{lang}/fotokiallitasok.html' if lang != 'hu' else 'fotokiallitasok.html')
    if not out.exists() or 'ex-grid' not in out.read_text(encoding='utf-8'):
        listing(lang)
    for ex in DATA: page(ex,lang)
redirects(); sitemap()
# Keep shared VIPACH navigation on regenerated archive pages.
import runpy
runpy.run_path(str(ROOT / 'tools/render_club_editorial.py'))
print('Generated two-exhibition archive in HU/EN/DE with artists, domains and legacy URLs.')
