"""Layout parity for the SPONTÁN-inspired VIPACH community publishing surface."""
from html import unescape
from urllib.parse import urljoin, urlsplit
from home_sections import COPY, IDS, DRAWINGS
import json
from vfn_project import PAGE as VFN_PROJECT_PAGE, JUNE_REPORT as VFN_JUNE_REPORT, INSTAGRAM as VFN_INSTAGRAM
import re
from render_club_editorial import COMMUNITY_ARCHIVE_ALBUMS, D, R, blog_history, ex, file, homepage, href, layout, menu_pages, opening, service_asset, story_chapters

for locale, strings in D['localized'].items():
    for page in menu_pages:
        path = file(locale, page)
        markup = path.read_text()
        assert markup == service_asset(layout(story_chapters(markup, locale, page), locale, page), locale, page), (locale, page, 'story copy must be idempotent')
        assert markup == service_asset(layout(markup, locale, page), locale, page), (locale, page)
        css = re.search(r'<link rel="stylesheet" href="([^"]*club\.css)\?', markup)[1]
        assert (path.parent / css).resolve() == R / 'css/club.css', (locale, page, css)
        source = re.search(r'<link rel="stylesheet" href="([^"]*spontan-editorial\.css)\?v=exhibition-layout-20261128', markup)[1]
        assert (path.parent / source).resolve() == R / 'css/spontan-editorial.css'
        assert '<strong>' in markup.split('<main',1)[1].split('</main>',1)[0], (locale,page)
        main_tag = re.search(r'<main\b[^>]+>', markup)[0]
        assert 'id="main"' in main_tag and 'tabindex="-1"' in main_tag and 'href="#main"' in markup, (locale,page)
        assert markup.count('vip-editorial') == 1, (locale, page)
        for block in re.findall(r'<section class="club-block.*?</section>', markup, re.S):
            assert block.count('vip-chapter-content') == 1, (locale, page)
    home = file(locale, 'index.html').read_text()
    body = re.search(r'<main\b[^>]*>(.*?)</main>', home, re.S)[1]
    assert body == layout('<head></head><main>'+homepage(locale, strings)+'</main>', locale, 'index.html').split('<main class="vip-editorial">',1)[1].removesuffix('</main>')
    opening_section = body.split('</section>', 1)[0].replace('<strong>','').replace('</strong>','')
    assert body.startswith('<section class="vip-opening"')
    story = D['originStory'][locale]
    assert 'Magnum Photos' in opening_section and 'Robert Cap' in opening_section
    assert 'Vienna Photo Art & Creative Hub' in unescape(opening_section)
    assert '<i lang="sa-Latn">vipac</i> (<span lang="sa">विपच्</span>)' in opening_section
    assert story['homeLead'] in unescape(opening_section) and story['nameOriginHtml'] in opening_section
    assert opening_section.index('<figure class="vip-opening-film">') < opening_section.index('Magnum Photos') < opening_section.index('bemutatkozas.html#origin-story')
    assert 'bemutatkozas.html#origin-story' in opening_section
    about = file(locale, 'bemutatkozas.html').read_text()
    assert about.count('id="origin-story"') == 1 and 'https://www.magyariskola.at/tortenetunk' in about
    assert 'vmfa.museum/exhibitions/' in about
    assert opening[locale][1] in unescape(opening_section)
    assert opening_section.index('events.html#join') < opening_section.index('Magnum Photos')
    assert '<video' not in opening_section
    assert '<button class="vip-film-enable" type="button" hidden aria-describedby="vip-film-notice"' in opening_section
    assert opening_section.count('<iframe') == 1
    assert re.search(r'<template><iframe\b(?:(?!\bsrc=)[^>])*referrerpolicy="strict-origin-when-cross-origin"[^>]*></iframe></template>', opening_section)
    assert 'data-embed="https://www.youtube-nocookie.com/embed/Yl-cWe3HSBM?' in opening_section
    assert 'www.youtube.com/watch?v=Yl-cWe3HSBM' in opening_section
    assert 'i.ytimg.com' not in opening_section
    assert 'class="vip-film-disable" hidden' in opening_section and 'autoplay=' not in opening_section
    assert '<figcaption' not in opening_section and '<details' not in opening_section
    assert re.match(r'<section class="vip-opening" aria-labelledby="vip-opening-title"><figure class="vip-opening-film">',opening_section),locale
    assert opening_section.index('</figure>') < opening_section.index('<h1'),locale
    assert re.search(r'</header>\s*<main\b[^>]*><section class="vip-opening"',home),locale

    assert '<img' not in opening_section and 'vip-film-poster' not in opening_section
    assert 'adatvedelem.html#youtube-video' in opening_section
    assert opening_section.index('<figure class="vip-opening-film">') < opening_section.index(COPY[locale]['how'])
    assert opening_section.index('<figure class="vip-opening-film">') < opening_section.index(COPY[locale]['meet'].split('.')[0])
    assert opening_section.index('<figure class="vip-opening-film">') < opening_section.index(COPY[locale]['activities'].split('.')[0])
    first, directory = body.split('</section>', 1)
    assert directory.startswith('<section class="vip-home-directory"') and directory.endswith('</section>')
    assert re.search(r'</main>\s*<footer\b', home)
    assert directory.count('<section ') == 1 and '<video' not in directory and '<iframe' not in directory
    tiles = re.findall(r'<a class="vip-home-tile" data-topic="([^"]+)" href="([^"]+)"[^>]*>(.*?)</a>', directory, re.S)
    assert tuple(t[0] for t in tiles) == IDS, (locale, tiles)
    assert [urljoin('https://vipach.at'+href(locale,''), t[1]) for t in tiles] == [
        'https://vipach.at'+href(locale,'magyar-fotografusok.html'),
        ex[locale],
        'https://vipach.at'+href(locale,'events.html'),
        D['blog'][locale]['category'], blog_history[locale][1],
        'https://vipach.at'+href(locale,'kapcsolat.html'),
    ], locale
    for (key, url, content), title, desc in zip(tiles, COPY[locale]['labels'], COPY[locale]['descriptions'], strict=True):
        assert DRAWINGS[key] in content and content.count('<svg') == (2 if url.startswith('https://') else 1)
        assert ('vip-tile-arrow' in content) == url.startswith('https://'), (locale,key)
        assert 'viewBox="0 -24 160 160" width="160" height="160"' in content
        assert title in unescape(content) and desc in unescape(content), (locale,key)
        assert 'aria-hidden="true"' in content and '<img ' not in content
    calendar = file(locale, 'events.html').read_text().split('<main',1)[1].split('</main>',1)[0]
    assert calendar.index('id="calendar"') < calendar.index('id="join"')
    assert set(D['channels'].values()) <= set(re.findall(r'href="([^"]+)"', calendar))
    assert 'kapcsolat.html?topic=event#inquiry' in calendar
print('PASS: film-first homepage and shared editorial layout on 39 English, German and Hungarian pages.')

css = (R / 'css/spontan-editorial.css').read_text()
assert 'Georgia' in css and '@font-face' not in css
assert '--vip-h1: clamp(1.875rem,1.48rem + 1.75vw,2.75rem)' in css
assert '--vip-h2: clamp(1.375rem,1.19rem + .8vw,1.875rem)' in css
assert 'font-size:var(--vip-h1)' in css and 'font-size:var(--vip-h2)' in css

links_css = (R / 'css/public-links.css').read_text()
assert 'data:image/svg+xml' in links_css and '--vip-external-arrow' in links_css
assert '--vip-whatsapp-mark' in links_css and 'mask:var(--vip-whatsapp-mark)' in links_css
assert 'color:#fff!important;background:var(--vip-link-gold)' in links_css
assert 'a.btn,button.btn{border-radius:5px!important}' in links_css
assert 'text-decoration:none!important' in links_css
assert 'main a[data-vip-external]:not(:has(img))::after' in links_css
assert '[href^=' not in links_css, 'Arrows must never be inferred from the URL shape'
archive_paths = {'/photos/vipach/albums/'+album_id for album_id, _, _ in COMMUNITY_ARCHIVE_ALBUMS}
assert len(archive_paths) == len(COMMUNITY_ARCHIVE_ALBUMS)
for loc in D['localized']:
    for page in menu_pages:
        source = file(loc, page).read_text()
        main_start, markup, main_end = re.split(r'<main\b[^>]*>|</main>', source, maxsplit=2)
        assert 'data-vip-external' not in main_start + main_end, (loc,page)
        for tag, body in re.findall(r'(<a\b[^>]*\bdata-vip-external\b[^>]*>)(.*?)</a>', markup, re.S):
            url = urlsplit(re.search(r'\bhref="([^"]+)"',tag)[1])
            archive_link = (page == 'events.html' and url.netloc == 'www.flickr.com'
                            and url.path in archive_paths and not (url.query or url.fragment))
            official_vfn_source = page == VFN_PROJECT_PAGE and url.geturl() in (VFN_JUNE_REPORT, VFN_INSTAGRAM)
            assert url.scheme == 'https' and (archive_link or official_vfn_source or url.hostname in ('exhibition.vipach.at','business.vipach.at','photostudio.vipach.at','chat.whatsapp.com','calendar.google.com','blog.banhalmi.art','1956.vipach.at','rolunk.at','www.kozpontiszovetseg.at','www.korosiprogram.hu')), (loc,page,tag)
            assert not re.search(r'<img\b|partner-mark-link',tag+body), (loc,page,tag)
    # One primary internal action, two plain navigation surfaces and carefully selected exits.
    assert file(loc, 'photostudio.html').read_text().count('data-vip-external') == 1
    assert file(loc, 'kapcsolat.html').read_text().count('data-vip-external') == 2
    events = file(loc, 'events.html').read_text()
    archive = re.search(r'<section class="club-block" id="community-photo-archive".*?</section>', events, re.S)[0]
    archive_urls = re.findall(r'<a\b[^>]*href="(https://www\.flickr\.com/[^"]+)"[^>]*data-vip-external', archive)
    archive_schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', archive, re.S)[1])
    assert events.count('data-vip-external') == 3 + len(archive_paths)
    assert archive.count('https://www.flickr.com/photos/vipach/albums/') == 2 * len(archive_paths)
    assert not re.search(r'https://www\.flickr\.com/photos/vipach/albums/[0-9]+', events.replace(archive, '', 1))
    assert {urlsplit(url).path for url in archive_urls} == archive_paths
    assert [item['item']['url'] for item in archive_schema['itemListElement']] == archive_urls
    assert [item['item']['creditText'] for item in archive_schema['itemListElement']] == [credit for _, _, credit in COMMUNITY_ARCHIVE_ALBUMS]
    assert not re.search(r'<(?:img|iframe)\b', archive), (loc, 'photo archive must not embed external media or children’s photos')
    assert file(loc, 'index.html').read_text().count('vip-tile-arrow') == 3
assert '.vip-editorial .vip-opening .vip-opening-grid { border-block-start:' in css
assert '--vip-ed-measure:64ch' in css
for loc in D['localized']:
    home = file(loc, 'index.html').read_text()
    wa = re.findall(r'<a class="vipach-wa" [^>]*>', home)
    assert len(wa) == 1 and 'aria-label=' in wa[0] and 'href="https://wa.me/' in wa[0], loc

assert 'img,body video' in links_css and 'border-radius:5px!important' in links_css

assert "main.vip-editorial :is(a,button).btn" in css and "border:1px solid var(--accent,#765812)" in css
assert ".vip-link-end" in css and "white-space:nowrap;overflow-wrap:normal;word-break:normal" in css

# Exhibition geometry is shared by the club, without narrowing the mobile player
# or changing the established routes and DOM asserted above.
for token in (
    '--ex-rail: 1500px;',
    '--ex-rail: 1740px;',
    '--ex-gutter: clamp(20px, 4vw, 72px);',
    '--ex-gutter: 20px;',
    '--ex-gap: clamp(1.45rem, 5vw, 5.75rem);',
    'max-inline-size: 64ch;',
    '@media screen and (max-width: 980px)',
    '@media screen and (max-width: 680px)',
):
    assert token in css, ('Missing Exhibition layout contract', token)
