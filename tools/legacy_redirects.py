"""Render exact former Wix paths, without guessing unknown redirects."""
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
import json
import re

ROOT = Path(__file__).resolve().parents[1]
ROUTES = ROOT / 'tools/legacy-routes.json'
HOST = 'https://vipach.at'


def route_map():
    result = {}
    for route, target in json.loads(ROUTES.read_text(encoding='utf-8')).items():
        parsed = urlsplit(target)
        assert re.fullmatch(r'/(?:[\w-]+/)*[\w-]+', route), route
        assert parsed.scheme == 'https' and parsed.netloc in {'vipach.at', 'exhibition.vipach.at'}, target
        assert parsed.path.startswith('/') and not parsed.query and parsed.path.rstrip('/') != route, target
        if parsed.netloc == 'vipach.at':
            assert (ROOT / parsed.path.lstrip('/')).is_file(), target
        result[route.lstrip('/') + '/index.html'] = target
    return result


def html_for(target):
    target = escape(target, quote=True)
    return ('<!doctype html>\n<html lang="hu"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<link rel="canonical" href="{target}"><meta http-equiv="refresh" content="0;url={target}">'
            '<title>A VIPACH-oldal új címe</title></head>'
            f'<body><main><p>Az oldal új címen érhető el. <a href="{target}">Tovább az oldalra</a>.</p>'
            '</main></body></html>\n')


def verify(root=ROOT):
    for file, target in route_map().items():
        p = root / file
        assert p.read_text(encoding='utf-8') == html_for(target), file


if __name__ == '__main__':
    for file, target in route_map().items():
        path = ROOT / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html_for(target), encoding='utf-8')
    verify()
    print(f'Rendered {len(route_map())} narrow legacy landing pages.')
