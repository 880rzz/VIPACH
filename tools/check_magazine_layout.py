"""Layout parity for the SPONTÁN-inspired VIPACH community publishing surface."""
from html import unescape
import re
from render_club_editorial import D, R, file, homepage, layout, menu_pages, opening, service_asset, story_chapters

for locale, strings in D['localized'].items():
    for page in menu_pages:
        path = file(locale, page)
        markup = path.read_text()
        assert markup == service_asset(layout(story_chapters(markup, locale, page), locale, page), locale, page), (locale, page, 'story copy must be idempotent')
        assert markup == service_asset(layout(markup, locale, page), locale, page), (locale, page)
        css = re.search(r'<link rel="stylesheet" href="([^"]*club\.css)\?', markup)[1]
        assert (path.parent / css).resolve() == R / 'css/club.css', (locale, page, css)
        source = re.search(r'<link rel="stylesheet" href="([^"]*spontan-editorial\.css)\?v=vipach-mobile-20261126', markup)[1]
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
    assert opening_section.index('Magnum Photos') < opening_section.index('bemutatkozas.html#origin-story') < opening_section.index('<video ')
    assert 'bemutatkozas.html#origin-story' in opening_section
    about = file(locale, 'bemutatkozas.html').read_text()
    assert about.count('id="origin-story"') == 1 and 'https://www.magyariskola.at/tortenetunk' in about
    assert 'vmfa.museum/exhibitions/' in about
    assert opening[locale][1] in unescape(opening_section)
    assert opening_section.index('href="#join"') < opening_section.index('Magnum Photos')
    assert opening_section.count('<video ') == 1
    assert '<video controls playsinline preload="none" width="1280" height="720"' in opening_section
    assert 'autoplay' not in opening_section
    assert 'aria-describedby="vipach-film-visual-description"' in opening_section
    alternative = re.search(r'<p id="vipach-film-visual-description" hidden>([^<]+)</p>', opening_section)
    assert alternative and 'VIPACH' in alternative[1], locale
    assert opening_section.index('</video>') < alternative.start() < opening_section.index('</figure>'), locale
    assert '<figcaption' not in opening_section and '<details' not in opening_section
    assert opening_section.endswith('</figure>'), locale

    assert re.search(r'poster="(?:\./|\.\./)vipach-film-poster\.webp"', opening_section)
    assert re.search(r'<source src="(?:\./|\.\./)vipach-web\.mp4" type="video/mp4">', opening_section)
    feature = body.split('id="featured-exhibitions"',1)[1].split('</section>',1)[0]
    assert feature.count('<article class="vip-exhibition-card">') == 3, locale
    assert re.findall(r'<img class="vip-exhibition-cover" src="[^"]*/exhibition-covers/([a-z-]+)-(?:2025-|2026-)?cover[.]webp" width="(800|1000)" height="([0-9]+)" alt="" loading="lazy" decoding="async">', feature) == [
        ('spontan', '800', '800'), ('eletem-kepe', '1000', '888'), ('as-i-like-it-austria', '1000', '1000')
    ], locale
    prefix = 'https://exhibition.vipach.at/' + ('' if locale == 'en' else locale + '/')
    assert re.findall(r'href="(https://exhibition.vipach.at/[^"]+)"', feature) == [
        prefix + slug + '/' for slug in ('spontan-2026', 'eletem-kepe', 'as-i-like-it-austria')
    ], locale
    assert body.index('vip-opening-title') < body.index('id="featured-exhibitions"') < body.index('id="learn"')
    assert body.index('id="learn"') < body.index('id="stories"') < body.index('id="join"')
print('PASS: story-first homepage and shared editorial layout on 45 English, German and Hungarian pages.')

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
for loc in D['localized']:
    home = file(loc, 'index.html').read_text()
    wa = re.findall(r'<a class="vipach-wa" [^>]*>', home)
    assert len(wa) == 1 and 'aria-label=' in wa[0] and 'href="https://wa.me/' in wa[0], loc

assert 'img,body video' in links_css and 'border-radius:5px!important' in links_css
