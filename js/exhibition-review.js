/* VIPACH exhibition review gallery — source media remains first-party; no analytics */
(() => {
  "use strict";
  const root = document.getElementById("review-root");
  if (!root) return;
  const locale = document.documentElement.lang.startsWith("de") ? "de"
    : document.documentElement.lang.startsWith("en") ? "en" : "hu";
  const words = {
    hu: {select:"Kiállítás",credit:"Alkotó",unknown:"Alkotó nem azonosítható",
      vipach:"Licenc / jogosult: VIPACH",noTitle:"A mű címe még nincs hitelesítve",
      rightsArtist:"Jogosult: az alkotó",rightsVipach:"© VIPACH licensz",
      error:"A forrásadatok nem tölthetők be.",image:"Kiállítási fotómű",count:"Képek",
      unresolvedOnly:"Csak CMS-eltérés / azonosítatlan",sourceMissing:"Nincs megerősített CMS-műrekord",
      sourceDisputed:"A CMS másik kiállításhoz rendeli",none:"Nincs ilyen tétel ebben a kiállításban",
      policy:"Alkotói kredit a képen; ahol nincs azonosított alkotó, a VIPACH tartja a publikációs licenszt."},
    en: {select:"Exhibition",credit:"Artist",unknown:"Creator unidentified",
      vipach:"License / rights: VIPACH",noTitle:"Artwork title not yet verified",
      rightsArtist:"Rights: attributed artist",rightsVipach:"© VIPACH license",
      error:"The catalogue data could not be loaded.",image:"Exhibited photograph",count:"Images",
      unresolvedOnly:"CMS mismatch / unidentified only",sourceMissing:"No confirmed CMS artwork match",
      sourceDisputed:"CMS lists a different exhibition",none:"No matching items in this exhibition",
      policy:"Artist credit on every image; where no creator is identified, VIPACH holds the publication license."},
    de: {select:"Ausstellung",credit:"Kunstschaffende",unknown:"Urheber:in nicht identifizierbar",
      vipach:"Lizenz / Rechte: VIPACH",noTitle:"Werktitel noch nicht verifiziert",
      rightsArtist:"Rechte: genannte Kunstschaffende",rightsVipach:"© VIPACH-Lizenz",
      error:"Die Katalogdaten konnten nicht geladen werden.",image:"Ausgestelltes Fotowerk",count:"Bilder",
      unresolvedOnly:"Nur CMS-Abweichung / unidentifiziert",sourceMissing:"Kein bestätigter CMS-Werkeintrag",
      sourceDisputed:"CMS nennt eine andere Ausstellung",none:"Keine passenden Einträge in dieser Ausstellung",
      policy:"Urhebernennung am Bild; ohne identifizierbare Urheber:in hält VIPACH die Publikationslizenz."}
  }[locale];
  const labels = {
    eletemkepe: {hu:"Életem képe",en:"The Image of My Life",de:"Das Bild meines Lebens"},
    asilikeit: {hu:"As I Like It Austria",en:"As I Like It Austria",de:"As I Like It Austria"}
  };
  const state = {data:null, current:"eletemkepe", onlyUnresolved:false};
  const text = (tag, className, value) => {
    const element = document.createElement(tag);
    if (className) element.className = className;
    element.textContent = value;
    return element;
  };
  const creditLabel = work => {
    const line = work.creditLine && work.creditLine[locale];
    if (line) return line;
    if (work.artistName) return words.credit + ": " + work.artistName;
    return words.vipach;
  };
  const rightsLabel = work => {
    const status = work.rights && work.rights.status;
    if (status === "vipach-licensed") return words.rightsVipach;
    if (status === "artist-attributed") return words.rightsArtist;
    return words.rightsArtist;
  };
  const needsAttention = work => {
    const status = work.rights && work.rights.status;
    if (status === "vipach-licensed") return true;
    if (!work.artistName) return true;
    const provenance = work.cmsProvenance || {};
    if (provenance.exhibitionAssignmentAgrees === false) return true;
    if (provenance.artistCreditAgrees === false) return true;
    return false;
  };
  function show(group) {
    state.current = group.exhibitionId;
    document.querySelectorAll('[data-lang-switch]').forEach(link => {
      link.href = link.dataset.base + '?exhibition=' + encodeURIComponent(group.exhibitionId);
    });
    root.replaceChildren();
    root.appendChild(text("p","review-policy",words.policy));
    const nav = document.createElement("div");
    nav.className = "review-controls";
    nav.setAttribute("role","group");
    nav.setAttribute("aria-label",words.select);
    for (const ex of state.data.exhibitions) {
      const button = text("button","review-tab",labels[ex.exhibitionId][locale]);
      button.type = "button";
      button.setAttribute("aria-pressed",String(ex.exhibitionId === group.exhibitionId));
      button.addEventListener("click",() => show(ex));
      nav.appendChild(button);
    }
    const items = state.onlyUnresolved ? group.works.filter(needsAttention) : group.works;
    const toggle = text("button","review-tab",words.unresolvedOnly + " (" + group.works.filter(needsAttention).length + ")");
    toggle.type = "button";
    toggle.setAttribute("aria-pressed",String(state.onlyUnresolved));
    toggle.addEventListener("click",() => {state.onlyUnresolved = !state.onlyUnresolved;show(group);});
    nav.appendChild(toggle);
    root.appendChild(nav);
    const meta = text("p","review-count",items.length + " / " + group.works.length + " · " + words.count);
    root.appendChild(meta);
    const gallery = document.createElement("div");
    gallery.className = "review-grid";
    if (!items.length) gallery.appendChild(text("p","review-empty",words.none));
    for (const work of items) {
      const figure = document.createElement("figure");
      figure.className = "review-work";
      figure.dataset.rights = (work.rights && work.rights.status) || "";
      const image = document.createElement("img");
      image.src = work.image.path;
      image.alt = words.image + " — " + (work.artistName || "VIPACH");
      image.width = work.image.width;
      image.height = work.image.height;
      image.loading = "lazy";
      image.decoding = "async";
      figure.appendChild(image);
      const caption = document.createElement("figcaption");
      caption.appendChild(text("strong","review-author",creditLabel(work)));
      caption.appendChild(text("span","review-title",work.title || words.noTitle));
      caption.appendChild(text("small","review-rights",rightsLabel(work)));
      if (needsAttention(work) && work.cmsProvenance) {
        if (work.cmsProvenance.exhibitionAssignmentAgrees === false) {
          caption.appendChild(text("small","review-rights",words.sourceDisputed));
        } else if (!work.artistName) {
          caption.appendChild(text("small","review-rights",words.sourceMissing));
        }
      }
      figure.appendChild(caption);
      gallery.appendChild(figure);
    }
    root.appendChild(gallery);
  }
  fetch("/data/exhibition-works-2025.json", {credentials:"same-origin"})
    .then(r => {if (!r.ok) throw Error(String(r.status)); return r.json();})
    .then(data => {
      if (!data.exhibitions || data.exhibitions.length !== 2) throw Error("invalid catalogue");
      state.data = data;
      const choice = new URLSearchParams(location.search).get("exhibition");
      show(data.exhibitions.find(x=>x.exhibitionId === choice) || data.exhibitions[0]);
    })
    .catch(() => { root.replaceChildren(text("p","review-error",words.error)); });
})();
