#!/usr/bin/env python3
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

# Fix asset paths for clean-URL detail pages generated one/two directories deep.
for slug in ('eletemkepe','asilikeit'):
    p=ROOT/slug/'index.html'
    if p.exists():
        s=p.read_text(encoding='utf-8').replace('href="css/style.css"','href="../css/style.css"').replace('src="../js/main.js"','src="../js/main.js"')
        p.write_text(s,encoding='utf-8')
    for lang in ('en','de'):
        p=ROOT/lang/slug/'index.html'
        if p.exists():
            s=p.read_text(encoding='utf-8').replace('href="../css/style.css"','href="../../css/style.css"').replace('src="../js/main.js"','src="../../js/main.js"')
            p.write_text(s,encoding='utf-8')

# Static cutover rule: artist-profile links on the old Wix host may not survive the domain move.
# Keep a link only for profiles independently verified as retrievable in the migration audit.
verified={
 'https://www.vipach.at/artist/norbertbanhalmi',
 'https://www.vipach.at/artist/zoltankondits',
 'https://www.vipach.at/artist/nagymarton',
}
for p in [ROOT/'eletemkepe/index.html',ROOT/'asilikeit/index.html',ROOT/'en/eletemkepe/index.html',ROOT/'en/asilikeit/index.html',ROOT/'de/eletemkepe/index.html',ROOT/'de/asilikeit/index.html']:
    if not p.exists(): continue
    s=p.read_text(encoding='utf-8')
    import re
    def repl(m):
        url=m.group(1); label=m.group(2)
        if url in verified:
            return m.group(0)
        return '<span class="profile-archived" title="Legacy Wix artist profile preserved in migration inventory">'+label+'</span>'
    s=re.sub(r'<a href="(https://www\.vipach\.at/artist/[^"]+)" target="_blank" rel="noopener">([^<]+)</a>', repl, s)
    p.write_text(s,encoding='utf-8')

print('Exhibition asset paths and legacy artist links normalized.')
