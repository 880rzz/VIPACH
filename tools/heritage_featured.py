"""Localized featured work and portrait-source annotations for the heritage guide."""
from html import escape as e
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
FEATURED = json.loads((ROOT / 'data/heritage-featured.json').read_text())
LABEL = {
 'hu': ('Portré a forrásoldalon', 'Kiemelt mű', 'A mű megtekintése a forrásoldalon', 'További mű a válogatásból'),
 'en': ('Portrait at the source', 'Featured work', 'View the work at the source', 'Another work in the selection'),
 'de': ('Porträt auf der Quellseite', 'Ausgewähltes Werk', 'Werk auf der Quellseite ansehen', 'Ein weiteres Werk aus der Auswahl'),
}

def named_link(link, url, label, name):
 return link(url,label,'heritage-featured-link').replace('<a ',f'<a aria-label="{e(label + ": " + name,quote=True)}" ',1)

def portrait_source(ident, lang, link, name):
 item = FEATURED[ident].get('portrait')
 return '<p class="heritage-portrait-source">'+named_link(link,item['url'],LABEL[lang][0],name)+'</p>' if item else ''

def featured_work(ident, lang, link, visual=''):
 item = FEATURED[ident]['work']
 return (
  '<div class="heritage-featured"><h4>'+e(LABEL[lang][1])+'</h4>'
  +'<p class="heritage-featured-title"><strong>'+e(item['title'])+'</strong>'
  +(' · '+e(item['year']) if item.get('year') else '')+'</p>'
  +visual+'<p class="heritage-featured-description">'+e(item['description'][lang])+'</p>'
  +named_link(link,item['url'],LABEL[lang][2],item['title'])+'</div>'
 )


def additional_work(lang, visual):
 return '<div class="heritage-featured heritage-additional"><h4>'+e(LABEL[lang][3])+'</h4>'+visual+'</div>' if visual else ''
