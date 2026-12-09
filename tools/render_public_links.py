from pathlib import Path
import re
language={
 'en':('Message Norbert on WhatsApp','Chat with Norbert on WhatsApp'),
 'de':('Norbert per WhatsApp schreiben','Norbert per WhatsApp kontaktieren'),
 'hu':('Írj Norbertnek WhatsAppon','Kapcsolat Norberttel WhatsAppon')}
PUBLIC_LINKS_VERSION='vipach-member-privacy-20261209'

def css_path(depth):
 return ('../'*depth or './')+'css/public-links.css?v='+PUBLIC_LINKS_VERSION

def enhance(s,locale,internal,css):
 current=re.compile(r'href="(?:/|(?:\.\.?/)*)css/public-links\.css(?:\?[^"]*)?"')
 if current.search(s):s=current.sub(lambda _: f'href="{css}"',s,count=1)
 else:s=s.replace('</head>',f'<link rel="stylesheet" href="{css}"></head>',1)
 def mark(m):
  url,head,body=m[2],m[1],m[3]
  if any(url==a or url.startswith(a+'/') or url.startswith(a+'?') or url.startswith(a+'#') for a in internal):return m[0]
  body=re.sub(r'<span\b[^>]*>\s*↗\s*</span>|\s*↗', '',body)
  return head+body+'</a>'
 s=re.sub(r'(<a\b[^>]*?\bhref=["\'](https?://[^"\']+)["\'][^>]*>)([\s\S]*?)</a>',mark,s,flags=re.I)
 if 'class="vipach-wa"' not in s and '</body>' in s:
  text,aria=language[locale]
  tag=f'<a class="vipach-wa" href="https://wa.me/4367761655592" rel="noopener noreferrer" aria-label="{aria}: +43 677 616 55592"><span>{text}</span><strong dir="ltr">+43 677 616 55592</strong></a>'
  s=s.replace('</body>',tag+'</body>',1)
 return s
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 for loc in ['en','de','hu']:
  folder=root if loc=='hu' else root/loc
  for p in [*folder.glob('*.html'),*folder.glob('*/index.html')]:
   if p.parent!=folder and p.parent.name not in ('eletemkepe','asilikeit','hu'):continue
   s=p.read_text()
   if '<main' not in s or 'http-equiv="refresh"' in s:continue
   depth=len(p.relative_to(root).parts)-1
   css=css_path(depth)
   n=enhance(s,'en' if p==root/'index.html' else loc,['https://www.vipach.at','https://vipach.at'],css)
   if n!=s:p.write_text(n)
