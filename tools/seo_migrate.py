#!/usr/bin/env python3
"""One-time, idempotent migration of VIPACH's source generator to durable SEO metadata."""
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
build = root / "build.py"
text = build.read_text(encoding="utf-8")

old_head = '''HEAD = """<!DOCTYPE html>\n<html lang="hu">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{title}</title>\n<meta name="description" content="{description}">\n<link rel="icon" href="{img}logo.png">\n<link rel="stylesheet" href="css/style.css">\n</head>\n<body>\n"""'''

new_head = '''HEAD = """<!DOCTYPE html>\n<html lang="hu">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{title}</title>\n<meta name="description" content="{description}">\n<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">\n<link rel="canonical" href="{canonical}">\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="VIPACH – Vienna Photo Art &amp; Creative Hub">\n<meta property="og:title" content="{title}">\n<meta property="og:description" content="{description}">\n<meta property="og:url" content="{canonical}">\n<meta property="og:image" content="https://www.vipach.at/images/hero-home.jpg">\n<meta name="twitter:card" content="summary_large_image">\n<link rel="icon" href="{img}logo.png">\n<link rel="stylesheet" href="css/style.css">\n</head>\n<body>\n"""'''

old_page = '''def page(filename, title, description, current, body):\n    html = (\n        HEAD.format(title=title, description=description, img=IMG)\n        + nav(current)'''
new_page = '''def page(filename, title, description, current, body):\n    canonical = "https://www.vipach.at/" if filename == "index.html" else f"https://www.vipach.at/{filename}"\n    html = (\n        HEAD.format(title=title, description=description, img=IMG, canonical=canonical)\n        + nav(current)'''

if old_head in text:
    text = text.replace(old_head, new_head, 1)
elif new_head not in text:
    raise SystemExit("HEAD source anchor changed; refusing unsafe migration")

if old_page in text:
    text = text.replace(old_page, new_page, 1)
elif new_page not in text:
    raise SystemExit("page() source anchor changed; refusing unsafe migration")

build.write_text(text, encoding="utf-8")
subprocess.run(["python3", str(build)], cwd=root, check=True)

html_files = sorted(root.glob("*.html"))
if not html_files:
    raise SystemExit("No generated HTML files found")
for path in html_files:
    data = path.read_text(encoding="utf-8")
    expected = "https://www.vipach.at/" if path.name == "index.html" else f"https://www.vipach.at/{path.name}"
    checks = [
        f'<link rel="canonical" href="{expected}">',
        '<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">',
        f'<meta property="og:url" content="{expected}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    missing = [item for item in checks if item not in data]
    if missing:
        raise SystemExit(f"Metadata verification failed for {path.name}: {missing}")
print(f"SEO source migration verified across {len(html_files)} generated pages")
