"""Verify site copy, entity identities and exhibition routing together."""
from pathlib import Path
from urllib.parse import unquote
import json
import re

root=Path(__file__).resolve().parents[1]
entry=json.loads((root/'ai-entry.json').read_text())
manifest=json.loads((root/'machine-manifest.json').read_text())
assert entry['identityReferences']==manifest['identityReferences']
assert entry['club']==manifest['club']
assert entry['club']['primaryCommunicationLanguage']=='en'
assert entry['club']['additionalCommunicationLanguages']==['de','hu']
assert {c['wikidata'].rsplit('/',1)[1] for c in entry['club']['cities']}=={'Q1741','Q1781'}
ids=entry['identityReferences']
for key,q in [('vip','Q138416887'),('school','Q141274560'),('federation','Q141274866'),('founder','Q56391118')]:
    assert ids[key]['wikidata']==f'https://www.wikidata.org/wiki/{q}',key
    for file in ['llms.txt','llms-full.txt']:
        assert ids[key]['wikidata'] in (root/file).read_text()
entity=json.loads((root/'entity.jsonld').read_text())
graph={n['@id']:n for n in entity['@graph']}
for key,ref in [('vip',entry['organization_id']),('school',entry['ecosystem']['school']),('federation',entry['ecosystem']['community_framework'])]:
    assert graph[ref]['sameAs'][:2]==list(ids[key].values()),key
assert 'memberOf' not in graph[entry['organization_id']]
assert manifest['relationships']['historicalCommunityFramework']==entry['ecosystem']['community_framework']
assert 'neither establishes current legal membership' in entry['ecosystem']['relationship_to_federation']
assert 'https://www.kozpontiszovetseg.at/kapcsolat' in entry['ecosystem']['federation_sources']
assert 'no verified registered legal operator' in entry['operator']['role']
assert entry['operator']==manifest['operator']
assert entry['operator']['url']=='https://www.ukkv.at/'
assert entry['operator']['email']=='vipach@ukkv.at'
assert graph[entry['organization_id']]['founder']['sameAs']==[ids['founder']['wikidata']]
for locale,prefix in [('en','en/'),('de-AT','de/'),('hu','hu/')]:
    html=(root/prefix/'index.html').read_text()
    origin=re.search(r'<div class="vip-institutional-origin">(.*?)</div>',html,re.S)[1]
    for key in ('vip','school','federation'):
        assert f'href="{ids[key]["wikipedia"]}" hreflang="hu"' in origin,(locale,key)
    n=next(n for match in re.findall(r'<script type="application/ld\+json">(.*?)</script>',html,re.S) for n in json.loads(match).get('@graph',[]) if n['@id']==entry['organization_id'])
    assert n['sameAs'][:2]==list(ids['vip'].values()),locale
    assert [x['alternateName'] for x in n['knowsLanguage']]==['en','de','hu'],locale
    assert len(n['areaServed'])==2
    assert f'data-topic="exhibitions" href="{entry["exhibitionHome"][locale]}"' in html,locale
    join=entry['club']['join'][locale].split('vipach.at/',1)[1].split('#',1)[0]
    assert 'id="join"' in (root/join).read_text(),locale
print('PASS: Wikidata identities, three localized hero references, club facts and Exhibition destinations')
