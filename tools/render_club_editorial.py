from pathlib import Path
from club_nav_copy import NAV_COPY
from club_consent import place_in_footer
from html import escape as e
from vipach_highlights import highlight
from vipach_roots import content as roots_gallery
import project_1956
import vfn_project
from heritage_exhibitions import editorial_note, venues_for
from heritage_featured import FEATURED, additional_work, featured_work, portrait_source
from home_sections import COPY as HOME_COPY, tile_grid
from render_public_links import css_path as public_links_css_path
from posixpath import dirname, relpath
from urllib.parse import quote, urljoin, urlsplit, urlunsplit
import json,re

R=Path(__file__).resolve().parents[1]; D=json.loads((R/'data/club-editorial.json').read_text())
roster_path=R/'data/hungarian-photographers.json'
roster=sorted(json.loads(roster_path.read_text())['photographers'],key=lambda r:r.get('birthDate',r['dates'][:4]))
image_path=R/'data/heritage-images.json'
image_data=json.loads(image_path.read_text())['images'] if image_path.exists() else {}

calendar=json.loads((R/'data/events-calendar.json').read_text())
gallery=json.loads((R/'data/digital-gallery-vienna.json').read_text())
biz=json.loads((R/'data/business-bridge.json').read_text())
contact_config=json.loads((R/'data/community-contact.json').read_text())
B='https://vipach.at'; lang={'hu':'hu','en':'en','de':'de-AT'}
from entity_identity import canonicalize_schema, VIPACH_ORG_ID as CLUB_ORG_ID, VIPACH_WEB_ID as CLUB_WEB_ID
major=['fotoklub.html','bemutatkozas.html','magyar-fotografusok.html','media-megjelenesek.html','events.html','kapcsolat.html']
from legacy_redirects import EXHIBITION_HOME as ex
portfolio={'hu':'https://www.banhalmiphotography.com/hu/','en':'https://www.banhalmiphotography.com/','de':'https://www.banhalmiphotography.com/de-at/'}
forigin='https://www.kozpontiszovetseg.at/'
origin_school='https://www.magyariskola.at/'
org_description={'hu': 'Nyitott fotóklub Bécsben és Budapesten, magyar gyökerekkel. A fő közös nyelv az angol; a németet és a magyart is használjuk.', 'en': 'An open photography club in Vienna and Budapest with Hungarian roots. English is our main shared language; we also use German and Hungarian.', 'de': 'Ein offener Fotoclub in Wien und Budapest mit ungarischen Wurzeln. Englisch ist unsere gemeinsame Hauptsprache; wir verwenden auch Deutsch und Ungarisch.'}
LANGUAGE_ENTITIES=[{'@type': 'Language', 'name': 'English', 'alternateName': 'en'}, {'@type': 'Language', 'name': 'German', 'alternateName': 'de'}, {'@type': 'Language', 'name': 'Hungarian', 'alternateName': 'hu'}]
gallery_file='digital-gallery-vienna.html'
event_albums_url='https://www.flickr.com/photos/vipach/albums/'
studio_base='https://photostudio.vipach.at/'
studio_label={'hu':'Képszerkesztő · Photostudio','en':'Photo editor · Photostudio','de':'Bildbearbeitung · Photostudio'}
event_albums_label={"hu":"Eseményfotók","en":"Event photo albums","de":"Veranstaltungsfotos"}
blog_history={
 'hu':('Fotótörténelem','https://blog.banhalmi.art/blog/categories/fototortenelem'),
 'en':('Photography History','https://blog.banhalmi.art/en/blog/categories/photography-history'),
 'de':('Fotogeschichte','https://blog.banhalmi.art/de/blog/categories/fotogeschichte')
}
city_name={'hu': 'Bécs', 'en': 'Vienna', 'de': 'Wien'}
school_label={'hu':'Bécsi Magyar Iskola','en':'Vienna Hungarian School','de':'Ungarische Schule Wien'}
federation_label={'hu':'Központi Szövetség','en':'Central Federation','de':'Zentralverband'}
def pref(l):return '' if l=='hu' else '/'+l
def file(l,p):return R/href(l,p).lstrip('/')
def href(l,p):
 if l=='hu' and p in ('','index.html'):return '/hu/'+p
 return pref(l)+'/'+p
def ext(url,label,kind='club-inline',fallback_lang=None,*,strong_external=False,new_tab=False):
 language=f' hreflang="{fallback_lang}"' if fallback_lang else ''
 label_html=e(label)
 if fallback_lang:
  words=label.rsplit(maxsplit=1)
  caption=(e(words[0])+' ') if len(words)==2 else ''
  label_html=(caption+'<span class="vip-link-end">'+e(words[-1])+'&#160;'
              +f'<span lang="{fallback_lang}">({fallback_lang.upper()})</span></span>')
 if strong_external and (urlsplit(url).scheme != 'https' or urlsplit(url).hostname in {'vipach.at','www.vipach.at'}):
  raise ValueError('Editorial arrows require an external HTTPS destination')
 intent=' data-vip-external' if strong_external else ''
 target=' target="_blank"' if new_tab else ''
 return f'<a class="{kind}" href="{e(url,quote=True)}" rel="noopener noreferrer"{target}{language}{intent}>{label_html}</a>'
def head(title,text,p,l):
 c=B+href(l,'' if p=='index.html' else p); default=B+href('en','' if p=='index.html' else p)
 return f'<link rel="canonical" href="{c}">'+''.join(f'<link rel="alternate" hreflang="{lang[k]}" href="{B+href(k,"" if p=="index.html" else p)}">' for k in ('en','de','hu'))+f'<link rel="alternate" hreflang="x-default" href="{default}">'
def setmeta(s,p,t,desc,l,new=False):
 title=e(t+' | VIPACH'); text=e(desc,quote=True)
 s=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',s,count=1,flags=re.S)
 def change(tag):
  if re.search(r'\b(?:name="description"|property="og:description")',tag):return re.sub(r'content="[^"]*"',f'content="{text}"',tag)
  if 'property="og:title"' in tag:return re.sub(r'content="[^"]*"',f'content="{title}"',tag)
  if (new or p=='index.html') and 'property="og:url"' in tag:
   web_url=B+href(l,'' if p=='index.html' else p)
   return re.sub(r'content="[^"]*"',f'content="{web_url}"',tag)
  return tag
 s=re.sub(r'<meta[^>]+>',lambda m:change(m[0]),s)
 if p=='fotoklub.html':
  url=B+href(l,p)
  schema={'@context':'https://schema.org','@graph':[{'@type':'WebPage','@id':url+'#webpage','url':url,'name':t,'description':desc,'inLanguage':lang[l],'about':{'@id':CLUB_ORG_ID}},{'@type':'Organization','@id':CLUB_ORG_ID,'name':'VIPACH','url':B+'/','areaServed':[{'@type':'City','name':city_name[l]},{'@type':'City','name':'Budapest'}]}]}
  s=re.sub(r'<script type="application/ld\+json">.*?</script>','',s,flags=re.S)
  s=s.replace('</head>','<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False)+'</script></head>',1)
 s=re.sub(r'<link(?=[^>]*(?:rel="canonical"|hreflang=))[^>]*>','',s)
 s=s.replace('</head>',head(t,desc,p,l)+'</head>',1)
 if new or p==gallery_file:
  s=re.sub(r'<script type="application/ld\+json">.*?</script>','',s,flags=re.S)
  s=s.replace('</head>',f'<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':('WebPage' if p==gallery_file else 'CollectionPage'),'@id':B+href(l,p)+'#webpage','url':B+href(l,p),'name':t,'description':desc,'inLanguage':lang[l],'publisher':{'@id':CLUB_ORG_ID}},ensure_ascii=False).replace('<','\\u003c')+'</script></head>')
 if p==vfn_project.PAGE:
  url=B+href(l,p)
  schema={'@context':'https://schema.org','@type':'Article','@id':url+'#article',
          'url':url,'headline':t,'description':desc,'inLanguage':lang[l],
          'publisher':{'@id':CLUB_ORG_ID},'citation':[vfn_project.JUNE_REPORT,vfn_project.INSTAGRAM]}
  s=re.sub(r'<script type="application/ld\+json">.*?</script>','',s,flags=re.S)
  s=re.sub(r'<meta (?=[^>]*property="og:type")[^>]*>', '<meta property="og:type" content="article">',s,count=1)
  s=s.replace('</head>','<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')+'</script></head>',1)
 if p==project_1956.PAGE:
  url=B+href(l,p)
  social_image=B+'/'+project_1956.SOCIAL_IMAGE
  social_alt=e(project_1956.COVER_COPY[l][0],quote=True)
  width,height=project_1956.SOCIAL_DIMS
  social_og={'og:type':'article','og:image':social_image,'og:image:type':'image/jpeg','og:image:width':width,'og:image:height':height,'og:image:alt':social_alt}
  social_twitter={'twitter:card':'summary_large_image','twitter:image':social_image,'twitter:image:alt':social_alt}
  social_keys='|'.join(re.escape(k) for k in (social_og|social_twitter))
  s=re.sub(r'<meta(?=[^>]*(?:name|property)="(?:'+social_keys+r')")[^>]*>','',s)
  social=''.join(f'<meta property="{k}" content="{v}">' for k,v in social_og.items())
  social+=''.join(f'<meta name="{k}" content="{v}">' for k,v in social_twitter.items())
  s=s.replace('</head>',social+'</head>',1)
  schema={'@context':'https://schema.org','@type':'Article','@id':url+'#article','url':url,'headline':t,'description':desc,'datePublished':'2026-11-27','inLanguage':lang[l],'image':social_image,'author':{'@type':'Person','name':'Norbert Bánhalmi' if l!='hu' else 'Bánhalmi Norbert'},'publisher':{'@id':CLUB_ORG_ID},'citation':[project_1956.ORIGINAL[l],project_1956.PRESS,project_1956.PROGRAMME,project_1956.ARCHIVE,project_1956.WIX_BLOG[l]]}
  s=re.sub(r'<script type="application/ld\+json">.*?</script>','',s,flags=re.S)
  s=s.replace('</head>','<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')+'</script></head>',1)
 return s
menu_groups = {
 'hu': ('Közösség', 'Programok', project_1956.COPY['hu']['nav'][0], 'Olvasnivaló'),
 'en': ('Community', 'Events', project_1956.COPY['en']['nav'][0], 'Explore'),
 'de': ('Community', 'Veranstaltungen', project_1956.COPY['de']['nav'][0], 'Lesestoff'),
}
menu_events = {'hu':'Programnaptár','en':'Events calendar','de':'Veranstaltungskalender'}
menu_exhibitions = {'hu':'Kiállításaink','en':'Our exhibitions','de':'Unsere Ausstellungen'}
menu_aria = {'hu':'Fő navigáció','en':'Main navigation','de':'Hauptnavigation'}
language_aria = {'hu':'Oldal nyelve','en':'Site language','de':'Seitensprache'}
language_names = {'en':'English','de':'Deutsch','hu':'Magyar'}
menu_pages = (
 'index.html','fotoklub.html','bemutatkozas.html','magyar-fotografusok.html',
 'media-megjelenesek.html','events.html','kapcsolat.html',gallery_file,'photostudio.html',
 'impresszum.html','adatvedelem.html','ai-trust.html',project_1956.PAGE,vfn_project.PAGE,
)
def menu_url(l,p,url):
 # Keep navigation portable between the canonical domain and the Pages project preview.
 u=urlsplit(url)
 if not u.path.startswith('/') or u.netloc:return url
 path=relpath(u.path,dirname(href(l,p)))
 path=('./' if not path.startswith('.') else '')+path
 if u.path.endswith('/') and not path.endswith('/'):path+='/'
 return urlunsplit(('', '', path, u.query, u.fragment))

def menu_markup(l,p):
 c=D['localized'][l]
 titles=dict(zip(major,[*c['labels'][:2],*c['labels'][3:-1],calendar['localized'][l]['nav'],c['labels'][-1]],strict=True))
 copy=NAV_COPY[l]
 labels=project_1956.COPY[l]['nav']
 descriptions=iter((*copy['items'][:8], *labels[3::2], *copy['items'][8:]))
 def text(label, description):
  return f'<span class="vip-nav-copy"><span class="vip-nav-name">{e(label)}</span><small class="vip-nav-description">{e(description)}</small></span>'
 def item(target,label=None,bullet=True,source_lang=None,primary=False,new_tab=False,description=None):
  external=target.startswith('https://')
  url=target if external else menu_url(l,p,href(l,target))
  current=' aria-current="page"' if not external and target==p else ''
  rel=' rel="noopener noreferrer"' if external else ''
  if new_tab:rel+=' target="_blank"'
  if source_lang and source_lang!=l:rel+=f' hreflang="{source_lang}"'
  css='vip-nav-sub-link' if bullet else 'top-link vip-nav-direct'+(' vip-nav-row' if primary else '')
  mark='<span class="vip-nav-bullet" aria-hidden="true">•</span>' if bullet or primary else ''
  default_description=next(descriptions)
  link=f'<a class="{css}" href="{e(url,quote=True)}"{rel}{current}>{mark}{text(label or titles[target],description or default_description)}</a>'
  return f'<li>{link}</li>' if bullet else link
 journal={'en':'VIPACH Blog','de':'VIPACH-Blog','hu':'VIPACH blog'}[l]
 hist,history_url=blog_history[l]
 community=(item('fotoklub.html'),item('bemutatkozas.html'),item('magyar-fotografusok.html'),item(studio_base+'?lang='+l,studio_label[l]))
 events=(item('events.html',menu_events[l]),item(event_albums_url,event_albums_label[l]))
 exhibitions=item(ex[l],menu_exhibitions[l],bullet=False,primary=True,new_tab=True)
 status={'hu':'Tervezett','en':'Planned','de':'Geplant'}[l]
 gallery_item=item(gallery_file,f"{gallery['localized'][l]['nav']} · {status.lower()}")
 # Consume the existing copy in source order; arrange the finished links by year.
 film=item(project_1956.PAGE,labels[2])
 school=item(project_1956.COMMUNITY,labels[4],source_lang='hu')
 piano=item(project_1956.PIANO,labels[6],source_lang='hu')
 vfn_copy=vfn_project.COPY[l]
 vfn=item(vfn_project.PAGE,vfn_copy['nav'],description=vfn_copy['nav_description'])
 def year(number,*entries):
  return (f'<li class="vip-nav-year"><span aria-hidden="true">’{str(number)[-2:]}</span>'
          f'<span class="vishidden">{number}</span><ul>'+''.join(entries)+'</ul></li>')
 rows=(community,events,
  (year(2027,gallery_item),year(2026,film,vfn),year(2025,school,piano)),
  (item(D['blog'][l]['category'],journal),item(history_url,hist),item('media-megjelenesek.html')),
 )
 groups=[
  '<details class="vip-nav-group" name="vipach-navigation"><summary class="top-link vip-nav-summary vip-nav-row">'
  '<span class="vip-nav-plus" aria-hidden="true">+</span>'+text(label,description)+'</summary>'
  '<ul class="vip-nav-sub">'+''.join(items)+'</ul></details>'
  for label,description,items in zip(menu_groups[l],(*copy['groups'][:2],labels[1],*copy['groups'][3:]),rows,strict=True)
 ]
 groups.insert(2,exhibitions)
 contact=item('kapcsolat.html',bullet=False,primary=True)
 business=item(biz['localized'][l]['url'],'VIPACH for Business',bullet=False)
 return ''.join(groups)+contact+'<div class="vip-nav-business" role="group" aria-label="'+e(copy['heading'],quote=True)+'"><span class="vip-nav-business-label">'+e(copy['heading'])+'</span>'+business+'</div>'

def language_markup(l,p):
 locales=[]
 for k in ['en','de','hu']:
  if p=='index.html': dest=href(k,'')
  else:dest=href(k,p)
  dest=menu_url(l,p,dest)
  active=' aria-current="page"' if k==l else ''
  locales.append(f'<a href="{e(dest,quote=True)}" hreflang="{lang[k]}" lang="{lang[k]}" aria-label="{language_names[k]}"{active}>{k.upper()}</a>')
 return f'<nav class="language-links vip-language-nav" aria-label="{language_aria[l]}">'+''.join(locales)+'</nav>'

def replace_menu(s,l,p):
 home=e(menu_url(l,p,href(l,'')),quote=True)
 language=language_markup(l,p)
 # The inherited press page used an inline masthead without a menu button.
 if 'vip-compact-masthead' in s:
  orig=re.search(r'<header\b[^>]*>.*?</header>',s,re.S)
  src=re.search(r'<header\b[^>]*>.*?</header>',file(l,'bemutatkozas.html').read_text(),re.S)[0]
  s=s[:orig.start()]+src+s[orig.end():]
 if p=='media-megjelenesek.html' and '/css/style.css' not in s:
  # Press inherited an inline stylesheet that also styled the old compact header.
  s=s.replace('header,main,footer{','main,footer{').replace('}nav{','}main nav{').replace('}nav a{','}main nav a{')
  s=re.sub(r'(?<![-\w])header(?: img)?\{[^{}]*\}','',s)
  s=s.replace('.hero{padding:85px','.hero{display:block;min-height:0;padding:85px')
  stylesheet=menu_url(l,p,'/css/style.css')
  s=s.replace('<style>',f'<link rel="stylesheet" href="{stylesheet}"><style>',1)
 if 'js/main.js' not in s and p=='media-megjelenesek.html':
  script=menu_url(l,p,'/js/main.js')
  s=s.replace('</body>',f'<script src="{script}" defer></script></body>',1)
 def regular(m):
  h=m[0]
  toggle=re.search(r'<button class="menu-toggle"[^>]*>.*?</button>',h,re.S)
  if not toggle:raise ValueError(f'No mobile menu button: {l}/{p}')
  button=toggle[0]
  h=re.sub(r'<div class="vip-masthead-tools">.*?</div>','',h,count=1,flags=re.S)
  h=h.replace(button,'',1)
  tools='<div class="vip-masthead-tools">'+language+button+'</div>'
  h=re.sub(r'<nav\b[^>]*id="site-nav"[^>]*>.*?</nav>',
   lambda _:f'<nav class="nav-links vip-nav-main" id="site-nav" aria-label="{menu_aria[l]}">'+menu_markup(l,p)+'</nav>'+tools,h,count=1,flags=re.S)
  return re.sub(r'(<a class="brand" href=")[^"]*',lambda a:a[1]+home,h,count=1)
 return re.sub(r'<header\b[^>]*>.*?</header>',regular,s,count=1,flags=re.S)

def nav(s,l,p):
 s=replace_menu(s,l,p)
 program=menu_url(l,p,href(l,'events.html'))
 s=re.sub(r'<a href="https://www[.]magyariskola[.]at/event-details/fotoklub-2026"[^>]*>.*?</a>',lambda _: '<a href="'+e(program,quote=True)+'">'+e(menu_events[l])+'</a>',s,flags=re.S)
 s=re.sub(r'(src="[^"]*?/main[.]js)(?:\?[^"]*)?"',r'\1?v=vipach-masthead-archive-20261127"',s,count=1)
 s=re.sub(r'<link(?=[^>]*hreflang="x-default")[^>]*>',lambda m:re.sub(r'href="[^"]+"','href="'+B+href('en','' if p=='index.html' else p.replace('/index.html','/'))+'"',m[0]),s)
 return s

def rebase_markup(source, from_path, to_path):
 # Rewrite only local relative resource/anchor attributes for the two home
 # shells. Deep pages, outbound references, structured data and hashes stay put.
 def rebase(m):
  value=m[2]
  href_im=urlsplit(value)
  if href_im.scheme or href_im.netloc or value.startswith('/') or not href_im.path:return m[0]
  target=urljoin(from_path,value)
  rel=relpath(urlsplit(target).path,dirname(to_path))
  if not rel.startswith('.'):rel='./'+rel
  if urlsplit(target).path.endswith('/') and not rel.endswith('/'):rel+='/'
  u=urlsplit(target)
  return m[1]+urlunsplit(('', '', rel, u.query, u.fragment))+'"'
 return re.sub(r'(\b(?:href|src|poster)=")([^"]*)"',rebase,source)

def english_entry(s):
 s=rebase_markup(s,'/en/index.html','/index.html')
 entry=(R/'js/entry-language.js').read_text().strip()
 return s.replace('<title>','<script id="vipach-entry-language">'+entry+'</script><title>',1)

def migrate_hungarian_home():
 hu=file('hu','index.html')
 if hu.is_file():return
 old=(R/'index.html').read_text()
 if not re.search(r'<html\b[^>]*\blang="hu"',old):raise ValueError('Hungarian home source missing')
 old=re.sub(r'<script (?:src="/js/entry-language.js"|id="vipach-entry-language")>.*?</script>','',old,flags=re.S)
 old=rebase_markup(old,'/index.html','/hu/index.html')
 # The only old manual Hungarian-home query in the inherited footer.
 old=old.replace('href="../?lang=hu"','href="./"')
 hu.parent.mkdir(exist_ok=True)
 hu.write_text(old)

def hero(c,title,lead,links='',time=False):
 return '<section class="hero club-hero"><div class="wrap hero-content"><span class="eyebrow">Vienna Photo Art &amp; Creative Hub</span><h1>'+e(title)+'</h1><p class="lead">'+e(lead)+'</p>'+('<p class="club-time">'+e(c['thu'])+'</p>' if time else '')+('<div class="hero-actions">'+links+'</div>' if links else '')+'</div></section>'
def block(title,body,id=None,alt=False):
 return '<section class="club-block'+(' section-alt' if alt else '')+'"'+(' id="'+id+'"' if id else '')+'><div class="wrap"><div class="section-head left"><h2>'+e(title)+'</h2></div>'+body+'</div></section>'
def card(title,desc,links='',tag=None):
 return '<article class="club-card">'+('<p class="eyebrow">'+e(tag)+'</p>' if tag else '')+'<h3>'+e(title)+'</h3><p>'+e(desc)+'</p>'+links+'</article>'
def para(s):return '<p>'+e(s)+'</p>'
def grid(*children):return '<div class="club-grid">'+''.join(children)+'</div>'
def join(l,c):
 note='<p class="club-note">'+e(c['wat'])+' <a href="mailto:vipach@ukkv.at">vipach@ukkv.at</a>.</p>'
 return block(c['where'],grid(card(c['vienna'],c['wherebody'],ext(D['channels']['vienna'],'WhatsApp · '+c['vienna'],'btn btn-solid',strong_external=True)),card(c['budapest'],c['budabody'],ext(D['channels']['budapest'],'WhatsApp · '+c['budapest'],'btn btn-outline',strong_external=True)))+note,'join',True)
def club(l,c):
 return hero(c,c['clubTitle'],c['lead'],f'<a class="btn btn-solid" href="#join">{e(c["join"])}</a> '+ext(ex[l],c['gallery'],'btn btn-outline',strong_external=True,new_tab=True),True)+join(l,c)+block(c['what'],grid(*(card(t,b) for t,b in c['areas'])))+block(c['learn'],grid(card(c['practice'],c['practicetxt']),card(c['history'],c['historytxt'])),alt=True)+stories(l,c)+club_background(l,c)
def club_background(l,c):
 label={'hu':'Olvasd el a VIPACH történetét','en':'Read the VIPACH story','de':'Die Geschichte von VIPACH lesen'}[l]
 links=ext(menu_url(l,'fotoklub.html',href(l,'bemutatkozas.html')+'#origin-story'),label)
 links+=' · '+ext(menu_url(l,'fotoklub.html',href(l,'magyar-fotografusok.html')),c['canonLabel'])
 heading={'hu':'A klub háttere','en':'Behind the club','de':'Über den Club'}[l]
 return block(heading,'<p class="club-source-links">'+links+'</p>','club-background')
def stories(l,c):
 data=D['blog'][l]
 return block(c['reading'],para(c['examples'])+grid(*(card(title,desc,ext(url,{'en':'Read the report','hu':'Elolvasom a beszámolót','de':'Bericht lesen'}[l]),tag) for tag,title,desc,url in data['stories']))+'<p class="club-note">'+ext(data['category'],c['more'],'btn btn-outline',strong_external=True)+'</p>','stories',True)
def about(l,c):
 roots=ext(origin_school,school_label[l]+' · BMI')+' '+ext(forigin,federation_label[l])
 origin_heading={"hu":"A bécsi fotóklubtól a VIPACH-ig","en":"From a local photo club to VIPACH","de":"Vom Wiener Fotoclub zu VIPACH"}[l]
 return (block(origin_heading,para(c['roottext'])+'<p class="club-source-links">'+roots+'</p>'+ext(href(l,'magyar-fotografusok.html'),c['canonLabel']))
         +block('VIPACH Roots',roots_gallery(l,ext),'vipach-roots')
         +block(c['path'],para(c['pathtext'])+ext(portfolio[l],'BANHALMI Photography'),alt=True))
def heritage_figure(r,l,c,asset=None,self_portrait=False):
 if not asset:return ''
 role=({'hu':'Önarckép','en':'Self-portrait','de':'Selbstporträt'}[l] if self_portrait else c['imagePortrait']) if asset['role']=='portrait' or self_portrait else c['imageWork']
 prefix='' if l=='hu' else '../'
 src=prefix+asset['path']
 attrs='width="'+str(asset['width'])+'" height="'+str(asset['height'])+'" loading="lazy" decoding="async"'
 title=asset['title']
 alt=(role+': '+r['name'][l]) if asset['role']=='portrait' or self_portrait else (role+': '+title)
 return '<figure class="heritage-image"><img src="'+e(src,quote=True)+'" alt="'+e(alt,quote=True)+'" '+attrs+'><figcaption><strong>'+e(role)+'</strong> · '+e(title)+'<br>'+e(c['imageCredit'])+': '+e(asset['credit'])+' · '+ext(asset['licenseUrl'],asset['license'],'heritage-credit-link')+' · '+ext(asset['source'],c['imageSource'],'heritage-credit-link')+'<br>'+e(c['imageEdited'])+'</figcaption></figure>'

def heritage_profile(r,l,c,links):
 h='<article class="club-card heritage-profile" id="'+e(r['id'],quote=True)+'"><h3>'+e(r['name'][l])+'</h3>'
 if r['dates']:h+='<p class="heritage-dates">'+e(r['dates'])+'</p>'
 ident=r['id']
 former=image_data.get(ident)
 is_self_portrait=ident=='lucien-herve'
 portrait=image_data.get(ident+'--portrait') or (former if former and (former['role']=='portrait' or is_self_portrait) else None)
 local_work=image_data.get(ident+'--featured')
 extra=''
 if not local_work and former and former['role']=='work' and not is_self_portrait:
  if FEATURED[ident]['work'].get('useExistingImage'):
   local_work=former
  else:
   extra=heritage_figure(r,l,c,former)
 h+=heritage_figure(r,l,c,portrait,self_portrait=is_self_portrait) if portrait else portrait_source(ident,l,ext,r['name'][l])
 h+='<p class="heritage-known"><strong>'+e(c['knownFor'])+'</strong><br>'+e(r['description'][l])+'</p>'
 return h+featured_work(ident,l,ext,heritage_figure(r,l,c,local_work))+additional_work(l,extra)+venues_for(ident,l,ext)+links+'</article>'

def photographers(l,c):
 q='<div class="club-quote"><blockquote><p>'+e(c['quote'])+'</p></blockquote><p>'+e(c['attribution'])+'</p><p>'+e(c['quoteguard'])+'</p><details><summary>'+e(c['sources'])+'</summary><p>'+' · '.join(ext(url,label) for url,label in zip(D['quoteSources'],('Capa Center','Magyar Nemzeti Bank','Virginia Museum of Fine Arts')))+'</p></details></div>'
 groups={'foundations':{'en':'The pioneers','hu':'Az úttörők','de':'Die Wegbereiter'},'postwar':{'en':'New directions after the war','hu':'Új irányok a háború után','de':'Neue Wege nach dem Krieg'},'contemporary':{'en':'Contemporary voices','hu':'Kortárs alkotók','de':'Zeitgenössische Stimmen'}}
 g={}
 for r in roster:
  tag=groups[r['group']][l]
  wikiLang=next((x for x in dict.fromkeys((l,'en','hu','de')) if x in r['wikipedia']),None)
  wiki=ext(r['wikipedia'][wikiLang],c['wiki']+(' · '+wikiLang.upper() if wikiLang!=l else '')) if wikiLang else ''
  ls='<div class="club-source-links">'+wiki+''.join(ext(x['url'],x['label']) for x in r['sources'])+'</div>'
  g.setdefault(tag,[]).append(heritage_profile(r,l,c,ls))
 cards=''.join('<div class="club-cohort"><h2>'+e(k)+'</h2>'+grid(*v)+'</div>' for k,v in g.items())
 return hero(c,c['heritageTitle'],c['canonIntro'])+block(c['chronologyHeading'],q+'<p class="club-note heritage-note">'+e(c['heritageNote'])+'</p>'+editorial_note(l)+cards+'<p>'+ext(href(l,'fotoklub.html'),c['return'])+'</p>')
def exhibition_profile_list(l, person):
 prefix='' if l=='en' else l+'/'
 c=json.loads((R/'data/contact-team.json').read_text())['localized'][l]
 events=[dict(show=person['exhibition'],anchor=person['anchor'])]+person.get('additionalExhibitions',[])
 if not person['exhibition'] or not person['anchor']: return ''
 links=''.join('<li>'+ext('https://exhibition.vipach.at/'+prefix+event['show']+'/#'+event['anchor'],c[event['show']],'club-inline')+'</li>' for event in events)
 return '<ul class="vip-team-exhibitions" role="list">'+links+'</ul>'

def founder_portrait(l):
 person=json.loads((R/'data/contact-team.json').read_text())['people'][0]
 pic=person['portrait']
 caption={'hu':'Fotó: ','en':'Photo: ','de':'Foto: '}[l]+pic['author']
 return ('<figure class="vip-founder-portrait"><img src="'+('../' if l!='hu' else '')+e(pic['path'],quote=True)+'" width="'+str(pic['width'])+'" height="'+str(pic['height'])+'" loading="lazy" decoding="async" alt="'+e(person['names'][l],quote=True)+'"><figcaption>'+e(caption)+' · '+ext(pic['source'],'Commons')+' · '+ext(pic['license'],'CC BY-SA 4.0')+'</figcaption></figure>')

def contact_team(l):
 data=json.loads((R/'data/contact-team.json').read_text()); c=data['localized'][l]
 photo={'en':'Photo','hu':'Fotó','de':'Foto'}[l]
 changes={'en':'Resized to 480 px, WebP, metadata removed.','hu':'480 px-re méretezve, WebP, metaadatok nélkül.','de':'Auf 480 px verkleinert, WebP, Metadaten entfernt.'}[l]
 entries=[]
 for person in data['people']:
  name=person['names'][l]; slug=person['exhibition']; anchor=person['anchor']
  target='https://exhibition.vipach.at/'+('' if l=='en' else l+'/')+slug+'/#'+anchor if slug and anchor else None
  primary=person.get('primary',{}).get(l) or target
  heading=ext(primary,name,'team-name') if primary else e(name)
  profile=exhibition_profile_list(l,person)
  pic=person.get('portrait'); figure=''
  if pic:
   src=('' if l=='hu' else '../')+pic['path']
   figure='<figure class="team-portrait"><img src="'+e(src,quote=True)+'" width="'+str(pic['width'])+'" height="'+str(pic['height'])+'" loading="lazy" decoding="async" alt=""><figcaption>'+e(photo+': '+pic['author'])+' · '+ext(pic['source'],'Commons')+' · '+ext(pic['license'],'CC BY-SA 4.0')+'<br>'+e(changes)+'</figcaption></figure>'
  elif person.get('exhibitionPortrait'):
   portrait=person['exhibitionPortrait']
   # The verified display URL is a sized derivative of the same public portrait.
   if person['id']=='eszter-holcz':
    assert portrait['displayUrl']==portrait['url']=='https://exhibition.vipach.at/assets/portraits/eszter-holcz-square.webp'
    assert (portrait['width'],portrait['height'])==(768,768)
   else:
    assert re.fullmatch(r'https://static[.]wixstatic[.]com/media/[a-zA-Z0-9_~.-]+/v1/fit/w_480,h_600,q_85/[a-z-]+[.]webp',portrait['displayUrl'])
   figure='<figure class="team-portrait"><img src="'+e(portrait['displayUrl'],quote=True)+'" width="'+str(portrait['width'])+'" height="'+str(portrait['height'])+'" loading="lazy" decoding="async" alt="" referrerpolicy="no-referrer"></figure>'
  entries.append('<article class="club-card contact-team-person" id="team-'+e(person['id'],quote=True)+'"><h3>'+heading+'</h3>'+figure+'<p>'+e(c[person['role']])+'</p>'+profile+'</article>')
 return block(c['title'],grid(*entries),'club-team')
def events_calendar(l):
 c=calendar['localized'][l]
 url=calendar['url']+'&hl='+l
 signup=menu_url(l,'events.html',href(l,'kapcsolat.html')+'?topic=event#inquiry')
 section='<div class="vip-calendar-shell" data-vip-calendar="'+e(url,quote=True)+'" data-show="'+e(c['show'],quote=True)+'" data-hide="'+e(c['hide'],quote=True)+'">'
 privacy=menu_url(l,'events.html',href(l,'adatvedelem.html')+'#google-calendar')
 section+='<p class="vip-calendar-privacy">'+e(c['privacy'])+' <a class="club-inline" href="'+e(privacy,quote=True)+'">'+e(c['privacyLink'])+'</a></p>'
 section+='<div class="vip-calendar-actions"><button type="button" class="btn btn-solid" data-calendar-toggle aria-expanded="false" aria-controls="vip-calendar-panel" hidden>'+e(c['show'])+'</button>'+ext(url,c['open'],'btn btn-outline',strong_external=True)
 section+='<a class="btn btn-outline vip-event-signup" href="'+e(signup,quote=True)+'">'+e(c['signup'])+'</a></div>'
 section+='<template><iframe class="vip-calendar-frame" title="'+e(c['frame'],quote=True)+'" referrerpolicy="no-referrer"></iframe></template><div id="vip-calendar-panel" class="google-calendar-responsive"></div></div>'
 section+='<p class="club-note">'+e((c['note'] if contact_config['enabled'] else c['noteFallback']))+' <a class="club-inline" href="mailto:'+e(calendar['email'])+'?subject='+quote(c['eventSubject'])+'">'+e(c['email'])+'</a></p>'
 heading={"hu":"Következő programok","en":"Upcoming events","de":"Kommende Veranstaltungen"}[l]
 return block(heading,section,'calendar',True)
def digital_gallery(l):
 d=gallery['localized'][l]
 main=hero({},d['title'],d['lead'],ext('mailto:'+d['contactEmail'],d['contactLabel'],'btn btn-solid'))
 main+=block(d['eyebrow'],para(d['status']))
 for sec in d['sections']:
  content=''.join(para(p) for p in sec['paragraphs'])
  if sec['id']=='vision':
   asset=gallery['conceptImage']; visual=d['conceptImage']
   src=menu_url(l,gallery_file,'/'+asset['path'])
   content+=f'<figure class="vip-gallery-concept"><img src="{e(src,quote=True)}" width="{asset["width"]}" height="{asset["height"]}" loading="lazy" decoding="async" alt="{e(visual["alt"],quote=True)}"><figcaption>{e(visual["caption"])}</figcaption></figure>'
  refs=[]
  for ref in sec.get('sources',[]):
   source=gallery['primarySources'][ref['key']]
   refs.append('<a class="club-inline" href="'+e(source['url'],quote=True)+'" hreflang="'+source['language']+'" rel="noopener noreferrer">'+e(ref['label'])+'</a>')
  if refs:content+='<ul class="gallery-citations">'+''.join('<li>'+r+'</li>' for r in refs)+'</ul>'
  if sec['id']=='invitation':content+='<p>'+ext('mailto:'+d['contactEmail'],d['contactLabel'],'btn btn-solid')+'</p>'
  main+=block(sec['title'],content,sec['id'],sec['id']=='tihany')
 return main,d['title'],d['description']
def business_intro(l):
 d=biz['localized'][l]
 source='<a class="club-inline" href="'+e(biz['originStory'],quote=True)+'" hreflang="hu" rel="noopener noreferrer">'+e(d['story'])+'</a>'
 return block(d['title'],para(d['lead'])+para(d['community'])+para(d['body'])+'<p class="club-source-links">'+ext(d['url'],d['cta'],'btn btn-outline',strong_external=True)+' '+source+'</p>','vipach-business',True)
def inquiry_form(l):
 d=contact_config['localized'][l]; event=calendar['localized'][l]
 privacy=menu_url(l,'kapcsolat.html',href(l,'adatvedelem.html'))
 data={'vipach-contact':contact_config['endpoint'],'contact-context':contact_config['context'],'contact-mode':contact_config.get('mode','server'),'contact-subject':d['subject'],'locale':l,'release':'yes' if contact_config['enabled'] else 'no','waiting':d['waiting'],'success':d['success'],'pending':d['pending'],'unavailable':d['unavailable']}
 attrs=' '.join('data-'+key+'="'+e(val,quote=True)+'"' for key,val in data.items())
 fields='<label for="club-contact-name">'+e(d['name'])+'</label><input id="club-contact-name" name="name" autocomplete="name" maxlength="120" required>'
 fields+='<label for="club-contact-email">'+e(d['email'])+'</label><input id="club-contact-email" name="email" type="email" autocomplete="email" maxlength="254" required>'
 fields+='<label for="club-contact-message">'+e(d['message'])+'</label><textarea id="club-contact-message" name="description" rows="6" maxlength="5000" required></textarea>'
 fields+='<div hidden><label for="club-contact-fax">Fax</label><input id="club-contact-fax" name="website_hp" autocomplete="off" tabindex="-1"></div>'
 fields+='<label class="club-contact-check"><input name="gdpr" value="accepted" type="checkbox" required>'+e(d['accept'])+'</label>'
 fields+='<p><a href="'+e(privacy,quote=True)+'">'+e(d['privacy'])+'</a></p><button type="submit" class="btn btn-solid">'+e(d['send'])+'</button>'
 return block(d['title'],'<p class="vip-event-context" data-event-context hidden><strong>'+e(event['eventHint'])+'</strong></p><div '+attrs+'>'+(para(d['hint']) if contact_config['enabled'] or contact_config.get('mode')=='mailto' else '')+'<button type="button" class="btn btn-outline" data-contact-open hidden>'+e(d['open'])+'</button><form class="club-inquiry-form" method="post" hidden>'+fields+'</form><p role="status" aria-live="polite">'+('' if contact_config['enabled'] else e(d['unavailable']))+'</p><p><a data-contact-fallback data-event-subject="'+e(quote(event['eventSubject']),quote=True)+'" href="mailto:vipach@ukkv.at">vipach@ukkv.at</a></p></div>','inquiry',True)
# Start the homepage in the voice of the club, not with its navigation or a sign-up pitch.
opening = {
 'hu': ('A VIPACH története', 'A fotográfia összehoz.', 'Honnan indultunk', 'Hogyan működik a klub?'),
 'en': ('The VIPACH story', 'Photography brings us together.', 'Where we began', 'How the club works'),
 'de': ('Die Geschichte von VIPACH', 'Fotografie verbindet.', 'Wie alles begann', 'So funktioniert der Fotoclub'),
}
def contact_channels(l,c):
 links=ext(D['channels']['vienna'],'WhatsApp · '+c['vienna'],'btn btn-outline',strong_external=True)+' '+ext(D['channels']['budapest'],'WhatsApp · '+c['budapest'],'btn btn-outline',strong_external=True)
 info={'hu':'A találkozók rendje és a klub részletei','en':'Club details and meeting times','de':'Clubinfos und Treffzeiten'}[l]
 links+=' '+ext(menu_url(l,'kapcsolat.html',href(l,'fotoklub.html')+'#join'),info)
 return block(c['where'],'<p class="club-source-links">'+links+'</p>','contact-channels')
def about_links(l,c):
 join_label={'hu':'Így csatlakozhatsz a klubhoz','en':'How to join the club','de':'So kannst du im Club mitmachen'}[l]
 press_label={'hu':'Sajtómegjelenések a VIPACH-ról','en':'Press coverage of VIPACH','de':'Presseberichte über VIPACH'}[l]
 links=ext(menu_url(l,'bemutatkozas.html',href(l,'fotoklub.html')+'#join'),join_label,'btn btn-outline')
 links+=' '+ext(menu_url(l,'bemutatkozas.html',href(l,'media-megjelenesek.html')),press_label)
 heading={'hu':'A közösség ma','en':'The community today','de':'Die Community heute'}[l]
 return block(heading,'<p class="club-source-links">'+links+'</p>','community-today',True)
YOUTUBE_FILM = 'Yl-cWe3HSBM'
YOUTUBE_WATCH = 'https://www.youtube.com/watch?v='+YOUTUBE_FILM

def opening_film(l):
 titles={'hu':'Mi a VIPACH? A klub bemutatkozó filmje','en':'What is The VIPACH? The club film','de':'Was ist VIPACH? Der Clubfilm'}
 labels={
  'hu':('YouTube-lejátszó engedélyezése','A lejátszó betöltése adatokat küld a YouTube-nak (Google). Az engedély erre a böngészőfülre szól.','YouTube-lejátszó kikapcsolása','Megnyitás a YouTube-on','Adatvédelem'),
  'en':('Enable YouTube player','Loading the player shares data with YouTube (Google). Permission applies to this browser tab.','Disable YouTube player','Watch on YouTube','Privacy'),
  'de':('YouTube-Player aktivieren','Beim Laden werden Daten an YouTube (Google) übertragen. Die Freigabe gilt für diesen Browser-Tab.','YouTube-Player deaktivieren','Auf YouTube ansehen','Datenschutz'),
 }
 enable,notice,disable,watch,privacy=labels[l]
 embed='https://www.youtube-nocookie.com/embed/'+YOUTUBE_FILM+'?playsinline=1&rel=0&hl='+l
 direct=f'<a href="{YOUTUBE_WATCH}" rel="noopener noreferrer">{e(watch)}</a>'
 policy=menu_url(l,'index.html',href(l,'adatvedelem.html')+'#youtube-video')
 return (f'<figure class="vip-opening-film"><div class="vip-film-player" data-embed="{e(embed,quote=True)}">'
         f'<div class="vip-film-consent"><button class="vip-film-enable" type="button" hidden aria-describedby="vip-film-notice">{e(enable)}</button>'
         f'<p id="vip-film-notice">{e(notice)} <a href="{e(policy,quote=True)}">{e(privacy)}</a></p>'
         f'</div>'
         f'<template><iframe title="{e(titles[l],quote=True)}" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></template></div>'
         f'<div class="vip-film-controls"><button type="button" class="vip-film-disable" hidden>{e(disable)}</button>{direct}</div>'
         f'</figure>')

def youtube_privacy(s,l):
 heading={'hu':'YouTube-videó','en':'YouTube video','de':'YouTube-Video'}[l]
 body={
  'hu':'A kezdőlapon a YouTube-lejátszó csak a hozzájárulásod után töltődik be. A választásodat az adott böngészőfül munkamenetében tároljuk. A YouTube (Google) ekkor megkapja az IP-címedet és a böngésződ technikai adatait, és tárolhat adatokat az eszközödön. A lejátszó adatvédelmi módban működik. A „YouTube-lejátszó kikapcsolása” visszavonja a hozzájárulást és eltávolítja a beágyazást, de nem törli a YouTube által már tárolt adatokat.',
  'en':'The homepage loads the YouTube player only with your permission. Your choice is stored for this browser tab’s session. YouTube (Google) then receives your IP address and technical browser data and may store data on your device. The player uses YouTube’s privacy-enhanced mode. “Disable YouTube player” withdraws permission and removes the embed but does not clear data YouTube has already stored.',
  'de':'Auf der Startseite wird der YouTube-Player erst nach deiner Einwilligung geladen. Deine Entscheidung wird für die Dauer der Sitzung in diesem Browser-Tab gespeichert. YouTube (Google) erhält dann deine IP-Adresse und technische Browserdaten und kann Daten auf deinem Gerät speichern. Der Player nutzt den erweiterten Datenschutzmodus von YouTube. „YouTube-Player deaktivieren“ widerruft die Einwilligung und entfernt die Einbettung, löscht aber keine bereits von YouTube gespeicherten Daten.',
 }[l]
 section=f'<section id="youtube-video"><h2>{e(heading)}</h2><p>{e(body)}</p><p>{ext("https://policies.google.com/privacy?hl="+l,{"hu":"A Google adatvédelmi tájékoztatója","en":"Google’s Privacy Policy","de":"Datenschutzerklärung von Google"}[l])}</p></section>'
 opt={
  'hu':('Cookie-k és külső tartalmak','Ezen az oldalon, az Adatvédelmi beállítások gombbal bármikor módosíthatod a választásodat. Az elfogadás a videót és a naptárt a megfelelő oldalon betölti; külön kikapcsolhatod őket. A döntést csak ebben a böngészőfülben tároljuk. A visszavonás kiveszi a beágyazást, de nem törli a Google által korábban tárolt adatokat. Az oldalon jelenleg nincs aktív webanalitika.'),
  'en':('Cookies and embedded content','You can change your choice at any time using Privacy settings on this page. Accepting loads the video and calendar on their respective pages; you can disable either one individually. Your choice is kept only in this browser tab. Withdrawing removes the embed but does not clear data Google already stored. Website analytics is not active.'),
  'de':('Cookies und eingebettete Inhalte','Über die Datenschutzeinstellungen auf dieser Seite kannst du deine Auswahl jederzeit ändern. Bei Zustimmung laden Video und Kalender auf den jeweiligen Seiten; du kannst beide einzeln deaktivieren. Deine Auswahl wird nur in diesem Browser-Tab gespeichert. Der Widerruf entfernt die Einbettung, löscht aber keine bereits bei Google gespeicherten Daten. Die Webanalyse ist nicht aktiv.'),
 }[l]
 section+=f'<section id="optional-content"><h2>{e(opt[0])}</h2><p>{e(opt[1])}</p></section>'
 s=re.sub(r'<section id="optional-content">.*?</section>','',s,flags=re.S)
 s=re.sub(r'<section id="youtube-video">.*?</section>','',s,flags=re.S)
 return s.replace('</main>',section+'</main>',1)

WIKI_IDENTITIES = {'vip': {'wikidata': 'https://www.wikidata.org/wiki/Q138416887', 'wikipedia': 'https://hu.wikipedia.org/wiki/VIPACH'}, 'school': {'wikidata': 'https://www.wikidata.org/wiki/Q141274560', 'wikipedia': 'https://hu.wikipedia.org/wiki/B%C3%A9csi_Magyar_Iskola'}, 'federation': {'wikidata': 'https://www.wikidata.org/wiki/Q141274866', 'wikipedia': 'https://hu.wikipedia.org/wiki/Ausztriai_Magyar_Egyes%C3%BCletek_%C3%A9s_Szervezetek_K%C3%B6zponti_Sz%C3%B6vets%C3%A9ge'}, 'founder': {'wikidata': 'https://www.wikidata.org/wiki/Q56391118', 'wikipedia': 'https://hu.wikipedia.org/wiki/B%C3%A1nhalmi_Norbert'}}
ORIGIN_WIKI_LABELS = {'hu': ('Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetségének', 'Bécsi Magyar Iskola'), 'en': ('Central Federation of Hungarian Associations and Organisations in Austria', 'Vienna Hungarian School'), 'de': ('Zentralverbands Ungarischer Vereine und Organisationen in Österreich', 'Ungarische Schule Wien')}

def institutional_origin(l):
 copy={
  'hu':('Közösségi gyökereink 1980-ig nyúlnak vissza','A VIPACH az 1980-ban alapított Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetségének közösségi környezetében indult; ma az alapítás alatt álló UKKV Wien keretében folytatódik. A Bécsi Magyar Iskola 1987 óta működik, és 2027-ben ünnepli fennállásának 40. évfordulóját. A VIPACH itt indult 2024 őszén, és most a harmadik évében jár.','Azért építjük a klubot, hogy a fotográfiai tudás tovább éljen, új hangok kapjanak teret, és tartós kapcsolatok szülessenek Bécs, Budapest és más közösségek között. Erre a közösségi és intézményi háttérre építjük hosszú távú kulturális együttműködéseinket.','A Központi Szövetség története'),
  'en':('Community roots going back to 1980','VIPACH began in the community around the Central Federation of Hungarian Associations and Organisations in Austria, which was founded in 1980. It now continues under UKKV Wien, an association in formation. The Vienna Hungarian School has been active since 1987 and marks its 40th anniversary in 2027. VIPACH began there in autumn 2024 and is now in its third year.','We are building the club for the long term: to pass on photographic knowledge, make room for new voices and build lasting connections between Vienna, Budapest and other communities. This track record is the foundation for long-term cultural partnerships.','History of the Central Federation'),
  'de':('Unsere Wurzeln reichen bis 1980 zurück','VIPACH ist im Umfeld des Zentralverbands Ungarischer Vereine und Organisationen in Österreich entstanden, der 1980 gegründet wurde. Heute wird das Projekt im Rahmen des in Gründung befindlichen UKKV Wien weitergeführt. Die Ungarische Schule Wien besteht seit 1987 und feiert 2027 ihr 40-jähriges Bestehen. VIPACH entstand dort im Herbst 2024 und ist heute im dritten Jahr.','Wir bauen den Club langfristig auf: Wir geben fotografisches Wissen weiter, schaffen Raum für neue Stimmen und knüpfen dauerhafte Verbindungen zwischen Wien, Budapest und anderen Gemeinschaften. Auf diesem institutionellen Fundament bauen wir langfristige Kulturpartnerschaften auf.','Geschichte des Zentralverbands'),
 }[l]
 title,origin,mission,source=copy
 federation,school=ORIGIN_WIKI_LABELS[l]
 origin=e(origin)
 for key,label in [('vip','VIPACH'),('federation',federation),('school',school)]:
  url=WIKI_IDENTITIES[key]['wikipedia']
  link=f'<a class="club-inline vip-wikipedia" href="{url}" hreflang="hu" rel="noopener noreferrer">{e(label)}</a>'
  if key=='school' and l in ('hu','en'):link='<strong>'+link+'</strong>'
  origin=origin.replace(e(label),link,1)
 return ('<div class="vip-institutional-origin"><h2>'+e(title)+'</h2>'+'<p>'+origin+'</p>'+para(mission)
  +'<p>'+ext('https://www.kozpontiszovetseg.at/r%C3%B3lunk',source,fallback_lang='hu' if l!='hu' else None)+'</p></div>')

def founder_profile(l,p):
 values={
  'hu':('Bánhalmi Norbert, a VIPACH alapítója','Bánhalmi Norbert bécsi fotóművész és kurátor, az OM SYSTEM márkanagykövete és 2026 óta a Magyar Fotóművészek Világszövetségének diaszpóratagja. Munkáit Bécsben, Budapesten és New Yorkban is bemutatták.','A Világszövetség a Magyarországon és a határokon túl élő, magyar identitású fotóművészeket fogja össze, és kiállításokon, pályázatokon mutatja be munkáikat. Norbert Ausztriából kapcsolódik ehhez a közösséghez. A VIPACH-on keresztül az ausztriai alkotóknak és a magyar fotográfiai közösségnek teremt alkalmat a találkozásra és a közös munkára.','Az alapítóról','OM SYSTEM nagykövetek','Világszövetségi tagprofil','A Világszövetség küldetése'),
  'en':('Norbert Bánhalmi, founder of VIPACH','Norbert Bánhalmi is a Vienna-based photographic artist and curator, an OM SYSTEM ambassador and, since 2026, a diaspora member of the World Federation of Hungarian Photographic Artists. His work has been exhibited in Vienna, Budapest and New York.','The federation brings together photographic artists who identify as Hungarian, both in Hungary and abroad, and presents their work through exhibitions and open calls. Norbert takes part from Austria. Through VIPACH, he creates opportunities for artists in Austria and the Hungarian photography community to meet and work together.','About our founder','OM SYSTEM ambassadors','Federation member profile','The federation’s mission'),
  'de':('Norbert Bánhalmi, Gründer von VIPACH','Norbert Bánhalmi ist Fotokünstler und Kurator in Wien, OM SYSTEM Markenbotschafter und seit 2026 Mitglied der Diaspora-Region im Weltverband ungarischer Fotokünstlerinnen und Fotokünstler. Seine Arbeiten wurden in Wien, Budapest und New York ausgestellt.','Der Weltverband vernetzt Fotokünstlerinnen und Fotokünstler mit ungarischer Identität im In- und Ausland und macht ihre Arbeiten durch Ausstellungen und Ausschreibungen sichtbar. Norbert wirkt von Österreich aus mit. Über VIPACH schafft er Gelegenheiten für Begegnungen und gemeinsame Projekte zwischen der österreichischen und der ungarischen Fotoszene.','Über unseren Gründer','OM SYSTEM Markenbotschafter','Mitgliedsprofil im Weltverband','Der Auftrag des Weltverbands'),
 }[l]
 title,intro,mission,more,ambassador,member,about=values
 if p=='index.html':
  url=menu_url(l,p,href(l,'bemutatkozas.html')+'#founder')
  return '<p class="vip-founder-intro">'+e(intro)+' '+ext(url,more)+'</p>'
 links=(('https://www.milcclub.com/ambassadors',ambassador),('https://mfvsz.com/hu/tagsag/uj-tagok/825',member),('https://mfvsz.com/hu/',about))
 sources=' '.join(ext(url,label,fallback_lang='hu' if l!='hu' else None) for url,label in links)
 person=json.loads((R/'data/contact-team.json').read_text())['people'][0]
 return block(title,founder_portrait(l)+'<div>'+para(intro)+para(mission)+exhibition_profile_list(l,person)+'<p class="club-source-links">'+sources+'</p></div>','founder',True)

# Future programme direction; not a confirmed event or a booking offer.
PLAN_2027 = {
 "hu": {
  "section": "<section class=\"club-block\" id=\"plans-2027\" aria-labelledby=\"plans-2027-heading\"><div class=\"wrap\"><div class=\"section-head left\"><h2 id=\"plans-2027-heading\">2027-es tervek · Különleges fotóélmények</h2></div><div class=\"vip-chapter-content\"><p>2027-ben Bécsben és Budapesten szeretnénk a fotográfiát olyan kulturális terekbe is elvinni, ahol a fény, az építészet és az emberi jelenlét találkozik. <strong>Kiscsoportos, művészileg megtervezett fotóélményeket</strong> tervezünk múzeumokban, galériákban, színházi és más különleges helyszíneken, szakmai mentorálással és közös képértékeléssel. A fotózás és más művészeti ágak találkozásából akár kiállítási projektek is születhetnek.</p><p class=\"club-note\"><strong>Tervezett programirány.</strong> A helyszíneket, időpontokat, részvételi feltételeket és együttműködéseket a végleges egyeztetések után tesszük közzé.</p></div></div></section>",
  "home": "2027-ben Bécsben és Budapesten, különleges kulturális helyszíneken, művészeti együttműködésekben is szeretnénk fotóélményeket szervezni.",
  "label": "2027-es terveink"
 },
 "en": {
  "section": "<section class=\"club-block\" id=\"plans-2027\" aria-labelledby=\"plans-2027-heading\"><div class=\"wrap\"><div class=\"section-head left\"><h2 id=\"plans-2027-heading\">2027 plans · Special photography experiences</h2></div><div class=\"vip-chapter-content\"><p>In 2027, we would like to bring photography into cultural spaces in Vienna and Budapest where light, architecture and human presence meet. We are planning <strong>small-group, artistically curated photography experiences</strong> in museums, galleries, theatres and other distinctive venues, with professional mentoring and shared image reviews. Bringing photography together with other arts may also lead to exhibition projects.</p><p class=\"club-note\"><strong>Planned programme direction.</strong> Venues, dates, participation details and collaborations will be announced once arrangements are confirmed.</p></div></div></section>",
  "home": "In 2027, we also hope to organise photography experiences in distinctive cultural spaces in Vienna and Budapest, bringing different artistic disciplines together.",
  "label": "Our 2027 plans"
 },
 "de": {
  "section": "<section class=\"club-block\" id=\"plans-2027\" aria-labelledby=\"plans-2027-heading\"><div class=\"wrap\"><div class=\"section-head left\"><h2 id=\"plans-2027-heading\">Pläne für 2027 · Besondere Fotografie-Erlebnisse</h2></div><div class=\"vip-chapter-content\"><p>2027 möchten wir die Fotografie in Wien und Budapest auch in Kulturräume bringen, in denen Licht, Architektur und menschliche Präsenz aufeinandertreffen. Geplant sind <strong>künstlerisch gestaltete Fotografie-Erlebnisse in kleinen Gruppen</strong> in Museen, Galerien, Theatern und anderen besonderen Räumen, mit fachlicher Begleitung und gemeinsamen Bildbesprechungen. Aus dem Zusammenspiel von Fotografie und anderen Kunstformen können auch Ausstellungsprojekte entstehen.</p><p class=\"club-note\"><strong>Geplante Programmausrichtung.</strong> Orte, Termine, Teilnahmebedingungen und Kooperationen geben wir nach Abschluss der jeweiligen Abstimmungen bekannt.</p></div></div></section>",
  "home": "2027 möchten wir in Wien und Budapest auch Fotografie-Erlebnisse an besonderen Kulturorten und im Zusammenspiel verschiedener Kunstformen gestalten.",
  "label": "Unsere Pläne für 2027"
 }
}

def plans_2027(l):
 return PLAN_2027[l]['section']

def home_plans_2027(l,url):
 p=PLAN_2027[l]
 return '<p>'+e(p['home'])+' <a class="club-inline" href="'+e(url,quote=True)+'">'+e(p['label'])+'</a></p>'

def homepage(l,c):
 _,headline,_,_=opening[l]
 story=D['originStory'][l]
 copy=HOME_COPY[l]
 link=lambda page:menu_url(l,'index.html',href(l,page))
 headline_cta={'hu':'Csatlakozás a klubhoz','en':'Join the club','de':'Im Club mitmachen'}[l]
 club_more={'hu':'Bővebben a fotóklubról','en':'More about the photo club','de':'Mehr über den Fotoclub'}[l]
 return (
  '<section class="vip-opening" aria-labelledby="vip-opening-title">'+opening_film(l)+'<div class="wrap vip-opening-grid">'
  '<div class="vip-opening-title"><p class="vip-opening-brand" lang="en">VIPACH <span aria-hidden="true">/</span> Vienna Photo Art &amp; Creative Hub</p>'
  '<h1 id="vip-opening-title">'+e(headline)+'</h1><p class="vip-opening-definition">'+e(story['homeLead'])+'</p>'
  '<p class="vip-opening-action"><a class="btn btn-solid" href="'+link('events.html#join')+'">'+e(headline_cta)+'</a></p>'
  '<p class="vip-opening-definition vip-opening-name-origin">'+story['nameOriginHtml']+'</p></div>'
  '<div class="vip-opening-story"><p class="vip-kicker"><span aria-hidden="true">01 / </span>'+e(story['kicker'])+'</p>'
  +institutional_origin(l)+founder_profile(l,'index.html')+story['opening']+'<p class="vip-opening-links">'+ext(link('bemutatkozas.html#origin-story'),story['storylink'],'btn btn-outline')
  +'</p></div></div>'
  '<div id="join" class="wrap vip-home-how"><h2>'+e(copy['how'])+'</h2><div>'+para(copy['meet'])+para(copy['activities'])+home_plans_2027(l,link('events.html#plans-2027'))
  +'<p class="vip-opening-links">'+ext(link('fotoklub.html'),club_more,'btn btn-outline')+'</p></div></div>'
  +'</section>'
  +tile_grid(l,(link('magyar-fotografusok.html'),ex[l],link('events.html'),D['blog'][l]['category'],blog_history[l][1],link('kapcsolat.html')))
 )

def layout(s,l,p):
 # One shared typography layer, loaded after any legacy archive or press page styles.
 css=menu_url(l,p,'/css/club.css')+('?v=heritage-works-20261126' if p=='magyar-fotografusok.html' else '?v=film-youtube-player-20261127' if p=='index.html' else '?v=contact-portrait-full-20261127' if p=='kapcsolat.html' else '?v=accessible-main-20261126')
 css+='-paper-masthead'
 source_css=menu_url(l,p,'/css/spontan-editorial.css')+'?v=exhibition-layout-20261128'
 s=re.sub(r'href="([^"?]*css/public-links[.]css)(?:\?[^" ]*)?"',
          lambda _: f'href="{public_links_css_path(len(file(l,p).relative_to(R).parts)-1)}"', s, count=1)
 for h in re.findall(r'<link\b[^>]*>',s):
  if re.search(r'\bhref="[^"]*css/(?:club|spontan-editorial|vipach-roots|vipach-project|digital-gallery-vienna)\.css(?:\?[^"]*)?"',h):
   s=s.replace(h,'',1)
 link=f'<link rel="stylesheet" href="{e(css,quote=True)}"><link rel="stylesheet" href="{e(source_css,quote=True)}">'
 if p=='bemutatkozas.html':
  link+='<link rel="stylesheet" href="'+e(menu_url(l,p,'/css/vipach-roots.css?v=20261209-members'),quote=True)+'">'
 if p==gallery_file:
  link+='<link rel="stylesheet" href="'+e(menu_url(l,p,'/css/digital-gallery-vienna.css'),quote=True)+'">'
 if p==project_1956.PAGE:
  link+='<link rel="stylesheet" href="'+e(menu_url(l,p,'/css/vipach-project.css')+'?v=project-photo-editorial-20261128',quote=True)+'">'
 s=s.replace('</head>',link+'</head>',1)
 if p=='media-megjelenesek.html' and 'href="#main"' not in s:
  skip={'hu':'Ugrás a tartalomhoz','en':'Skip to content','de':'Zum Inhalt springen'}[l]
  s=re.sub(r'<body\b[^>]*>',lambda m:m[0]+'<a class="skip-link" href="#main">'+e(skip)+'</a>',s,count=1)
 def main(m):
  tag=m[0]
  if p=='media-megjelenesek.html' and not re.search(r'\bid=',tag):
   tag=tag[:-1]+' id="main">'
  if re.search(r'\bid="main"',tag) and not re.search(r'\btabindex=',tag):
   tag=tag[:-1]+' tabindex="-1">'
  if 'vip-editorial' in tag:return tag
  if 'class="' in tag:return tag.replace('class="','class="vip-editorial ',1)
  return tag[:-1]+' class="vip-editorial">'
 s=re.sub(r'<main\b[^>]*>',main,s,count=1)
 def chapter(m):
  if m[2].startswith('<div class="vip-chapter-content">'):return m[0]
  return m[1]+'<div class="vip-chapter-content">'+m[2]+'</div>'+m[3]
 s=re.sub(r'(<section class="club-block[^>]*><div class="wrap"><div class="section-head left"><h2>.*?</h2></div>)(.*?)(</div></section>)',chapter,s,flags=re.S)
 return re.sub(r'(<main\b[^>]*>)(.*?)(</main>)',lambda m:m[1]+highlight(m[2],l)+m[3],s,count=1,flags=re.S)

def service_asset(s,l,p):
 names={'kapcsolat.html':'community-contact.js','events.html':'calendar.js','index.html':'home-video-whatsapp.js','magyar-fotografusok.html':'heritage-exhibitions.js'}
 if p not in names:return s
 name=names[p]
 build={'kapcsolat.html':'ukkv-20261217-mail','events.html':'consent-20261128','index.html':'video-consent-20261128','magyar-fotografusok.html':'20261126'}[p]
 url=menu_url(l,p,'/js/'+name)+'?v='+build
 s=re.sub(r'<script\b[^>]*src="[^"]*/'+re.escape(name)+r'(?:\?[^"]*)?"[^>]*></script>','',s)
 return s.replace('</head>','<script src="'+e(url,quote=True)+'" defer></script></head>',1)

# Public photo links only. Credit is recorded for each collection, not the event organiser.
COMMUNITY_ARCHIVE_ALBUMS = [
  [
    "72177720336845983",
    "2026-11-09",
    "Norbert Bánhalmi / BANHALMI Photography"
  ],
  [
    "72177720336826772",
    "2026-11-07",
    "Norbert Bánhalmi / BANHALMI Photography"
  ],
  [
    "72177720335859544",
    "2026-09-24",
    "VIPACH: Hölcz Eszter, Denise Trajkovska, Mano Tóth, Ayadi Lívia, Bánhalmi Norbert"
  ],
  [
    "72177720334376008",
    "2026-06-20",
    "Norbert Bánhalmi / BANHALMI Photography"
  ],
  [
    "72177720332071419",
    "2026-02-14",
    "Anett Elek, Norbert Bánhalmi / BANHALMI Photography"
  ]
]
COMMUNITY_ARCHIVE_COPY = {
  "hu": {
    "title": "Bécsi események képekben",
    "description": "Korábbi bécsi kulturális és közösségi események válogatott nyilvános fotóalbumai. A kreditek az egyes albumokra vonatkoznak. A hivatkozás nem jelenti, hogy a rendezvényt a VIPACH szervezte.",
    "label": "Fotó",
    "lang": "hu",
    "names": [
      "A Bécsi Magyar Iskolaegyesület centenáriuma",
      "27. Bécsi Magyar Táncháztalálkozó",
      "Fellegi Ádám: Beethoven három arca",
      "Nyár Ünnep! – a Bécsi Magyar Iskola tanévzárója",
      "Szent István jótékonysági bál, 2026"
    ],
    "dates": [
      "2026. november 9.",
      "2026. november 7.",
      "2026. szeptember 24.",
      "2026. június 20.",
      "2026. február 14."
    ]
  },
  "en": {
    "title": "Vienna in photographs",
    "description": "Selected public albums of past cultural and community events in Vienna. The credits belong to the respective albums; the links do not imply that VIPACH organised the events.",
    "label": "Photography",
    "lang": "en",
    "names": [
      "Centenary of the Vienna Hungarian School Association",
      "27th Vienna Hungarian Dance House Festival",
      "Ádám Fellegi: Beethoven’s Three Faces",
      "Nyár Ünnep! – Vienna Hungarian School end-of-year celebration",
      "Sankt Stephan Charity Ball 2026"
    ],
    "dates": [
      "9 November 2026",
      "7 November 2026",
      "24 September 2026",
      "20 June 2026",
      "14 February 2026"
    ]
  },
  "de": {
    "title": "Wien in Bildern",
    "description": "Ausgewählte öffentliche Fotoalben vergangener Kultur- und Gemeinschaftsveranstaltungen in Wien. Die Bildnachweise gelten für die jeweiligen Alben. Die Verlinkung bedeutet nicht, dass VIPACH die Veranstaltungen organisiert hat.",
    "label": "Fotografie",
    "lang": "de-AT",
    "names": [
      "100 Jahre Wiener Ungarischer Schulverein",
      "27. Wiener Ungarisches Tanzhausfestival",
      "Ádám Fellegi: Beethovens drei Gesichter",
      "Nyár Ünnep! – Schulschlussfeier der Wiener Ungarischen Schule",
      "Sankt Stephan Wohltätigkeitsball 2026"
    ],
    "dates": [
      "9. November 2026",
      "7. November 2026",
      "24. September 2026",
      "20. Juni 2026",
      "14. Februar 2026"
    ]
  }
}

def community_photo_archive(l):
 copy=COMMUNITY_ARCHIVE_COPY[l]
 section_id='community-photo-archive'
 venue={'@type':'Place','name':'Vienna, Austria'}
 geo_path={'hu':'/events.html','en':'/en/events.html','de':'/de/events.html'}[l]
 list_items=[]
 rows=[]
 for position,(album_id,date,credit) in enumerate(COMMUNITY_ARCHIVE_ALBUMS,1):
  url='https://www.flickr.com/photos/vipach/albums/'+album_id
  title=copy['names'][position-1]
  date_label=copy['dates'][position-1]
  rows.append(f'<li><p><a class="club-inline" href="{url}" rel="noopener noreferrer" target="_blank" data-vip-external>{e(title,quote=False)}</a><br><time datetime="{date}">{e(date_label,quote=False)}</time> · {e(copy["label"],quote=False)}: {e(credit,quote=False)}</p></li>')
  list_items.append({'@type':'ListItem','position':position,'item':{'@type':'CollectionPage','name':title,'url':url,'creditText':credit,'temporalCoverage':date,'spatialCoverage':venue}})
 schema={'@context':'https://schema.org','@type':'ItemList','@id':'https://vipach.at'+geo_path+'#'+section_id,'name':copy['title'],'description':copy['description'],'inLanguage':copy['lang'],'numberOfItems':len(list_items),'itemListElement':list_items}
 structured=json.dumps(schema,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 return f'<section class="club-block" id="{section_id}" aria-labelledby="{section_id}-title"><div class="wrap"><div class="section-head left"><h2 id="{section_id}-title">{e(copy["title"],quote=False)}</h2></div><div class="vip-chapter-content"><p>{e(copy["description"],quote=False)}</p><ul>{"".join(rows)}</ul></div></div><script type="application/ld+json">{structured}</script></section>'

def body(p,l,c):
 if p==project_1956.PAGE:
  return project_1956.render(l,lambda title,desc:hero(c,title,desc),block,ext,lambda src:menu_url(l,p,'/'+src))
 if p==vfn_project.PAGE:
  return vfn_project.render(l,lambda title,desc:hero(c,title,desc),block,ext)
 if p==gallery_file:return digital_gallery(l)
 if p=='index.html':return homepage(l,c),c['title'],c['desc']
 if p=='fotoklub.html':return club(l,c),c['clubTitle'],c['clubDesc']
 if p=='bemutatkozas.html':return hero(c,c['root'],c['lead'])+block({'hu':'A közösség gyökerei','en':'Our community roots','de':'Die Wurzeln unserer Community'}[l],institutional_origin(l),'institutional-origin')+founder_profile(l,p)+about(l,c)+about_links(l,c)+business_intro(l)+c['partnerHtml'],c['root'],c['desc']
 if p=='events.html':
  k=calendar['localized'][l]
  description={'hu':'Itt találod a fotóklub következő bécsi és budapesti programjait.','en':'Find the club’s upcoming activities in Vienna and Budapest.','de':'Hier findest du die kommenden Aktivitäten des Fotoclubs in Wien und Budapest.'}[l]
  return hero(c,k['title'],k['lead'],'<a class="btn btn-solid" href="#calendar">'+e(k['nav'])+'</a>')+events_calendar(l)+plans_2027(l)+join(l,c)+block(c['gallery'],para(c['archive'])+ext(ex[l],c['gallery'],new_tab=True))+community_photo_archive(l),k['title'],description
 if p=='kapcsolat.html':
  label={'hu':'Üzenetet írok','en':'Write a message','de':'Nachricht schreiben'}[l]
  return hero(c,c['contact'],c['wherebody'],'<a class="btn btn-solid" href="#inquiry">'+e(label)+'</a>')+inquiry_form(l)+contact_channels(l,c)+contact_team(l),c['contact'],c['desc']
 if p=='photostudio.html':
  return hero(c,c['photoTool'],c['photoText'],ext(studio_base+'?lang='+l, 'VIPACH PHOTOSTUDIO','btn btn-solid',strong_external=True))+block(c['what'],para(c['lead'])+ext(href(l,'fotoklub.html'),c['return'])),c['photoTool'],c['photoText']
 if p=='magyar-fotografusok.html':
  return photographers(l,c),c['heritageTitle'],c['canonIntro']
 return None

def story_chapters(s,l,p):
 """Refresh each page's opening without changing its factual or legal sections."""
 if p=='index.html':
  return s
 d=D['originStory'][l]
 if p=='bemutatkozas.html':
  source=ext('https://vmfa.museum/exhibitions/wp-content/uploads/sites/7/2024/10/ABH_LargePrintGuide_Web.pdf',d['source'],fallback_lang='en' if l!='en' else None)
  learning=ext(menu_url(l,p,href(l,'fotoklub.html')),d['learn'])
  chapter=block(d['chapter'],'<div class="vip-chapter-content">'+d['chapterBody']+'<p class="club-source-links">'+source+' '+learning+'</p></div>','origin-story')
  s=re.sub(r'<section class="club-block[^>]* id="origin-story">.*?</section>','',s,count=1,flags=re.S)
  s=re.sub(r'(<section class="hero club-hero">.*?</section>)',lambda m:m[1]+chapter,s,count=1,flags=re.S)
  s=re.sub(r'(<section class="club-block"><div class="wrap"><div class="section-head left"><h2>[^<]+</h2></div>(?:<div class="vip-chapter-content">)?)<p>.*?</p>(<p class="club-source-links">)',lambda m:m[1]+'<p>'+d['bmi']+'</p>'+m[2]+ext('https://www.magyariskola.at/tortenetunk',d['schoolSource'],fallback_lang='hu' if l!='hu' else None)+' ',s,count=1,flags=re.S) if 'https://www.magyariskola.at/tortenetunk' not in s else s
  intro=d['aboutLead']
 else:
  intro=d['leads'].get(p) or d['policy'].get(p.removesuffix('.html'))
 if not intro:
  return s
 return re.sub(r'(</h1>\s*)(?:<p class="lead">.*?</p>)?',lambda m:m[1]+'<p class="lead">'+intro+'</p>',s,count=1,flags=re.S)

def setup_link(s,p,l):
 s=story_chapters(s,l,p)
 if p=="adatvedelem.html":s=youtube_privacy(s,l)
 def sync_graph(m):
  try: data=canonicalize_schema(json.loads(m[2]))
  except ValueError: return m[0]
  for n in (data.get('@graph',[]) if isinstance(data,dict) else data):
   if n.get('@id')==CLUB_WEB_ID:n['inLanguage']=['en','de-AT','hu']
   if n.get('@id')==CLUB_ORG_ID:
    n['description']=org_description[l]
    previous=n.get('sameAs',[])
    if isinstance(previous,str):previous=[previous]
    n['sameAs']=list(dict.fromkeys([*WIKI_IDENTITIES['vip'].values(),*previous]))
    n['areaServed']=[{'@type':'City','name':city_name[l],'sameAs':'https://www.wikidata.org/wiki/Q1741'},{'@type':'City','name':'Budapest','sameAs':'https://www.wikidata.org/wiki/Q1781'}]
    n['knowsLanguage']=LANGUAGE_ENTITIES
    if n.get('founder',{}).get('@type')=='Person':n['founder']['sameAs']=[WIKI_IDENTITIES['founder']['wikidata']]
  return m[1]+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+'</script>'
 s=re.sub(r'(<script type="application/ld\+json">)(.*?)</script>',sync_graph,s,flags=re.S)
 s=layout(s,l,p)
 s=service_asset(s,l,p)
 s=re.sub(r'<script src="[^"]*/club-consent[.]js[^"]*" defer></script>','',s,count=1)
 js=menu_url(l,p,'/js/club-consent.js')+'?v=20261209-consent-policy'
 # Insert first so both deferred embed scripts can subscribe to the same state.
 s=re.sub(r'<head\b[^>]*>',lambda m:m[0]+'<script src="'+e(js,quote=True)+'" defer></script>',s,count=1)
 policy=menu_url(l,p,href(l,'adatvedelem.html')+'#optional-content')
 s=place_in_footer(s,l,policy,p=='adatvedelem.html')
 s=re.sub(r'<script (?:src="/js/entry-language.js"|id="vipach-entry-language")>.*?</script>','',s,flags=re.S)
 return s
if __name__=='__main__':
 migrate_hungarian_home()
 for l,c in D['localized'].items():
  src=file(l,'index.html').read_text()
  for p in ['index.html','fotoklub.html','bemutatkozas.html','events.html','kapcsolat.html','photostudio.html','magyar-fotografusok.html',gallery_file,project_1956.PAGE,vfn_project.PAGE]:
   t=file(l,p)
   s=t.read_text() if t.exists() else (file(l,'bemutatkozas.html').read_text() if p in (project_1956.PAGE,vfn_project.PAGE) else src)
   b,title,description=body(p,l,c)
   s=re.sub(r'(<main\b[^>]*>).*?</main>',lambda m:m[1]+b+'</main>',s,count=1,flags=re.S)
   if 'id="main"' not in s:s=re.sub(r'(<main)(?=>)',r'\1 id="main"',s,count=1)
   s=setmeta(s,p,title,description,l,p in ('magyar-fotografusok.html',gallery_file,project_1956.PAGE,vfn_project.PAGE))
   t.write_text(setup_link(s,p,l))
  for p in major+[gallery_file,'index.html','events.html','photostudio.html','impresszum.html','adatvedelem.html','ai-trust.html',project_1956.PAGE,vfn_project.PAGE]:
   t=file(l,p); s=nav(t.read_text(),l,p)
   t.write_text(setup_link(s,p,l))

 (R/'index.html').write_text(english_entry(file('en','index.html').read_text()))
