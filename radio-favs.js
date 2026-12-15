/* FootLive Pro : radios favorites (étoile sur chaque chaîne + liste « Mes radios favorites » en haut de l'onglet Radio).
 * Fichier partagé : chargé sur toutes les pages qui ont l'onglet Radio, pour que les favoris s'affichent aussi quand on arrive
 * sur Radio depuis un autre onglet (navigation sans rechargement). Sans effet si radio.html l'a déjà chargé en ligne. */
if (window.__rfavLoaded || document.getElementById("rfav-sec")) { /* déjà actif */ } else {
window.__rfavLoaded = 1;
(function () {
  var st = document.createElement("style");
  st.textContent = ".rfav{background:none;border:0;cursor:pointer;color:var(--text-muted);font-size:1.3rem;line-height:1;padding:6px 2px;flex-shrink:0}\n.rfav[aria-pressed=\"true\"]{color:#facc15}\n.rfav:focus-visible{outline:2px solid var(--accent);border-radius:6px}\n#rfav-sec{margin-bottom:1rem}\n#rfav-sec .empty-fav{padding:14px;color:var(--text-muted);font-size:.8rem}\n#radio-view .rB{gap:9px}\n";
  document.head.appendChild(st);
  var KEY = "fl_radio_favs";
  var view = document.getElementById("radio-view");
  if (!view) return;
  var T = {"fr": ["Mes radios favorites", "Touchez l'étoile ☆ à côté d'une radio pour l'ajouter ici.", "Ajouter aux favoris", "Retirer des favoris", "Ouvrir le site de la radio", "Lecture / arrêt"], "en": ["My favourite stations", "Tap the ☆ next to a station to add it here.", "Add to favourites", "Remove from favourites", "Open the station website", "Play / stop"], "es": ["Mis radios favoritas", "Toca la estrella ☆ junto a una radio para añadirla aquí.", "Añadir a favoritos", "Quitar de favoritos", "Abrir la web de la radio", "Reproducir / parar"], "de": ["Meine Lieblingssender", "Tippe auf ☆ neben einem Sender, um ihn hier hinzuzufügen.", "Zu Favoriten hinzufügen", "Aus Favoriten entfernen", "Website des Senders öffnen", "Abspielen / Stopp"], "it": ["Le mie radio preferite", "Tocca la stella ☆ accanto a una radio per aggiungerla qui.", "Aggiungi ai preferiti", "Rimuovi dai preferiti", "Apri il sito della radio", "Riproduci / ferma"], "nl": ["Mijn favoriete zenders", "Tik op de ☆ naast een zender om die hier toe te voegen.", "Aan favorieten toevoegen", "Uit favorieten verwijderen", "Website van de zender openen", "Afspelen / stoppen"], "ar": ["محطاتي المفضلة", "اضغط على النجمة ☆ بجانب محطة لإضافتها هنا.", "أضف إلى المفضلة", "أزل من المفضلة", "افتح موقع الإذاعة", "تشغيل / إيقاف"]};
  var t = T[(document.documentElement.lang || "fr").slice(0, 2).toLowerCase()] || T.en;
  var favs = [];
  try { var saved = JSON.parse(localStorage.getItem(KEY) || "[]"); if (Array.isArray(saved)) favs = saved.filter(function (f) { return f && f.id && f.name; }); } catch (e) { }

  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function idOf(row) { return row.querySelector(".in b").textContent.trim().toLowerCase(); }
  function find(id) { for (var i = 0; i < favs.length; i++) if (favs[i].id === id) return i; return -1; }

  function read(row) {
    var av = row.querySelector(".rav"), img = av.querySelector("img"), fl = av.querySelector(".fl");
    var site = row.querySelector("a.site"), ini = "";
    av.childNodes.forEach(function (n) { if (n.nodeType === 3) ini += n.textContent; });
    return { id: idOf(row), name: row.querySelector(".in b").textContent.trim(), sub: row.querySelector(".in small").textContent.replace(/\s*·[^·]*$/, ""), tail: row.querySelector(".in small").textContent.split("·").pop().trim(),
      stream: row.getAttribute("data-stream") || "", url: site ? site.getAttribute("href") : "", bg: av.style.background,
      img: img ? img.getAttribute("src") : "", ini: ini || (img && img.getAttribute("data-i")) || "📻", flag: fl ? fl.textContent : "" };
  }

  function card(f) {
    var row = el("div", "rB"); if (f.stream) row.setAttribute("data-stream", f.stream);
    var av = el("div", "rav"); av.style.background = f.bg;
    if (/^https:/i.test(f.img)) { var im = el("img"); im.src = f.img; im.alt = ""; im.setAttribute("data-i", f.ini); im.onerror = function () { im.replaceWith(f.ini); }; av.appendChild(im); }
    else av.appendChild(document.createTextNode(f.ini));
    if (f.flag) av.appendChild(el("span", "fl", f.flag));
    var inf = el("div", "in"); inf.appendChild(el("b", null, f.name));
    var sm = el("small", null, f.sub + " · "); sm.appendChild(f.stream ? el("span", "rlive", "LIVE") : document.createTextNode(f.tail || "")); inf.appendChild(sm);
    var eq = el("span", "eq"); eq.innerHTML = "<i></i><i></i><i></i>";
    row.appendChild(av); row.appendChild(inf); row.appendChild(eq);
    if (/^https?:/i.test(f.url)) { var a = el("a", "site", "↗"); a.href = f.url; a.target = "_blank"; a.rel = "noopener"; a.title = t[4]; row.appendChild(a); }
    if (f.stream) { var b = el("button", "radio-btn pb"); b.type = "button"; b.setAttribute("data-stream", f.stream); b.setAttribute("data-name", f.name); b.setAttribute("data-url", f.url || f.stream); b.setAttribute("aria-label", t[5] + " " + f.name); row.appendChild(b); }
    return row;
  }

  var sec = el("div"); sec.id = "rfav-sec";
  sec.appendChild(el("div", "rgt", "⭐ " + t[0]));
  var list = el("div", "rlist"); sec.appendChild(list);
  var anchor = view.querySelector(".sec-title");
  view.insertBefore(sec, anchor ? anchor.nextSibling : view.firstChild);

  function decorate() {
    view.querySelectorAll(".rB").forEach(function (row) {
      var b = row.querySelector(".rfav");
      if (!b) { b = el("button", "rfav"); b.type = "button"; row.insertBefore(b, row.querySelector(".rav")); }
      var on = find(idOf(row)) >= 0, label = (on ? t[3] : t[2]) + ": " + row.querySelector(".in b").textContent;
      if (b.getAttribute("aria-pressed") !== String(on)) { b.setAttribute("aria-pressed", String(on)); b.textContent = on ? "★" : "☆"; b.title = label; b.setAttribute("aria-label", label); }
    });
  }

  function paint() { if (typeof radPaint === "function") radPaint(); }

  function render() {
    list.textContent = "";
    if (!favs.length) list.appendChild(el("div", "empty-fav", t[1]));
    favs.forEach(function (f) { list.appendChild(card(f)); });
    decorate(); paint();
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest(".rfav"); if (!b) return;
    var row = b.closest(".rB"), i = find(idOf(row)), top = b.getBoundingClientRect().top, inFav = sec.contains(row);
    if (i >= 0) favs.splice(i, 1); else favs.push(read(row));
    try { localStorage.setItem(KEY, JSON.stringify(favs)); } catch (err) { }
    render();
    // la liste du haut change de hauteur : on garde la chaîne touchée à la même place à l'écran
    if (!inFav) window.scrollBy(0, b.getBoundingClientRect().top - top);
  });

  // les listes sont reconstruites par la page (ouverture de l'onglet, recherche) : on remet les étoiles
  new MutationObserver(function () { decorate(); }).observe(view, { childList: true, subtree: true });

  render();
})();
}
