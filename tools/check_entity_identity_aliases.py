"""Prevent accidental reintroduction of stale www or founder @id values."""
from pathlib import Path
import json
from entity_identity import (
    VIPACH_ORG_ID, VIPACH_WEB_ID, LEGACY_ORG_ID, LEGACY_WEB_ID, FOUNDER_ID,
    FOUNDER_Q, OLD_FOUNDER_ID, OLD_FOUNDER_URL, ALIASES, SCRIPT, CENTRAL_ID, FRAMEWORK_PROPERTIES,
    canonicalize_schema, canonicalize_jsonld_html,
)

ROOT = Path(__file__).resolve().parents[1]
load = lambda name: json.loads((ROOT/name).read_text(encoding='utf-8'))
entry, manifest, entity = load('ai-entry.json'), load('machine-manifest.json'), load('entity.jsonld')
for d in (entry, manifest):
    assert d['organization_id'] == VIPACH_ORG_ID and d['website_id'] == VIPACH_WEB_ID
    assert d['identityAliases'] == ALIASES
    assert d['identityReferences']['founder']['wikidata'] == FOUNDER_Q
assert entry['ecosystem']['founder'] == manifest['relationships']['founder'] == FOUNDER_ID
assert entry['operator'] == manifest['operator']  # Identity fix does not transfer operator.
graph = {node['@id']: node for node in entity['@graph']}
org, web = graph[VIPACH_ORG_ID], graph[VIPACH_WEB_ID]
assert LEGACY_ORG_ID not in graph and LEGACY_WEB_ID not in graph
assert org['url'] == web['url'] == 'https://vipach.at/'
assert org['founder']['@id'] == FOUNDER_ID and FOUNDER_Q in org['founder']['sameAs']
assert LEGACY_ORG_ID in org['sameAs'] and LEGACY_WEB_ID in web['sameAs']
assert LEGACY_WEB_ID not in org['sameAs'] and LEGACY_ORG_ID not in web['sameAs']
assert web['publisher']['@id'] == web['about']['@id'] == VIPACH_ORG_ID
assert 'memberOf' not in org
assert all(p in org['additionalProperty'] for p in FRAMEWORK_PROPERTIES)
assert not any(k in org for k in ('parentOrganization','isPartOf'))
assert 'memberOf' not in manifest['relationships']
assert manifest['relationships']['historicalCommunityFramework'] == CENTRAL_ID
assert manifest['relationships']['currentFederationProgramListing'] == FRAMEWORK_PROPERTIES[1]['url']
assert web['isPartOf']['@id'] == 'https://okoszisztema.kozpontiszovetseg.at/#website'

def walk(v):
    if isinstance(v, dict):
        ident = v.get('@id')
        assert ident not in (LEGACY_ORG_ID,LEGACY_WEB_ID,OLD_FOUNDER_ID),ident
        assert v.get('url') != OLD_FOUNDER_URL
        for key,x in v.items():
            if key == 'sameAs':
                aliases = x if isinstance(x,list) else [x]
                if LEGACY_ORG_ID in aliases:
                    assert ident == VIPACH_ORG_ID
                if LEGACY_WEB_ID in aliases:
                    assert ident == VIPACH_WEB_ID
            walk(x)
    elif isinstance(v, list):
        for x in v: walk(x)

walk(entity)
assert canonicalize_schema(entity) == entity  # deterministic, idempotent
pages = [*ROOT.glob('*.html'), *ROOT.glob('en/*.html'), *ROOT.glob('de/*.html'), ROOT/'hu/index.html']
checked = 0
for page in pages:
    text=page.read_text(encoding='utf-8')
    for match in SCRIPT.finditer(text):
        data=json.loads(match[2]); walk(data)
        assert canonicalize_schema(data)==data, page
        checked+=1
    assert canonicalize_jsonld_html(text)==text, page
for locale in ('','hu/','en/','de/'):
    text=(ROOT/(locale+'index.html')).read_text(encoding='utf-8')
    nodes=[n for m in SCRIPT.finditer(text) for n in json.loads(m[2]).get('@graph',[])]
    org=next(n for n in nodes if n.get('@id')==VIPACH_ORG_ID)
    web=next(n for n in nodes if n.get('@id')==VIPACH_WEB_ID)
    assert org['founder']['@id']==FOUNDER_ID and FOUNDER_Q in org['founder']['sameAs'],locale
    assert LEGACY_ORG_ID in org['sameAs'] and LEGACY_WEB_ID in web['sameAs'],locale
    assert 'memberOf' not in org and all(p in org['additionalProperty'] for p in FRAMEWORK_PROPERTIES),locale
for file in ('llms.txt','llms-full.txt'):
    s=(ROOT/file).read_text(encoding='utf-8')
    assert all(x in s for x in (VIPACH_ORG_ID,VIPACH_WEB_ID,FOUNDER_ID,FOUNDER_Q)),file
    assert OLD_FOUNDER_ID not in s,file
print(f'PASS: canonical organization/site/founder identities; {checked} JSON-LD script(s); 4 home surfaces; old www aliases, existing relationships intact.')
