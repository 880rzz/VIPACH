#!/usr/bin/env python3
"""Generates the static VIPACH site pages from templates below.
Run: python3 build.py
Pure stdlib, no dependencies. Regenerates every *.html file in this folder
(except nothing to preserve) from the PAGES dict.
"""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

IMG = "images/"  # local copies (see images/README.md + download-images.sh)

NAV = """
<header class="site-header">
  <div class="wrap nav-bar">
    <a href="index.html" class="brand">
      <span class="brand-mark" aria-hidden="true">V</span>
      V I P A C H
    </a>
    <button class="menu-toggle" type="button" aria-label="Menü megnyitása" aria-expanded="false" aria-controls="site-nav">&#9776;</button>
    <nav class="nav-links" id="site-nav" aria-label="Fő navigáció">
      <div class="has-sub">
        <a href="bemutatkozas.html" class="top-link {a_bemutatkozas}">Mi a VIPACH Fotóklub? ▾</a>
        <div class="sub-menu">
          <a href="bemutatkozas.html">Bemutatkozás</a>
          <a href="https://blog.banhalmi.art" target="_blank" rel="noopener">Hírek / beszámolók</a>
          <a href="fotokiallitasok.html">Kiállításaink</a>
          <a href="media-megjelenesek.html">Sajtómegjelenések</a>
        </div>
      </div>
      <a href="photostudio.html" class="top-link {a_photostudio}">Fotószerkesztő app</a>
      <a href="events.html" class="top-link {a_events}">Eseményeink</a>
      <a href="fotoklub.html" class="top-link">Heti Fotóklub</a>
      <div class="has-sub">
        <button class="top-link" type="button" aria-expanded="false">Projektek 25/26 ▾</button>
        <div class="sub-menu">
          <a href="post/56-a-jovo-szemevel/">'56 a Jövő Szemével | 2026</a>
          <a href="/eletemkepe/">Életem képe | 2025</a>
          <a href="/asilikeit/">As I Like It Austria | 2025</a>
          <a href="https://www.magyariskola.at" target="_blank" rel="noopener">Iskolafelújítás | 2025</a>
          <a href="https://www.magyariskola.at" target="_blank" rel="noopener">Zongora kampány | 2025</a>
        </div>
      </div>
      <div class="has-sub">
        <button class="top-link" type="button" aria-expanded="false">Művészeti képzéseink ▾</button>
        <div class="sub-menu">
          <a href="https://www.magyariskola.at" target="_blank" rel="noopener">10–18 éveseknek</a>
          <a href="https://www.magyariskola.at" target="_blank" rel="noopener">Felnőtteknek</a>
        </div>
      </div>
      <div class="has-sub">
        <button class="top-link" type="button" aria-expanded="false">Közösségünk ▾</button>
        <div class="sub-menu">
          <a href="https://www.facebook.com/groups/vipach" target="_blank" rel="noopener">Nemzetközi Facebook csoport</a>
          <a href="https://chat.whatsapp.com/J5c9XmB0TF86ScXZJMOX2V" target="_blank" rel="noopener">Bécsi WhatsApp csoport</a>
        </div>
      </div>
      <div class="has-sub">
        <button class="top-link" type="button" aria-expanded="false">Szolgáltatásaink ▾</button>
        <div class="sub-menu">
          <a href="ajanlatkeres.html">Fotózás</a>
          <a href="galeria.html">Esemény fotózás</a>
          <a href="csapatepites.html">Csapatépítés</a>
          <a href="https://business.vipach.at" target="_blank" rel="noopener">Digitális entitás építés</a>
        </div>
      </div>
      <a href="kapcsolat.html" class="top-link {a_kapcsolat}">Kapcsolat</a>
      <div class="has-sub language-switcher">
        <button class="top-link" type="button" aria-expanded="false" aria-label="Nyelvválasztó">HU ▾</button>
        <div class="sub-menu">
          <a href="index.html" lang="hu" hreflang="hu">Magyar</a>
          <a href="en/" lang="en" hreflang="en">English</a>
          <a href="de/" lang="de" hreflang="de">Deutsch</a>
        </div>
      </div>
      <div class="nav-cta">
        <a href="https://photostudio.vipach.at" target="_blank" rel="noopener" class="btn btn-outline">PHOTOSTUDIO v.7</a>
        <a href="ajanlatkeres.html" class="btn btn-solid">Ajánlatkérés</a>
      </div>
    </nav>
  </div>
</header>
"""

FOOTER = """
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <h4>VIPACH</h4>
        <p>Vienna Photo Art &amp; Creative Hub — a Bécsi Magyar Iskola Fotóklubjából nőtt ki egy nemzetközi kreatív közösséggé. „Hozd elő magadból a Művészt!”</p>
        <div class="footer-social">
          <a href="https://instagram.com/vipachaustria" target="_blank" rel="noopener" aria-label="Instagram">IG</a>
          <a href="https://www.facebook.com/groups/vipach" target="_blank" rel="noopener" aria-label="Facebook">FB</a>
          <a href="https://www.linkedin.com/company/vipach" target="_blank" rel="noopener" aria-label="LinkedIn">in</a>
          <a href="https://www.youtube.com/@vipachaustria" target="_blank" rel="noopener" aria-label="YouTube">YT</a>
          <a href="https://chat.whatsapp.com/J5c9XmB0TF86ScXZJMOX2V" target="_blank" rel="noopener" aria-label="WhatsApp">WA</a>
        </div>
      </div>
      <div>
        <h4>Rólunk</h4>
        <a href="bemutatkozas.html">Bemutatkozás</a>
        <a href="fotokiallitasok.html">Kiállításaink</a>
        <a href="media-megjelenesek.html">Sajtómegjelenések</a>
        <a href="events.html">Eseményeink</a>
      </div>
      <div>
        <h4>Szolgáltatások</h4>
        <a href="ajanlatkeres.html">Fotózás</a>
        <a href="galeria.html">Esemény fotózás</a>
        <a href="csapatepites.html">Csapatépítés</a>
        <a href="https://business.vipach.at" target="_blank" rel="noopener">Digitális entitás építés</a>
      </div>
      <div>
        <h4>Kapcsolat</h4>
        <p>Schwedenplatz 2, 1010 Wien</p>
        <a href="tel:+4367761655592">+43 677 616 55592</a>
        <a href="mailto:office@vipach.at">office@vipach.at</a>
        <a href="kapcsolat.html">Kapcsolatfelvétel</a>
      </div>
    </div>
    <div class="footer-bottom">
      <span>&copy; 2026 VIPACH · Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetsége · ZVR: 079797621</span>
      <span>
        <a href="impresszum.html">Impresszum</a> ·
        <a href="impresszum.html#aszf">ÁSZF</a> ·
        <a href="impresszum.html#adatvedelem">Adatvédelem</a>
      </span>
    </div>
  </div>
</footer>
"""

HEAD = """<!DOCTYPE html>
<html lang="hu">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="VIPACH – Vienna Photo Art &amp; Creative Hub">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="https://www.vipach.at/images/hero-home.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{img}logo.png">
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<a class="skip-link" href="#main">Ugrás a tartalomhoz</a>
"""

TAIL = """
<script src="js/main.js"></script>
</body>
</html>
"""


def active(name, current):
    return "active" if name == current else ""


def nav(current):
    return NAV.format(
        img=IMG,
        a_bemutatkozas=active("bemutatkozas", current),
        a_photostudio=active("photostudio", current),
        a_events=active("events", current),
        a_kapcsolat=active("kapcsolat", current),
    )


def page(filename, title, description, current, body):
    # Editorial home/about/press pages have their own HU/EN/DE source of truth.
    # Never overwrite them with the retired commercial-site generator.
    if filename in ("index.html", "bemutatkozas.html", "media-megjelenesek.html", "fotokiallitasok.html", "events.html", "fotoklub.html", "photostudio.html", "kapcsolat.html", "impresszum.html", "adatvedelem.html", "ai-trust.html", "ajanlatkeres.html", "galeria.html", "csapatepites.html"):
        print("preserved editorial:", filename)
        return
    canonical = "https://www.vipach.at/" if filename == "index.html" else f"https://www.vipach.at/{filename}"
    html = (
        HEAD.format(title=title, description=description, img=IMG, canonical=canonical)
        + nav(current)
        + '<main id="main">'
        + body
        + '</main>'
        + FOOTER
        + TAIL
    )
    with open(os.path.join(ROOT, filename), "w", encoding="utf-8") as f:
        f.write(html)
    print("written:", filename)


# ---------------------------------------------------------------------------
# INDEX
# ---------------------------------------------------------------------------
index_body = f"""
<section class="hero">
  <div class="wrap hero-content">
    <span class="eyebrow">Vienna Photo Art &amp; Creative Hub</span>
    <h1>Hozd elő magadból a Művészt!</h1>
    <p class="lead">A Bécsi Magyar Iskola Fotóklubjának örökségétől a globális kreatív közösségig. Alapítva 2024-ben, ma már határokon átívelő művészeti mozgalom Bécs és Budapest szívében.</p>
    <div class="hero-actions">
      <a href="bemutatkozas.html" class="btn btn-solid">Bővebben rólunk</a>
      <a href="ajanlatkeres.html" class="btn btn-outline">Ajánlatot kérek</a>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="stats">
      <div class="stat"><h2>300+</h2><p>Tagunk Bécsben</p></div>
      <div class="stat"><h2>50+</h2><p>Profi fotós &amp; videós szakember</p></div>
      <div class="stat"><h2>2024</h2><p>Alapítva a BMI-ben</p></div>
      <div class="stat"><h2>2</h2><p>Dokumentált kiállítási projekt</p></div>
    </div>
  </div>
</section>

<section class="section-alt">
  <div class="wrap split">
    <div class="split-img">
      <img src="{IMG}hero-home.jpg" alt="VIPACH közösségi kiállításmegnyitó a CITYgalleryVIENNA-ban" loading="lazy" decoding="async">
    </div>
    <div class="split-text">
      <span class="eyebrow">Bemutatkozás</span>
      <h2>Egy tanteremből indultunk</h2>
      <p>A Bécsi Magyar Iskola Fotóklubjaként kezdtük 2024-ben. Ma már határokon átívelő kreatív közösség vagyunk Bécs és Budapest között — Bánhalmi Norbert fotóművész vezetésével, tanulással és közös alkotással.</p>
      <div class="quote-block">„A fotózás több, mint a pillanat megörökítése — ez egy út az önismerethez.”</div>
      <a href="bemutatkozas.html" class="btn btn-outline" style="margin-top:8px;">A teljes történetünk</a>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow">Legutóbbi kiállításaink</span>
      <h2>Kortárs fotóművészet Bécs szívében</h2>
      <p>NFC-vel hitelesített kiállítási sorozataink a CITYgalleryVIENNA-ban és partnergalériáinkban.</p>
    </div>
    <div class="spotlight">
      <div class="card">
        <img src="{IMG}exhibit-eletemkepe.jpg" alt="Életem képe kiállítás" loading="lazy" decoding="async">
        <div class="card-body">
          <span class="card-tag">2025 december</span>
          <h3>Életem képe</h3>
          <p>CITYgalleryVIENNA, Wien</p>
        </div>
      </div>
      <div class="card">
        <img src="{IMG}exhibit-asilikeit.jpg" alt="As I Like It Austria kiállítás" loading="lazy" decoding="async">
        <div class="card-body">
          <span class="card-tag">2025 december</span>
          <h3>As I Like It Austria</h3>
          <p>CITYgalleryVIENNA, Wien</p>
        </div>
      </div>
    </div>
    <p class="tac" style="margin-top:36px;"><a href="fotokiallitasok.html" class="btn btn-outline">Összes kiállítás megtekintése</a></p>
  </div>
</section>

<section class="section-alt">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow">Szolgáltatásaink</span>
      <h2>Amit a közösségünk nyújtani tud</h2>
      <p>Nonprofit háttérrel, közel 50 fős profi fotós és videós hálózattal állunk cégek, magánszemélyek és vállalkozók rendelkezésére Ausztriában és Magyarországon.</p>
    </div>
    <div class="grid grid-3">
      <div class="card">
        <div class="card-body">
          <h3>Fotózás</h3>
          <p>Esküvő, portré, rendezvény, termékfotózás — 50 fős hálózatunkból válassza ki a stílusához illő fotóst vagy videóst.</p>
          <a href="ajanlatkeres.html" class="btn btn-outline">Ajánlatot kérek</a>
        </div>
      </div>
      <div class="card">
        <div class="card-body">
          <h3>Esemény fotózás</h3>
          <p>C-level és diplomáciai elvárásoknak megfelelő rendezvényfotózás Bánhalmi Norbert szakmai vezetésével.</p>
          <a href="galeria.html" class="btn btn-outline">Referenciák</a>
        </div>
      </div>
      <div class="card">
        <div class="card-body">
          <h3>Csapatépítés</h3>
          <p>„Hozd elő magadból a Művészt!” — művészetalapú csapatépítő tréning vállalatoknak.</p>
          <a href="csapatepites.html" class="btn btn-outline">Részletek</a>
        </div>
      </div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow">Partnereink</span>
      <h2>Egy erős közösség tagjai vagyunk</h2>
    </div>
    <div class="grid grid-2">
      <div class="person">
        <span class="role">Anyaszervezet</span>
        <span class="name"><a href="https://kozpontiszovetseg.at" target="_blank" rel="noopener">Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetsége</a></span>
      </div>
      <div class="person">
        <span class="role">Otthonunk</span>
        <span class="name"><a href="https://magyariskola.at" target="_blank" rel="noopener">Bécsi Magyar Iskola (BMI)</a></span>
      </div>
    </div>
  </div>
</section>
"""
page(
    "index.html",
    "VIPACH | Vienna Photo Art & Creative Hub",
    "VIPACH — Vienna Photo Art & Creative Hub. A Bécsi Magyar Iskola Fotóklubjából nőtt nemzetközi kreatív közösség. Hozd elő magadból a Művészt!",
    "index",
    index_body,
)

# ---------------------------------------------------------------------------
# BEMUTATKOZÁS
# ---------------------------------------------------------------------------
bemutatkozas_body = f"""
<section class="hero" style="min-height:44vh;">
  <div class="wrap hero-content">
    <span class="eyebrow">Kik vagyunk mi?</span>
    <h1>A VIPACH története</h1>
    <p class="lead">A Bécsi Magyar Iskola egyik tanterméből indultunk, ma pedig már a globális művészeti világ kapuján kopogtatunk.</p>
  </div>
</section>

<section>
  <div class="wrap prose">
    <h2>A kezdetek: egy szikra a tanteremben</h2>
    <p>Minden 2024 őszén kezdődött. Eredetileg nem világmegváltó tervekkel, csupán egy egyszerű vággyal gyűltünk össze a Bécsi Magyar Iskola (BMI) falai között: 5 szülő, aki szeretett volna jobb fotókat készíteni. De hamar rájöttünk, hogy a közös alkotásban sokkal több erő van, mint gondoltuk.</p>
    <p>A lelkesedésünk lavinát indított el. A kis szülői körből 2025 áprilisára megalakult a BMI Fotoklub Wien, és alig egy év alatt egy több mint 300 fős, nyüzsgő, alkotó családdá nőttünk. Otthonunkat az Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetsége adja Bécs szívében, a Schwedenplatzon.</p>
    <p>Működésünk a kezdetektől fogva önfenntartó és közösségi. Mi, a tagok dobjuk össze, amire szükség van. Két közösségi finanszírozási művészeti kampányt is életre hívtunk, aminek eredményeként az iskola helyiségeit klimatizálni tudtuk, és egy új digitális zongorát is beszereztünk a gyerekeknek.</p>
  </div>
</section>

<section class="section-alt">
  <div class="wrap split reverse">
    <div class="split-img">
      <img src="{IMG}photo-community-duo.jpg" alt="VIPACH tagok a közösségben" loading="lazy" decoding="async">
    </div>
    <div class="split-text">
      <span class="eyebrow">Kik tartják mozgásban a klubot?</span>
      <h2>Nem tanárok és diákok — alkotótársak</h2>
      <p>A VIPACH-ot nem egy tanterv, hanem egymás iránti kíváncsiság tartja életben. Aki egyszer bejön csütörtökön, hamar rájön: itt mindenki tanít is, tanul is — a kezdő ugyanúgy hozzátesz a beszélgetéshez, mint a márkanagykövet.</p>
    </div>
  </div>
</section>

<section>
  <div class="wrap prose">

    <h2>Új név, ősi jelentés: megszületett a VIPACH</h2>
    <p>Ahogy a közösségünk túlnőtt a helyi kereteken, éreztük, hogy új identitásra van szükségünk. Így 2026. január 1-től felvesszük a VIPACH (Vienna Photo Art &amp; Creative Hub) nevet.</p>
    <p>Bár a név modernül hangzik, a jelentése mély: a szanszkrit „vipach” szó azt jelenti: „megérik”, „kifejlődik”, „beérik a gyümölcse”. Ez a mi hitvallásunk. Türelemmel és törődéssel kísérjük végig egymást azon az úton, amíg az érdeklődőből érett alkotó válik.</p>

    <h2>Miben hiszünk? A filozófiánk</h2>
    <p>Vezetőnk, Bánhalmi Norbert fotóművész és az OM System fényképezőgép gyártó cég márkanagykövete — aki mérnöki precizitását és katonai fegyelmét ötvözi a New York-i művészeti tanulmányaival — egyetlen mondatban foglalta össze a lényegünket:</p>
    <div class="quote-block">„A fotózás több, mint a pillanat megörökítése; ez egy út az önismerethez.”</div>
    <p>Nem a technika megszállottjai vagyunk. Szakmai támaszunkkal, Balogh Dávid művészettörténésszel és muzeológussal karöltve abban hiszünk, hogy a fényképezőgép csak egy eszköz, amivel önmagunkat és a világot fedezzük fel.</p>

    <h2>Hogyan tanulunk? Időutazás a mesterekkel</h2>
    <p>A felnőtt oktatásunk (Kreatív Fotósiskola) nem száraz tananyag — időutazásra hívunk. Tíz hónapon át minden hónapban egy-egy legenda bőrébe bújunk: egyik hónapban Henri Cartier-Bresson szemével lessük a pillanatot, a következőben Robert Capa bátorságával megyünk közel a témához. Nem azt tanuljuk meg, hogyan kell helyesen exponálni, hanem hogyan kell látni és történetet mesélni egyetlen képkockával.</p>
    <p>A Be Smart Kids Club egy interaktív, online kreatív műhely 10 és 18 év közötti fiataloknak. A telefon és a számítógép előtt töltött órákat valódi szupererővé transzformáljuk: a fiatalok megtanulnak értéket teremteni a kütyüikkel, olyan digitális tudást szerezve, amellyel akár a jövőbeni karrierjük alapjait is megteremthetik.</p>

    <h2>A múlt tisztelete, a jövő technológiája</h2>
    <ul>
      <li><strong>Digitális ujjlenyomat (NFC):</strong> Képeink keretébe speciális chipeket építünk. Ha a telefonodat hozzáérinted, azonnal látod a mű eredetét és történetét. Nálunk nincs hamisítvány.</li>
      <li><strong>Művészet a nemes célért (NFT):</strong> A legmodernebb digitális megoldásokat (Utility NFT) arra használtuk, hogy finanszírozzuk az 1956-os forradalom 70. évfordulójára készülő dokumentumfilmünket.</li>
    </ul>

    <h2>Mit adhatunk neked és a világnak?</h2>
    <h3>Cégeknek — „Hozd elő magadból a Művészt!”</h3>
    <p>Csapatépítő tréningünkön nem játékokat játszunk, hanem perspektívát váltunk. Megtanítjuk a munkatársaidat, hogy a mobiljuk kameráján keresztül empátiával és nyitottsággal forduljanak egymás felé. <a href="ajanlatkeres.html">Bővebben →</a></p>
    <h3>Megbízóknak — profi szakemberek</h3>
    <p>Ha fotósra vagy videósra van szükséged, közel 50 fős, profi hálózatunk (köztük márkanagykövetekkel) áll rendelkezésedre Ausztriában és Magyarországon. Nonprofit háttérrel működünk, a megbízásod nálunk támogatásként is megvalósulhat, tiszta és átlátható jogi keretek között. <a href="csapatepites.html">Bővebben →</a></p>
    <h3>Vállalkozóknak — prémium vizuális és digitális jelenlét Ausztriában</h3>
    <p>Magyar vállalkozóként Ausztriában nem elég jónak lenni — érthetőnek, láthatónak és bizalomépítőnek is kell lenni. A VIPACH for Business szolgáltatásával prémium szintű vizuális és digitális jelenlétet építünk magyar vállalkozóknak, cégvezetőknek és alkotóknak Bécsben és Ausztriában: executive portrét, brand fotózást, eseményfotózást, AI-alapú weboldalt, webes alkalmazást és kereső- illetve AI-kompatibilis digitális struktúrát készítünk. <a href="https://business.vipach.at" target="_blank" rel="noopener">Bővebben →</a></p>

    <h2>A jövőképünk: 2026 és azon túl</h2>
    <ul>
      <li><strong>New York-i zarándoklat:</strong> az USA 250. születésnapján a szabadságot kutatjuk lencséinken keresztül, tisztelegve a nagy elődök előtt.</li>
      <li><strong>Élő történelem AI-val:</strong> a mesterséges intelligencia segítségével hidat építünk a generációk között — soha nem hallott 1956-os emigráns interjúkat dolgozunk fel, és régi fotókat keltünk életre.</li>
    </ul>
    <p>A VIPACH mi vagyunk: egy művészeti kohó, ahol a hagyomány találkozik a jövővel, és ahol a közösség ereje valódi értéket teremt.</p>
  </div>
</section>
"""
page(
    "bemutatkozas.html",
    "Bemutatkozás | VIPACH – Vienna Photo Art & Creative Hub",
    "A VIPACH története: a BMI Fotoklub örökségétől a globális kreatív közösségig. Ismerd meg a filozófiánkat és a jövőképünket.",
    "bemutatkozas",
    bemutatkozas_body,
)

# ---------------------------------------------------------------------------
# KIÁLLÍTÁSAINK
# ---------------------------------------------------------------------------
exhibits = [
    ("exhibit-eletemkepe.jpg", "5. | Életem képe", "CITYgalleryVIENNA · Wien · 2025 december"),
    ("exhibit-asilikeit.jpg", "4. | As I like it Austria", "CITYgalleryVIENNA · Wien · 2025 december"),
    ("exhibit-femmefatale.jpg", "3. | Femme Fatale", "CITYgalleryVIENNA · Wien · 2025"),
    ("exhibit-en-a-no.jpg", "2. | Én a NŐ", "Bewusst Sein in Fokus · Wien · 2024"),
    ("exhibit-touch.jpg", "1. | Touch 2.0", "Spiritual Touch · München · 2024"),
]
exhibit_cards = "\n".join(
    f"""      <div class="card">
        <img src="{IMG}{img}" alt="{title}" loading="lazy" decoding="async">
        <div class="card-body"><h3>{title}</h3><p>{loc}</p></div>
      </div>"""
    for img, title, loc in exhibits
)
kiallitasok_body = f"""
<section class="hero" style="min-height:38vh;">
  <div class="wrap hero-content">
    <span class="eyebrow">Kiállításaink</span>
    <h1>Öt kiállítás, egy közös látásmód</h1>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="grid grid-3">
{exhibit_cards}
    </div>
  </div>
</section>
"""
page(
    "fotokiallitasok.html",
    "Kiállításaink | VIPACH – Vienna Photo Art & Creative Hub",
    "VIPACH fotókiállítások Bécsben és Münchenben: Életem képe, As I Like It Austria, Femme Fatale, Én a NŐ, Touch 2.0.",
    "fotokiallitasok",
    kiallitasok_body,
)

# ---------------------------------------------------------------------------
# SAJTÓMEGJELENÉSEK
# ---------------------------------------------------------------------------
media_body = f"""
<section class="hero" style="min-height:38vh;">
  <div class="wrap hero-content">
    <span class="eyebrow">Sajtómegjelenések</span>
    <h1>VIPACH a médiában</h1>
  </div>
</section>
<section>
  <div class="wrap prose">
    <p>Sajtómegjelenéseinket folyamatosan gyűjtjük ezen az oldalon. Ha cikket, interjút vagy médiaanyagot keres rólunk, vegye fel velünk a kapcsolatot az <a href="mailto:office@vipach.at">office@vipach.at</a> címen, vagy tekintse meg bemutatkozó cikkünket:</p>
    <ul>
      <li><a href="https://rolunk.at/magazin/sokan-mondjak-hogy-a-magyarok-nem-osszetartoak-szeretnem-bebizonyitani-hogy-ez-nem-igy-van/" target="_blank" rel="noopener">rolunk.at — „Sokan mondják, hogy a magyarok nem összetartóak…”</a></li>
    </ul>
  </div>
</section>
"""
# The multilingual editorial press pages are maintained as independent,
# evidence-checked pages. Do not overwrite them via this legacy generator.
# See media-megjelenesek.html, en/media-megjelenesek.html and de/media-megjelenesek.html.

# ---------------------------------------------------------------------------
# PHOTOSTUDIO
# ---------------------------------------------------------------------------
photostudio_body = f"""
<section class="hero" style="min-height:52vh;">
  <div class="wrap hero-content">
    <span class="eyebrow">Ingyenes eszköz minden alkotónak</span>
    <h1>VIPACH PHOTOSTUDIO v.7</h1>
    <p class="lead">Díjmentes, böngészőben futó fotóretusáló alkalmazás, amit a közösségünk tagjai és bárki más szabadon használhat.</p>
    <div class="hero-actions">
      <a href="https://photostudio.vipach.at" target="_blank" rel="noopener" class="btn btn-solid">Megnyitás — photostudio.vipach.at</a>
    </div>
  </div>
</section>
<section>
  <div class="wrap prose">
    <h2>Miért hoztuk létre?</h2>
    <p>Hiszünk abban, hogy a jó minőségű képszerkesztés nem lehet anyagi akadály a kreativitás útjában. A PHOTOSTUDIO egy folyamatosan fejlesztett, díjmentes retusáló eszköz, amit klubtagjainknak és a szélesebb alkotói közösségnek egyaránt szánunk.</p>
    <p>A tréningjeinken és a csapatépítő programjainkon résztvevők a Gemini &bdquo;Nano Banana&rdquo; nevű díjmentes AI képszerkesztő alkalmazást is megismerhetik, amivel professzionális szintre emelhetik vizuális kifejezésmódjukat.</p>
  </div>
</section>

<section class="section-alt">
  <div class="wrap split">
    <div class="split-img">
      <img src="{IMG}photo-studio-interior.jpg" alt="VIPACH stúdiótér Bécsben" loading="lazy" decoding="async">
    </div>
    <div class="split-text">
      <span class="eyebrow">Fizikai és digitális tér</span>
      <h2>A stúdiónk ugyanúgy nyitott, mint a szoftverünk</h2>
      <p>A PHOTOSTUDIO mögött nem egy elvont márka áll, hanem az a bécsi tér, ahol a klub ténylegesen dolgozik — világítással, háttérrel, egymás mellett ülve a monitorok előtt.</p>
    </div>
  </div>
</section>
"""
page(
    "photostudio.html",
    "VIPACH PHOTOSTUDIO v.7 — Díjmentes fotóretusáló minden alkotónak",
    "VIPACH PHOTOSTUDIO — ingyenes, böngészőben futó fotóretusáló alkalmazás minden alkotónak.",
    "photostudio",
    photostudio_body,
)

# ---------------------------------------------------------------------------
# EVENTS
# ---------------------------------------------------------------------------
events = [
    ("dec. 07.", "Életem képe | Közösségi fotókiállítás megnyitó", "CITYgalleryVIENNA · Ünnepélyes kiállítás megnyitó 🇦🇹🇭🇺 · 2025.12.07. 16:00–19:00"),
    ("nov. 30.", "„As I Like It Austria” | Közösségi fotókiállítás megnyitó", "CITYgalleryVIENNA · Ünnepélyes kiállítás megnyitó 🇦🇹🇭🇺 · 2025.11.30. 16:00–19:00"),
    ("nov. 23.", "Mesterséges Intelligencia alapozó játékosan, felnőtteknek — online kurzus", "Webinar · Van egy Gmail-fiókod? Ismerd meg a benne rejlő AI-lehetőségeket."),
    ("nov. 04.", "Fényképezés a Képzelet Határán: Man Ray, a Szürrealizmus Látnoka", "Webinar · Izgalmas online fotótörténeti előadás 14 éves kortól"),
]
events_items = "\n".join(
    f"""      <div class="timeline-item">
        <div class="date">{d}</div>
        <div><h3>{t}</h3><p>{desc}</p></div>
      </div>"""
    for d, t, desc in events
)
events_body = f"""
<section class="hero" style="min-height:38vh;">
  <div class="wrap hero-content">
    <span class="eyebrow">Naptár</span>
    <h1>Eseményeink</h1>
    <p class="lead">Kiállítás-megnyitók, workshopok és webináriumok Bécsben és online.</p>
  </div>
</section>

<section>
  <div class="wrap split">
    <div class="split-img">
      <img src="{IMG}photo-events-icerink.jpg" alt="Téli program a bécsi Rathausplatzon" loading="lazy" decoding="async">
    </div>
    <div class="split-text">
      <span class="eyebrow">Nem csak a stúdióban</span>
      <h2>Bécs a mi kültéri műtermünk</h2>
      <p>A klubtalálkozók mellett szezonális fotósétákat is szervezünk — a Rathausplatz korcsolyapályájától a Duna-parti őszi fényekig. A cél mindig ugyanaz: együtt nézni ugyanarra a városra, és mindenki mást lásson meg benne.</p>
    </div>
  </div>
</section>

<section class="section-alt">
  <div class="wrap">
    <div class="timeline">
{events_items}
    </div>
    <p style="color:var(--text-dim); margin-top:30px;">A teljes, élő eseménynaptárért és jelentkezésért látogass el a <a href="https://www.magyariskola.at" target="_blank" rel="noopener" style="color:var(--accent);">Bécsi Magyar Iskola</a> oldalára.</p>
  </div>
</section>
"""
page(
    "events.html",
    "Események | VIPACH – Fotós workshopok és kiállítások Bécsben",
    "VIPACH eseménynaptár: kiállítás-megnyitók, workshopok és online kurzusok Bécsben és Budapesten.",
    "events",
    events_body,
)

# ---------------------------------------------------------------------------
# AJÁNLATKÉRÉS (Fotózás szolgáltatás + form)
# ---------------------------------------------------------------------------
ajanlatkeres_body = f"""
<section class="hero" style="min-height:44vh;">
  <div class="wrap hero-content">
    <span class="eyebrow">Szolgáltatásaink · Fotózás</span>
    <h1>Találja meg álmai fotósát vagy videósát</h1>
    <p class="lead">Klubunk egyedülálló módon közel 50 hivatásos fotós és videós szakembert fog össze Ausztriában és Magyarországon.</p>
  </div>
</section>

<section>
  <div class="wrap prose">
    <p>Legyen szó bármilyen fotózási témáról — esküvő, portré, rendezvény, termékfotózás vagy éppen művészi alkotások —, nálunk biztosan megtalálja azt a profi vagy művész beállítottságú szakembert, aki a leginkább illeszkedik az Ön igényeihez.</p>
    <p>Büszkék vagyunk rá, hogy klubunk az OM System fényképezőgép márka támogatottja, így többek között a márka nagykövetei is elérhetőek nálunk, garantálva a legmagasabb minőséget és szakértelmet. Szolgáltatásaink lefedik egész Ausztriát és Magyarországot, így bárhol is legyen, számíthat ránk.</p>

    <h2>Nonprofit háttér és átlátható működés</h2>
    <p>A VIPACH az Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetsége része, amely egy nonprofit szervezet. Ha nem közvetlenül a szakemberrel szeretne szerződni, a fotózások adomány alapon is működhetnek — ekkor a szerződéskötés és a számlázás az egyesületen keresztül történik, biztosítva a teljes átláthatóságot és a jogi kereteket.</p>

    <h2>Így működik az árajánlatkérés</h2>
    <ul>
      <li><strong>1. Töltse ki az űrlapunkat</strong> — mondja el pontosan, mire van szüksége.</li>
      <li><strong>2. Személyre szabott ajánlatok</strong> — átnézzük az igényeit, és kiválasztjuk a legmegfelelőbb szakembereket.</li>
      <li><strong>3. Összehasonlítás és választás</strong> — bekérjük az árajánlatokat, Ön kényelmesen összehasonlíthatja és kiválaszthatja a legszimpatikusabbat.</li>
      <li><strong>4. Szerződéstervezet és biztonság</strong> — elkészítjük a mindkét felet védő szerződéstervezetet.</li>
    </ul>

    <h2>Fizetési feltételek</h2>
    <p>Amennyiben az egyesületen keresztül történik a megállapodás, a szerződés aláírását követően 50% előleg átutalását kérjük letétként, amit kizárólag a munka elkészülte után utalunk tovább a szolgáltatónak. A fennmaradó 50%-ot a képek leadását követő 3 munkanapon belül kell rendezni. A szerződés részletesen rögzíti a képek felhasználási jogát az Európai Uniós törvények alapján.</p>

    <h2>Mit tartalmaz egy jó fotós/videós szerződés?</h2>
    <ul>
      <li>A szolgáltatás pontos leírása (óraszám, képmennyiség, fájlformátum, leadási határidő)</li>
      <li>Díjazás és fizetési feltételek, plusz költségek (utazás, retusálás, stúdióbérlet)</li>
      <li>Felhasználási jogok (személyes vagy üzleti célú felhasználás)</li>
      <li>Az anyagok átadásának módja és határideje</li>
      <li>Vis maior és lemondási feltételek</li>
      <li>Adatvédelem (GDPR) és titoktartás</li>
    </ul>
    <p><a href="galeria.html">Referencia galéria megtekintése →</a></p>
  </div>
</section>

<section class="section-alt">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow">Árajánlatkérő űrlap</span>
      <h2>Kérjen ajánlatot néhány kattintással</h2>
      <p>Kérjük, adjon meg pontos információkat, hogy a legjobb szakembereket tudjuk ajánlani.</p>
    </div>
    <form class="form-card" data-static-form>
      <div class="form-grid">
        <div><label>Hogyan szólíthatjuk?</label><input type="text" name="name" required></div>
        <div><label>Telefonszáma</label><input type="tel" name="phone"></div>
        <div><label>Email címe</label><input type="email" name="email" required></div>
        <div><label>Hol szeretné a fotózást</label><input type="text" name="location"></div>
        <div><label>Mikor szeretné a fotózást</label><input type="text" name="date"></div>
        <div><label>Mekkora a költségkeret</label><input type="text" name="budget"></div>
        <div class="full"><label>Milyen fotózást szeretne</label><textarea name="details"></textarea></div>
        <div class="full"><label>Számlázási cím</label><input type="text" name="billing"></div>
      </div>
      <p class="form-note">Elküldéssel elfogadja az <a href="impresszum.html#adatvedelem">adatkezelési tájékoztatót</a>. Ez az űrlap statikus tárhelyen fut, ezért kérjük, a valódi beküldéshez kösse össze egy űrlap-szolgáltatóval (pl. Formspree, Netlify Forms), vagy írjon közvetlenül az <a href="mailto:office@vipach.at">office@vipach.at</a> címre.</p>
      <button type="submit" class="btn btn-solid" style="margin-top:16px; border:none; cursor:pointer;">Küldés</button>
      <p class="form-success" style="display:none; color:var(--accent); margin-top:14px;">Köszönjük! Kérése megérkezett hozzánk.</p>
    </form>
  </div>
</section>
"""
page(
    "ajanlatkeres.html",
    "Ajánlatkérés fotós / videós szolgáltatásra | VIPACH",
    "Kérjen ajánlatot közel 50 profi fotós és videós szakemberünktől Ausztriában és Magyarországon.",
    "ajanlatkeres",
    ajanlatkeres_body,
)

# ---------------------------------------------------------------------------
# GALÉRIA (Esemény fotózás)
# ---------------------------------------------------------------------------
galeria_body = f"""
<section class="hero" style="min-height:44vh;">
  <div class="wrap hero-content">
    <span class="eyebrow">Szolgáltatásaink · Esemény fotózás</span>
    <h1>Vásznunk a valóság, de az alkotásunk egy lélegző történet</h1>
  </div>
</section>

<section>
  <div class="wrap split reverse">
    <div class="split-img">
      <img src="{IMG}photo-gallery-opera.jpg" alt="Esemény fotózás a Bécsi Állami Operaház előtt" loading="lazy" decoding="async">
    </div>
    <div class="split-text">
      <span class="eyebrow">Egy este, egy történet</span>
      <h2>A pillanat, ami a jelentés miatt marad meg</h2>
      <p>Nem csupán dokumentáljuk az eseményeket, hanem vizuális narratívákat alkotunk. Ha Ön professzionális magyar fotóst keres Bécsben, a VIPACH alkotói közössége a legmagasabb vállalati és diplomáciai (C-level) elvárásokra kínál megoldást.</p>
    </div>
  </div>
</section>

<section class="section-alt">
  <div class="wrap prose">
    <p><a href="https://www.norbertbanhalmi.com" target="_blank" rel="noopener">Bánhalmi Norbert fotóművész</a> szakmai iránymutatásával azon dolgozunk, hogy a kiemelt rendezvényeket ne csupán megörökítsük, hanem elegáns képek formájában el is meséljük azok történetét. Bécsi székhelyű, de magyar kiválóságokból álló prémium fotós kollektívánk több mint 50 magasan képzett szakembert foglal magában — garantálva, hogy minden egyedi megrendelői vízióhoz pontosan azt a specialistát delegáljuk, aki tökéletesen rezonál az Ön elképzeléseivel.</p>
    <p>
      <a href="https://www.flickr.com/photos/vipach/albums/" target="_blank" rel="noopener" class="btn btn-outline">Referencia galéria (Flickr)</a>
      &nbsp;
      <a href="ajanlatkeres.html" class="btn btn-solid">Kérjen ajánlatot</a>
    </p>
  </div>
</section>
"""
page(
    "galeria.html",
    "Galéria | VIPACH – Esemény fotózás Bécsben",
    "Prémium esemény- és rendezvényfotózás Bécsben és Magyarországon, C-level és diplomáciai elvárásokra szabva.",
    "galeria",
    galeria_body,
)

# ---------------------------------------------------------------------------
# CSAPATÉPÍTÉS
# ---------------------------------------------------------------------------
csapatepites_body = f"""
<section class="hero" style="min-height:48vh;">
  <div class="wrap hero-content">
    <span class="eyebrow">Szolgáltatásaink · Csapatépítés</span>
    <h1>Hozd elő magadból a Művészt</h1>
    <p class="lead">Egy Bécs és Budapest központú fotós klubból nőtte ki magát egyedülálló, művészetalapú csapatépítő tréningünk.</p>
  </div>
</section>

<section>
  <div class="wrap prose">
    <h2>Több mint fotózás</h2>
    <p>A legtöbben feszengünk, ha fényképezőgép elé kell állnunk. A rossz emlékek, a berögzült gátlások vagy az önmagunkkal való elégedetlenség miatt a fotózás sokak számára inkább stresszforrás, mint öröm. Programunk pontosan ezt a gátat használja kiindulópontként, hogy valami sokkal mélyebbet hozzon a felszínre: egy belső utazást, ahol a mobiltelefon kamerája csupán eszköz a valódi célhoz — megtanulni újra látni.</p>
  </div>
</section>

<section class="section-alt">
  <div class="wrap split reverse">
    <div class="split-img">
      <img src="{IMG}photo-exhibit-framed.jpg" alt="Habkartonra nyomtatott kiállítási kép" loading="lazy" decoding="async">
    </div>
    <div class="split-text">
      <span class="eyebrow">A meglepetés ereje</span>
      <h2>A telefonos fotóból kiállítási tárgy lesz</h2>
      <p>Egy hónappal a program után a csapat saját képei kerülnek fel a falra — habkartonra nyomtatva, kiállítás-minőségben. A legtöbb résztvevő ekkor néz szembe először azzal, hogy amit ő látott, azt más is látni akarja.</p>
    </div>
  </div>
</section>

<section>
  <div class="wrap prose">
    <h3>A Művész szemével: a módszer lényege</h3>
    <p>A tréninget Bánhalmi Norbert fotóművész, az OM System világmárka nagykövete vezeti, akinek célja nem az, hogy fotósokat képezzen, hanem hogy felébressze a mindenkiben ott rejlő művészt. A résztvevők fókusza megváltozik:</p>
    <ul>
      <li>Meglátják a szépet a környezetükben, a másik emberben és önmagukban is.</li>
      <li>Megtanulnak adni és elfogadni — természetessé válik az őszinte dicséret és elismerés.</li>
      <li>Fejlődik az empátia — megtanulnak az első benyomás helyett a mélyebb érzésekre figyelni.</li>
      <li>Nő az érzelmi intelligencia és a tudatos érzelmi bevonódás szabályozása.</li>
    </ul>

    <h2>A 2 órás program felépítése</h2>
    <h3>1. Kreatív kikapcsolódás az IKONO-ban, Budapesten vagy Bécsben (2 óra)</h3>
    <p>Interaktív kikapcsolódás, hétköznap, munkaidő végére időzítve. Közös WhatsApp csoportot hozunk létre, ahová a résztvevők feltöltik a képeiket — helyben nem mutatják meg egymásnak, ezzel is erősítve a személyes látásmódot. Megtanulják a Gemini „Nano Banana” nevű díjmentes AI képszerkesztő alkalmazás használatát.</p>
    <h3>2. Kiállítási képek megalkotása és kiválasztása</h3>
    <p>A WhatsApp csoport életre kel: a résztvevők kreatív alkotói feladatokat kapnak, a kollégákból fokozatosan egy egymást inspiráló művészi közösség válik.</p>
    <h3>3. A kiállítás: a meglepetés ereje</h3>
    <p>Kb. egy hónap elteltével a program egy exkluzív kiállítással zárul a cég székhelyén: mobil kiállítói állványainkon 40 darab, 70×70 cm-es habkartonra nyomtatott kép kerül bemutatásra egy hétig, teljes meglepetésként a résztvevőknek.</p>
    <h3>4. Lezárás és társadalmi felelősségvállalás</h3>
    <p>A kiállítás után a nyomatokat vagy megkapják az alkotók emlékbe, vagy a cég döntése alapján egy jótékonysági online aukció keretében is értékesíthetők.</p>

    <h2>Részletek és díjazás</h2>
    <ul>
      <li><strong>Létszám:</strong> minimum 10, maximum 40 fő / csoport</li>
      <li><strong>Részvételi díj:</strong> 15 euró + ÁFA / fő + belépőjegy + a képek nyomdai költsége</li>
      <li><strong>A díj tartalmazza:</strong> a 2 órás képzést, az online mentorálást és kreatív feladatokat, a kiállítási anyagok grafikai tervezését, a kiállítás teljes körű megszervezését és telepítését, valamint a kiszállási költséget Magyarország és Ausztria területén</li>
      <li><strong>Nyomdai költség:</strong> 35 euró / kép (40 darab, 70×70 cm-es, habkartonra nyomtatott kép)</li>
      <li>Mindenki a saját telefonját használja fotózásra — nem a kamera minősége számít.</li>
    </ul>
  </div>
</section>

<section class="section-alt">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow">Kapcsolat</span>
      <h2>Keressen bennünket bizalommal</h2>
      <p>Olyan programot hozunk létre, amely nemcsak egy napra szóló élmény, hanem hosszú távon is pozitív változást hoz csapata életébe és vállalata kultúrájába.</p>
    </div>
    <div class="contact-info">
      <dl>
        <dt>Email</dt><dd><a href="mailto:office@vipach.at">office@vipach.at</a></dd>
        <dt>Telefon (AT)</dt><dd><a href="tel:+4367761655592">+43 677 616 55592</a></dd>
        <dt>Telefon (HU)</dt><dd><a href="tel:+36704698397">+36 70 469 83 97</a></dd>
      </dl>
    </div>
  </div>
</section>
"""
page(
    "csapatepites.html",
    "Hozd elő magadból a Művészt – Céges csapatépítő tréning | VIPACH",
    "Művészetalapú csapatépítő tréning cégeknek Bécsben és Budapesten: fotózás, empátia, kiállítás — VIPACH.",
    "csapatepites",
    csapatepites_body,
)

# ---------------------------------------------------------------------------
# KAPCSOLAT
# ---------------------------------------------------------------------------
kapcsolat_body = f"""
<section class="hero" style="min-height:36vh;">
  <div class="wrap hero-content">
    <span class="eyebrow">Kapcsolat</span>
    <h1>Írjon nekünk bizalommal</h1>
  </div>
</section>

<section>
  <div class="wrap contact-grid">
    <div class="contact-info">
      <dl>
        <dt>Alapító és vezető</dt><dd><a href="https://www.linkedin.com/in/norbertbanhalmi/" target="_blank" rel="noopener">Bánhalmi Norbert</a></dd>
        <dt>Művészeti vezető</dt><dd>Balogh Dávid</dd>
        <dt>Nemzetközi kapcsolatok</dt><dd>Speier Vikó</dd>
        <dt>Projektvezető, Bécs</dt><dd><a href="https://www.vipach.at/artist/naylivart" target="_blank" rel="noopener">Ayadi Lívia</a>, <a href="https://www.vipach.at/artist/denisetrajkovska" target="_blank" rel="noopener">Trajkovszka Denise</a></dd>
        <dt>Projektvezető, Budapest</dt><dd>Kobzi Mariann</dd>
        <dt>Social media</dt><dd>Hölcz Eszter</dd>
        <dt>Szervezet</dt><dd>Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetsége</dd>
        <dt>Cím</dt><dd><a href="https://maps.app.goo.gl/4uQeY8p2G1TRAqi86" target="_blank" rel="noopener">Schwedenplatz 2, 1010 Wien, Top 9.</a></dd>
        <dt>Email</dt><dd><a href="mailto:office@vipach.at">office@vipach.at</a></dd>
        <dt>Telefon</dt><dd><a href="tel:+4367761655592">+43 677 616 55592</a></dd>
        <dt>Bank</dt><dd>ERSTE S-Bank · Kto-Nr. 4-93066 · BLZ 20111<br>IBAN: AT46 2011 1000 0049 3066 · BIC/SWIFT: GIBAATWWXXX</dd>
        <dt>ZVR-szám</dt><dd>079797621</dd>
      </dl>
    </div>
    <form class="form-card" data-static-form>
      <div class="form-grid">
        <div class="full"><label>Név</label><input type="text" name="name" required></div>
        <div class="full"><label>E-mail</label><input type="email" name="email" required></div>
        <div class="full"><label>Hol szeretne választ kapni?</label>
          <select name="response_channel">
            <option>E-mailben</option>
            <option>Telefonon</option>
          </select>
        </div>
        <div class="full"><label>Telefon</label><input type="tel" name="phone"></div>
        <div class="full"><label>Üzenet</label><textarea name="message" required></textarea></div>
      </div>
      <button type="submit" class="btn btn-solid" style="margin-top:16px; border:none; cursor:pointer;">Küldés</button>
      <p class="form-success" style="display:none; color:var(--accent); margin-top:14px;">Az üzenetét kézbesítettük!</p>
      <p class="form-note">Ez az űrlap statikus tárhelyen fut. A valódi beküldéshez kösse össze egy űrlap-szolgáltatóval (pl. Formspree, Netlify Forms), vagy írjon közvetlenül az <a href="mailto:office@vipach.at">office@vipach.at</a> címre.</p>
    </form>
  </div>
</section>
"""
page(
    "kapcsolat.html",
    "Kapcsolat | VIPACH – Vienna Photo Art & Creative Hub",
    "Vegye fel velünk a kapcsolatot: office@vipach.at, +43 677 616 55592, Schwedenplatz 2, 1010 Wien.",
    "kapcsolat",
    kapcsolat_body,
)

# ---------------------------------------------------------------------------
# IMPRESSZUM
# ---------------------------------------------------------------------------
impresszum_body = """
<section class="hero" style="min-height:30vh;">
  <div class="hero-content wrap">
    <span class="eyebrow">Jogi nyilatkozat</span>
    <h1>Impresszum, ÁSZF és Adatkezelési nyilatkozat</h1>
  </div>
</section>

<section>
  <div class="wrap prose">
    <h2 id="impresszum">1. Impresszum</h2>
    <p>A szolgáltató és az oldal üzemeltetőjének adatai az E-Commerce-Gesetz (ECG) szerint:</p>
    <p><strong>Projekt megnevezése:</strong> VIPACH | Vienna Photo Art &amp; Creative Hub (korábban: BMI Fotoklub)</p>
    <p><strong>Jogi háttér / fenntartó szervezet:</strong> A VIPACH nem önálló jogi személy, hanem az Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetsége (Zentralverband der ungarischen Vereine und Organisationen in Österreich), azon belül a Bécsi Magyar Iskola (BMI) keretein belül működő szakmai közösség és alkotóműhely.</p>
    <p><strong>Székhely és elérhetőség:</strong> Schwedenplatz 2, 8–9. ajtó, 1010 Bécs (Wien), Ausztria</p>
    <p><strong>Kapcsolattartó / Alapító és vezető:</strong> <a href="https://www.norbertbanhalmi.com" target="_blank" rel="noopener">Bánhalmi Norbert</a><br>
    Telefon: +43 677 616 55592 · E-mail: <a href="mailto:office@vipach.at">office@vipach.at</a> · Weboldal: www.vipach.at</p>
    <p><strong>Hivatalos nyilvántartási adatok (fenntartó szervezet):</strong> ZVR-szám (egyesületi nyilvántartási szám): 079797621<br>
    Illetékes hatóság: Landespolizeidirektion Wien, Referat Vereins-, Versammlungs- und Medienrechtsangelegenheiten.</p>
    <p><strong>Banki adatok:</strong> ERSTE S-Bank · Számlaszám: 4-93066 (BLZ 20111) · IBAN: AT46 2011 1000 0049 3066 · BIC/SWIFT: GIBAATWWXXX</p>
    <p><strong>Tevékenység leírása és a szervezet célja:</strong> A VIPACH egy bécsi központú, alapvetően magyar ajkú kreatív fotós közösség és oktatási platform, amely nemzetközi tagokkal is rendelkezik (munkanyelvek: magyar, angol, német). Célja a fotóművészeti oktatás (Kreatív Felnőtt és Junior Fotósiskola), a közösségépítés, valamint híd képzése a művészek és a megrendelők között. A szervezet közösségi finanszírozásból és adományokból tartja fenn magát.</p>
    <p><strong>Online vitarendezés:</strong> Az Európai Bizottság online vitarendezési platformja (OS-Plattform) az alábbi linken érhető el: <a href="https://ec.europa.eu/consumers/odr/" target="_blank" rel="noopener">ec.europa.eu/consumers/odr</a>. Nem vagyunk kötelesek és nem vállaljuk a részvételt vitarendezési eljárásban fogyasztói döntőbizottság előtt.</p>
    <p><strong>Szerzői jogok és média:</strong> A weboldalon található képek, videók és szövegek szerzői jogi védelem alatt állnak. Közösségi média felületeink: <a href="https://www.instagram.com/vipachaustria" target="_blank" rel="noopener">Instagram</a> · <a href="https://www.flickr.com/people/vipach/" target="_blank" rel="noopener">Flickr</a> · <a href="https://www.youtube.com/@vipachaustria" target="_blank" rel="noopener">YouTube</a> · <a href="https://www.facebook.com/groups/vipach" target="_blank" rel="noopener">Facebook</a> · <a href="https://www.linkedin.com/company/vipach" target="_blank" rel="noopener">LinkedIn</a></p>

    <h2 id="adatvedelem">2. Adatvédelmi tájékoztató</h2>
    <p>Ez a tájékoztató ismerteti, hogyan kezeljük személyes adatait a www.vipach.at weboldalon, összhangban az Általános Adatvédelmi Rendelettel (GDPR / DSGVO).</p>
    <h3>2.1 Adatkezelő</h3>
    <p>Az adatok kezeléséért a VIPACH vezetősége és a fenntartó szervezet (Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetsége) felel. Kapcsolat: <a href="mailto:office@vipach.at">office@vipach.at</a></p>
    <h3>2.2 Milyen adatokat gyűjtünk és miért?</h3>
    <p><strong>a) Kapcsolatfelvétel a weboldalon:</strong> Ha Ön a weboldalunkon található kapcsolatfelvételi űrlapot használja, az ott megadott adatokat (név, e-mail cím, üzenet szövege) a kérésének megválaszolása céljából tároljuk.</p>
    <p><strong>b) Regisztráció és befizetések (külső adatkezelés):</strong> A VIPACH eseményeire, képzéseire történő regisztráció és a részvételi díjak/adományok befizetése nem ezen a weboldalon, hanem anyaszervezetünk, a Bécsi Magyar Iskola (BMI) felületén történik (www.magyariskola.at). Az ezzel kapcsolatos részletes adatvédelmi tájékoztatót itt találja: <a href="https://www.kozpontiszovetseg.at/adatvedelem" target="_blank" rel="noopener">kozpontiszovetseg.at/adatvedelem</a>.</p>
    <p><strong>c) Hírlevél és kapcsolattartás:</strong> Közösségi tagjainkkal a megadott elérhetőségeken (pl. e-mail, WhatsApp csoport) tartjuk a kapcsolatot a programok szervezése érdekében.</p>
    <h3>2.3 A weboldal technikai háttere</h3>
    <p>Az eredeti weboldal a Wix.com platformján üzemelt; jelen verzió statikus HTML/CSS/JS oldalként készült, GitHub-ra tölthető formában. Amennyiben harmadik fél tárhelyet (pl. GitHub Pages) vagy űrlap-szolgáltatót használ, kérjük, egészítse ki ezt a tájékoztatót az adott szolgáltató adatkezelési feltételeivel.</p>
    <h3>2.4 Közösségi média</h3>
    <p>Weboldalunkon linkeket helyeztünk el közösségi média oldalainkra (Facebook, Instagram, YouTube, LinkedIn, WhatsApp). Ha ezekre a linkekre kattint, az adott szolgáltató adatvédelmi szabályzata lép érvénybe. A WhatsApp csoportba való belépéssel Ön elfogadja, hogy telefonszáma a csoport többi tagja számára láthatóvá válik.</p>
    <h3>2.5 Az Ön jogai</h3>
    <p>Önnek joga van tájékoztatást kérni tárolt adatairól, kérheti azok helyesbítését, törlését vagy kezelésének korlátozását. Ilyen igényével kérjük, forduljon hozzánk az <a href="mailto:office@vipach.at">office@vipach.at</a> címen.</p>

    <h2 id="aszf">3. Általános Szerződési Feltételek (ÁSZF / AGB)</h2>
    <h3>3.1 Általános rendelkezések</h3>
    <p>A jelen Általános Szerződési Feltételek (ÁSZF) szabályozzák a VIPACH | Vienna Photo Art &amp; Creative Hub (továbbiakban: VIPACH) és a felhasználók/tagok közötti kapcsolatot. A VIPACH az Ausztriai Magyar Egyesületek és Szervezetek Központi Szövetségének részeként működik, nem önálló jogi személy.</p>
    <h3>3.2 Tagsági rendszer és szolgáltatások</h3>
    <p>A VIPACH kétféle tagsági formát kínál: <strong>normál tagok</strong> (a Kreatív Felnőtt Fotósiskola és a Junior fotósiskola hallgatói) és <strong>közösségi tagok</strong> (akik a rendezvényeken és az online közösségi terekben vesznek részt). A VIPACH célja oktatási tevékenység, közösségépítés, valamint közvetítő szerep betöltése alkotók és megrendelők között.</p>
    <h3>3.3 Jelentkezés, fizetés és adományok</h3>
    <p>A VIPACH weboldala információs célokat szolgál. A tanfolyamokra és fizetős eseményekre való hivatalos jelentkezés és a befizetések lebonyolítása a Bécsi Magyar Iskola (BMI) weboldalán (www.magyariskola.at) keresztül történik. A díjmentes eseményekre való hivatalos jelentkezés a VIPACH weboldalán keresztül történik. A fizetési feltételekre, elállási jogra és visszatérítésre a BMI mindenkori szabályzata és az osztrák fogyasztóvédelmi törvények irányadóak. A VIPACH bizonyos szolgáltatásokat (pl. fotós/videós munkák, csapatépítő tréningek) adományért cserébe, közösségi finanszírozás formájában vagy közvetítőként végez.</p>
    <h3>3.4 Felelősségvállalás</h3>
    <p>A VIPACH mindent megtesz a weboldalon közölt információk pontosságáért, de az esetleges elírásokért felelősséget nem vállal. Amennyiben a VIPACH közvetítőként jár el (szakember és megrendelő összekötése), a tényleges szolgáltatás teljesítéséért és minőségéért a közvetített szakember/szolgáltató felel, kivéve, ha a felek írásban másképp állapodnak meg.</p>
    <h3>3.5 Szerzői jogok</h3>
    <p>A VIPACH oktatásai során, vagy a közösségi tagok által készített fotók szerzői joga — eltérő írásbeli megállapodás hiányában — az alkotót illeti meg. A VIPACH fenntartja a jogot, hogy a közösségi eseményeken készült képeket (ahol a résztvevők szerepelnek) saját promóciós céljaira felhasználja, amennyiben a résztvevő ez ellen nem tiltakozik.</p>

    <h2 id="cookie">4. Süti (cookie) szabályzat</h2>
    <p>Ez a weboldal statikus HTML-ként készült, alapértelmezetten csak a működéshez elengedhetetlen (essential) sütiket vagy helyi tárolást használja, amennyiben Ön űrlapot vagy külső beágyazást (pl. térkép, videó) tölt be. Ha analitikai vagy marketing sütiket kíván bevezetni (pl. Google Analytics), kérjük, egészítse ki ezt a szakaszt egy megfelelő cookie-bannerrel és jogalappal.</p>
  </div>
</section>
"""
page(
    "impresszum.html",
    "Impresszum, ÁSZF és Adatkezelési nyilatkozat | VIPACH",
    "VIPACH impresszum, adatvédelmi tájékoztató és általános szerződési feltételek.",
    "impresszum",
    impresszum_body,
)

print("\nDone. Generated", len(
    [f for f in os.listdir(ROOT) if f.endswith(".html")]
), "HTML pages.")
