/* VIPACH exhibition review gallery — source media remains first-party; no analytics */
(() => {
  "use strict";
  const root = document.getElementById("review-root");
  if (!root) return;
  const locale = document.documentElement.lang.startsWith("de") ? "de"
    : document.documentElement.lang.startsWith("en") ? "en" : "hu";
  const words = {
    hu: {select:"Kiállítás",credit:"Alkotó",unknown:"Alkotói kredit egyeztetés alatt",
      noTitle:"A mű címe még nincs hitelesítve",rights:"Felhasználási engedély ellenőrzés alatt",
      error:"A forrásadatok nem tölthetők be.",image:"Kiállítási fotómű",count:"Ellenőrzendő művek"},
    en: {select:"Exhibition",credit:"Artist",unknown:"Artist attribution awaiting verification",
      noTitle:"Artwork title not yet verified",rights:"Image usage rights under review",
      error:"The catalogue data could not be loaded.",image:"Exhibited photograph",count:"Works awaiting review"},
    de: {select:"Ausstellung",credit:"Kunstschaffende",unknown:"Urhebernennung muss noch geprüft werden",
      noTitle:"Werktitel noch nicht verifiziert",rights:"Bildnutzungsrechte in Prüfung",
      error:"Die Katalogdaten konnten nicht geladen werden.",image:"Ausgestelltes Fotowerk",count:"Werke in Prüfung"}
  }[locale];
  const labels = {
    eletemkepe: {hu:"Életem képe",en:"The Image of My Life",de:"Das Bild meines Lebens"},
    asilikeit: {hu:"As I Like It Austria",en:"As I Like It Austria",de:"As I Like It Austria"}
  };
  const state = {data:null, current:"eletemkepe"};
  const text = (tag, className, value) => {
    const element = document.createElement(tag);
    if (className) element.className = className;
    element.textContent = value;
    return element;
  };
  function show(group) {
    state.current = group.exhibitionId;
    document.querySelectorAll('[data-lang-switch]').forEach(link => {
      link.href = link.dataset.base + '?exhibition=' + encodeURIComponent(group.exhibitionId);
    });
    root.replaceChildren();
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
    root.appendChild(nav);
    const meta = text("p","review-count",group.works.length + " · " + words.count);
    root.appendChild(meta);
    const gallery = document.createElement("div");
    gallery.className = "review-grid";
    for (const work of group.works) {
      const figure = document.createElement("figure");
      figure.className = "review-work";
      const image = document.createElement("img");
      image.src = work.image.path;
      image.alt = words.image + " — " + (work.artistName || words.unknown);
      image.width = work.image.width;
      image.height = work.image.height;
      image.loading = "lazy";
      image.decoding = "async";
      figure.appendChild(image);
      const caption = document.createElement("figcaption");
      caption.appendChild(text("strong","review-author",work.artistName || words.unknown));
      caption.appendChild(text("span","review-title",words.noTitle));
      caption.appendChild(text("small","review-rights",words.rights));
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
