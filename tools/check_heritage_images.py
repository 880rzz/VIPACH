from pathlib import Path
import hashlib,json,re
R=Path(__file__).resolve().parents[1]
assets=json.loads((R/'data/heritage-images.json').read_text())['images']
rights={a['path']:a for a in json.loads((R/'private-build/staging/site-asset-rights.json').read_text())['assets']}
roster={p['id'] for p in json.loads((R/'data/hungarian-photographers.json').read_text())['photographers']}
assert assets and {k.split('--',1)[0] for k in assets}<=roster
featured=json.loads((R/'data/heritage-featured.json').read_text())
assert set(featured)==roster
for ident,img in assets.items():
 p=R/img['path']
 assert img['role'] in ('work','portrait') and img['path']==f'images/heritage/{ident}.webp'
 if '--' in ident:
  suffix=ident.split('--',1)[1]
  assert (suffix,img['role']) in {('portrait','portrait'),('featured','work')}
 assert img['width']>0 and img['height']>0 and p.stat().st_size<170000
 actual=hashlib.sha256(p.read_bytes()).hexdigest()
 assert actual==img['sha256']==rights[img['path']]['sha256']
 a=rights[img['path']]
 assert a['publicationStatus']=='approved-for-public-display' and a['licenseVerificationStatus']=='verified'
 assert a['permissionSource']=='wikimedia-commons-per-file' and a['permittedUses']==['public-website-editorial-heritage-profile']
 assert img['source'].startswith('https://commons.wikimedia.org/wiki/File:') and img['source'] in a['permissionEvidence']
 assert img['licenseUrl'] in a['permissionEvidence'] and img['credit']
 assert re.fullmatch(r'https://creativecommons.org/(?:licenses/by(?:-sa)?/[234]\.0(?:/igo|/de)?|publicdomain/(?:zero|mark)/1\.0)/?',img['licenseUrl'])
for prefix in ['', 'en/', 'de/']:
 s=(R/prefix/'magyar-fotografusok.html').read_text()
 assert s.count('heritage-profile"')==18
 assert s.count('class="heritage-image"')==len(assets)
 for k,img in assets.items():
  a=s.split('id="'+k.split('--',1)[0]+'"',1)[1].split('</article>',1)[0]
  assert ('../' if prefix else '')+img['path'] in a and img['source'] in a and img['licenseUrl'] in a
 for profile,item in featured.items():
  a=s.split('id="'+profile+'"',1)[1].split('</article>',1)[0]
  assert item['work']['url'] in a and 'class="heritage-featured"' in a
  if 'portrait' in item:
   assert item['portrait']['url'] in a and 'class="heritage-portrait-source"' in a
  else:
   possible=assets.get(profile+'--portrait',assets.get(profile))
   assert possible and (possible['role']=='portrait' or profile=='lucien-herve')
   assert possible['path'] in a
 assert 'upload.wikimedia.org' not in s
print(f'PASS: {len(assets)} directly verified rights records, exact local bytes and credit in all three languages.')
