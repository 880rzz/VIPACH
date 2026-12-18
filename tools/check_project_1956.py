from html import unescape
from pathlib import Path
import re, json
from urllib.parse import urljoin
from project_1956 import PAGE, ARCHIVE, LEGACY, ASSETS, WIX_BLOG, COVER, COVER_COPY, SOCIAL_IMAGE, SOCIAL_DIMS, COPY, ORIGINAL, PRESS, PROGRAMME, COMMUNITY, PIANO
from vfn_project import PAGE as VFN_PROJECT_PAGE
from legacy_redirects import route_map
from render_club_editorial import file, href, menu_pages, gallery_file

assert route_map()[LEGACY.lstrip("/")+"/index.html"] == "https://vipach.at/"+PAGE
for lang,c in COPY.items():
    base='https://vipach.at'+href(lang,PAGE)
    html=file(lang,PAGE).read_text()
    main=re.search(r'<main\b[^>]*>(.*?)</main>',html,re.S)[1]
    assert [COVER, *ASSETS]==re.findall(r'<img src="(?:\./|\.\./)(images/projects/[^"]+)"',main)
    assert re.search(r'class="hero club-hero vip-project-hero".*?wix-1956-cover.webp.*?</section>',main,re.S)
    assert main.count('<figure>')==3 and main.count('<figcaption>')==6 and main.count('<blockquote')==2 and 'class="vip-project-photos"' in main
    assert c['title'] in unescape(main) and c['byline'] in unescape(main)
    assert re.search(r'id="new-york".*?id="workshop".*?id="premiere".*?id="marcell".*?bemutato.webp.*?<blockquote.*?id="photos".*?id="sources"',main,re.S)
    assert re.search(r'id="sources".*?<ul role="list">',main,re.S)
    assert "project-photo-editorial-20261128" in html
    assert all(x in main for x in (ORIGINAL[lang],PRESS,PROGRAMME,ARCHIVE,WIX_BLOG[lang]))
    assert all(x not in html for x in ('@gmail.com','?e=','<iframe','<video'))
    schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)[1])
    social = 'https://vipach.at/'+SOCIAL_IMAGE
    w,h=SOCIAL_DIMS
    for attr, tags in (
        ('property', {'og:type':'article', 'og:image':social, 'og:image:type':'image/jpeg',
                      'og:image:width':str(w), 'og:image:height':str(h), 'og:image:alt':COVER_COPY[lang][0]}),
        ('name', {'twitter:card':'summary_large_image', 'twitter:image':social, 'twitter:image:alt':COVER_COPY[lang][0]}),
    ):
        for name, expected in tags.items():
            metas=re.findall(r'<meta\b(?=[^>]*'+attr+'="'+re.escape(name)+r'")[^>]*>',html)
            assert len(metas)==1 and unescape(re.search(r'content="([^"]*)"',metas[0])[1])==expected, (lang,name)
    assert schema['image']==social
    assert schema['@type']=='Article' and schema['url']==base and schema['datePublished']=='2026-11-27'
    for page in menu_pages:
        h=file(lang,page).read_text()
        menu=re.search(r'<nav class="nav-links vip-nav-main".*?</nav>',h,re.S)[0]
        projects=re.findall(r'<details\b.*?</details>',menu,re.S)[2]
        assert c['nav'][0] in projects
        assert [urljoin('https://vipach.at'+href(lang,page),u) for u in re.findall(r'href="([^"]+)"',projects)]==['https://vipach.at'+href(lang,gallery_file),base,'https://vipach.at'+href(lang,VFN_PROJECT_PAGE),COMMUNITY,PIANO], (lang,page)
print('PASS: one translated project article, three scoped images and four exact project links and the digital gallery on all content pages.')

# The project’s editorial spread must not spill onto other club pages.
project_css = (Path(__file__).resolve().parent.parent / 'css/vipach-project.css').read_text()
for loc in COPY:
    for page in menu_pages:
        assert ('vipach-project.css' in file(loc,page).read_text()) == (page == PAGE)
assert '--project-rail: 78rem;' in project_css
assert '--project-gutter: 16px;' in project_css
assert '@media screen and (max-width: 980px)' in project_css
assert 'object-fit: contain;' in project_css

# The VFN menu points to one editorial page per locale, not a second version
# of the same campaign. Both attributable reports remain linked locally.
from vfn_project import COPY as VFN_COPY, INSTAGRAM as VFN_INSTAGRAM, JUNE_REPORT as VFN_JUNE_REPORT, TITLE as VFN_TITLE
from xml.etree import ElementTree

sitemap = ElementTree.parse("sitemap.xml")
sitemap_locations = {e.text for e in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
for lang, c in VFN_COPY.items():
    expected = 'https://vipach.at' + href(lang, VFN_PROJECT_PAGE)
    assert expected in sitemap_locations
    html = file(lang, VFN_PROJECT_PAGE).read_text()
    main = re.search(r'<main\b[^>]*>(.*?)</main>',html,re.S)[1]
    assert main.count('<h1>')==1 and VFN_TITLE in unescape(main)
    assert all(c[key] in unescape(re.sub(r'<[^>]+>', '', main)) for key in ('lead','story','fundraising'))
    assert all(main.count(link)==1 for link in (VFN_JUNE_REPORT,VFN_INSTAGRAM))
    assert re.search(r'<a [^>]+href="'+re.escape(VFN_INSTAGRAM)+r'"[^>]+data-vip-external[^>]*>',main)
    assert not re.search(r'<(?:iframe|img|video|script)\b',main)
    assert not re.search(r'<(?:script|link)\b[^>]*https://(?:www\.)?instagram\.com',html)
    assert f'<link rel="canonical" href="{expected}">' in html
    assert all(f'hreflang="{tag}" href="https://vipach.at{href(other,VFN_PROJECT_PAGE)}"' in html
               for tag,other in (('hu','hu'),('de-AT','de'),('en','en'),('x-default','en')))
    article = json.loads(re.search(r'<script type="application/ld\+json"[^>]*>(.*?)</script>',html,re.S)[1])
    assert article['@type']=='Article' and article['citation']==[VFN_JUNE_REPORT,VFN_INSTAGRAM]
print('PASS: VFN project across three locales, sources, canonical/hreflang/sitemap, no third-party media.')
