# VIPACH — Vienna Photo Art & Creative Hub

Modern, statikus (build nélküli) újraépítése a [vipach.at](https://www.vipach.at) weboldalnak, világos, Apple.com-stílusú designnal. A tipográfiai rendszer (SF Pro betűstack, 17px/1.47 alapszöveg, feszes betűköz, pill gombok, arany akcentus, vékony elválasztó vonalak, váltakozó szekció-tónusok) [Bánhalmi Norbert saját ART archívum-oldalának](https://github.com/880rzz/ART) design nyelvéből inspirálódik, fehér felületre adaptálva. A blog szekció szándékosan kimaradt.

## Tartalom

```
vipach-site/
├── index.html               Főoldal
├── bemutatkozas.html         A VIPACH története
├── fotokiallitasok.html      Kiállításaink
├── media-megjelenesek.html   Sajtómegjelenések
├── photostudio.html          VIPACH PHOTOSTUDIO v.7
├── events.html                Eseményeink
├── ajanlatkeres.html         Fotózás / árajánlatkérő űrlap
├── galeria.html               Esemény fotózás
├── csapatepites.html          Céges csapatépítő tréning
├── kapcsolat.html              Kapcsolat + kapcsolatfelvételi űrlap
├── impresszum.html            Impresszum, ÁSZF, adatvédelem
├── css/style.css
├── js/main.js
├── images/                    Képek (lásd lent)
├── download-images.sh         Eredeti Wix-képek letöltő szkriptje
└── build.py                   A HTML oldalakat generáló Python szkript
```

## Képek

Ez a projekt egy hálózat-korlátozott sandboxban készült, ahonnan nem volt
elérhető a `static.wixstatic.com` CDN, ezért az `images/` mappában alapból
**egyszerű, generált helykitöltő képek** vannak a valós fotók helyén, amíg a
szinkronizálás le nem fut.

### Automatikus szinkronizálás (GitHub Actions)

A `.github/workflows/sync-images.yml` workflow a `scripts/sync_vipach_images.py`
szkriptet futtatja, ami **élőben lekéri a www.vipach.at oldal aloldalait**
(a blog nélkül), és a talált képeket a hozzájuk tartozó `alt` szöveg alapján
párosítja a site által használt fájlnevekhez (`logo.png`, `hero-*.jpg`,
`exhibit-*.jpg`). Ez azért jobb, mint egy fixre beégetett CDN-URL-lista, mert
a Wix minden képcserénél új hash-t generál — az `alt` szöveg viszont stabil
marad, így a szkript akkor is működik, ha időközben lecserélnek egy fotót az
élő oldalon.

A workflow:

- **kézzel indítható** — repo → *Actions* → *Sync images from vipach.at* →
  *Run workflow*
- **hetente automatikusan lefut** (hétfő 04:00 UTC)
- ha talál változást, a szkript letölti a képeket az `images/` mappába, és
  önműködően commitolja/pusholja azokat a repóba

A minden aloldalról begyűjtött, de a curated fájlnevekhez nem illeszkedő
képeket a szkript `images/source/` alá menti (referenciaként, hogy semmi ne
vesszen el), és egy `images/manifest.json` fájlba írja, honnan melyik kép
származik és mikor futott a szinkron.

### Manuális futtatás

A repó klónozása után egyszer futtasd le helyben is (Python 3, külső
csomag nem kell):

```bash
python3 scripts/sync_vipach_images.py
# vagy a régi, ugyanerre mutató parancs:
bash download-images.sh
```

## Oldal újragenerálása

A HTML fájlokat nem kézzel szerkesztjük, hanem a `build.py` szkript állítja
elő egy közös fejléc/lábléc sablonból. Szöveg vagy szerkezet módosításához:

```bash
python3 build.py
```

Ez felülírja az összes `*.html` fájlt a `PAGES` szekcióban megadott
tartalommal.

## Publikálás GitHub Pages-en

1. Told fel ezt a mappát egy GitHub repóba (a mappa gyökere legyen a repo
   gyökere, vagy állítsd be a Pages forrást a megfelelő almappára).
2. Repo → Settings → Pages → Source: `main` branch, `/ (root)`.
3. Néhány perc múlva elérhető lesz `https://<felhasznalonev>.github.io/<repo>/`
   címen.

Nincs build lépés, nincs szerveroldali kód — tiszta HTML/CSS/JS, bármilyen
statikus tárhelyen (GitHub Pages, Netlify, Cloudflare Pages) működik.

## Űrlapok

Az árajánlatkérő és a kapcsolatfelvételi űrlap jelenleg csak kliensoldali
"sikeres küldés" visszajelzést ad — statikus oldalon nincs backend. Éles
használathoz kösd össze egy űrlap-szolgáltatóval (pl. Formspree, Netlify
Forms, Web3Forms), vagy irányítsd az űrlapokat egy `mailto:` linkre.

## Eredeti oldal

- Élő oldal: https://www.vipach.at
- Impresszum / ÁSZF / adatvédelem szövege szó szerint átemelve az eredeti
  oldalról (`kapcsolat/impresszum` aloldal).
