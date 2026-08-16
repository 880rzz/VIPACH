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
elérhető a `static.wixstatic.com` CDN, ezért az `images/` mappa jelenleg
**egyszerű, generált helykitöltő képeket** tartalmaz (sötét gradiens +
"placeholder" felirat), a valós fotók helyén.

A repó klónozása után egyszer futtasd le:

```bash
bash download-images.sh
```

Ez letölti az eredeti VIPACH-fotókat (logó, hero-háttérkép, kiállítási
képek) közvetlenül a Wix CDN-ről, és felülírja a placeholdereket. Ha egy adott
kép URL-je időközben megváltozna, nyisd meg a https://www.vipach.at oldalt,
és cseréld le az URL-t a szkriptben.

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
