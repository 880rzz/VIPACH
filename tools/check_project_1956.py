from html import unescape
from pathlib import Path
import re, json
from urllib.parse import urljoin
from project_1956 import PAGE, ARCHIVE, LEGACY, ASSETS, COPY, ORIGINAL, PRESS, PROGRAMME, COMMUNITY, PIANO, VFN
from legacy_redirects import route_map
from render_club_editorial import file, href, menu_pages

assert route_map()[LEGACY.lstrip("/")+"/index.html"] == "https://vipach.at/"+PAGE
for lang,c in COPY.items():
    base='https://vipach.at'+href(lang,PAGE)
    html=file(lang,PAGE).read_text()
    main=re.search(r'<main\b[^>]*>(.*?)</main>',html,re.S)[1]
    assert [str(i) for i in ASSETS]==re.findall(r'<img src="(?:\./|\.\./)(images/projects/[^"]+)"',main)
    assert main.count('<figure>')==3 and main.count('<figcaption>')==3 and 'class="vip-project-photos"' in main
    assert c['title'] in unescape(main) and c['byline'] in unescape(main)
    assert re.search(r'id="new-york".*?id="workshop".*?id="premiere".*?id="photos".*?id="sources"',main,re.S)
    assert all(x in main for x in (ORIGINAL,PRESS,PROGRAMME,ARCHIVE))
    assert all(x not in html for x in ('@gmail.com','?e=','<iframe','<video'))
    schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)[1])
    assert schema['@type']=='Article' and schema['url']==base and schema['datePublished']=='2026-11-27'
    for page in menu_pages:
        h=file(lang,page).read_text()
        menu=re.search(r'<nav class="nav-links vip-nav-main".*?</nav>',h,re.S)[0]
        projects=re.findall(r'<details\b.*?</details>',menu,re.S)[3]
        assert c['nav'][0] in projects
        assert [urljoin('https://vipach.at'+href(lang,page),u) for u in re.findall(r'href="([^"]+)"',projects)]==[base,COMMUNITY,PIANO,VFN], (lang,page)
print('PASS: one translated project article, three scoped images and four exact project links on all content pages.')
