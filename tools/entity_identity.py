"""Canonical VIPACH and founder identifiers, with backward-compatible host aliases.

The www VIPACH entry resolves to the same apex site; old graph identifiers
remain explicit sameAs aliases, not separate nodes. Person identity follows
the ART canonical #about node and Wikidata Q56391118.
"""
import json
import re

VIPACH_ORG_ID = 'https://vipach.at/#organization'
VIPACH_WEB_ID = 'https://vipach.at/#website'
LEGACY_ORG_ID = 'https://www.vipach.at/#organization'
LEGACY_WEB_ID = 'https://www.vipach.at/#website'
FOUNDER_ID = 'https://www.banhalmi.art/#about'
FOUNDER_URL = 'https://www.banhalmi.art/'
FOUNDER_Q = 'https://www.wikidata.org/wiki/Q56391118'
OLD_FOUNDER_ID = 'https://www.banhalmi.art/norbert-banhalmi#person'
OLD_FOUNDER_URL = 'https://www.banhalmi.art/norbert-banhalmi'
ID_MAP = {LEGACY_ORG_ID: VIPACH_ORG_ID, LEGACY_WEB_ID: VIPACH_WEB_ID, OLD_FOUNDER_ID: FOUNDER_ID}
ALIASES = {'organization': [LEGACY_ORG_ID], 'website': [LEGACY_WEB_ID]}
ALIASES_FOR_ID = {VIPACH_ORG_ID: LEGACY_ORG_ID, VIPACH_WEB_ID: LEGACY_WEB_ID}
SCRIPT = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)


def canonicalize_schema(value):
    """Update only identity fields; leave each public relationship untouched."""
    if isinstance(value, list):
        return [canonicalize_schema(x) for x in value]
    if not isinstance(value, dict):
        return value
    out = {k:canonicalize_schema(v) for k,v in value.items()}
    old = out.get('@id')
    if isinstance(old, str) and old in ID_MAP:
        out['@id'] = ID_MAP[old]
    if out.get('@id') == FOUNDER_ID and out.get('url') == OLD_FOUNDER_URL:
        out['url'] = FOUNDER_URL
    if out.get('@id') == FOUNDER_ID and out.get('@type') == 'Person':
        previous = out.get('sameAs', [])
        if isinstance(previous, str):
            previous = [previous]
        out['sameAs'] = list(dict.fromkeys([FOUNDER_Q, *previous]))
    alias = ALIASES_FOR_ID.get(out.get('@id')) if isinstance(out.get('@id'),str) else None
    if alias and out.get('@type') in ('Organization','WebSite'):
        previous = out.get('sameAs', [])
        if isinstance(previous, str):
            previous = [previous]
        out['sameAs'] = list(dict.fromkeys([*previous, alias]))
    return out


def canonicalize_jsonld_html(text):
    """Update only changed JSON-LD script bodies; preserve all other bytes."""
    def sub(match):
        data = json.loads(match[2])
        result = canonicalize_schema(data)
        if result == data:
            return match[0]
        return match[1] + json.dumps(result, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c') + match[3]
    return SCRIPT.sub(sub,text)
