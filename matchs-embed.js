/* FootLive Pro : l'onglet « Matchs » s'ouvre DANS la page courante (iframe), sans recharger la page.
 * Le lecteur radio de l'accueil / des onglets n'est donc jamais interrompu en allant sur « Matchs du jour »
 * ni sur une page de match. Sans JavaScript, le lien normal (href) continue de fonctionner. */
(function () {
  "use strict";
  if (window.__mjEmbed || window.self !== window.top) return;
  window.__mjEmbed = 1;
  var box, frame, open = false;
  function tabbar() { return document.getElementById("tabbar"); }
  function place() {
    if (!box) return;
    var tb = tabbar(), top = 0, bottom = 0, h = window.innerHeight;
    if (tb) {
      var r = tb.getBoundingClientRect();
      if (r.top > h / 2) bottom = h - r.top; else top = r.bottom;   // barre en bas (mobile) ou en haut (ordinateur)
    }
    var rm = document.getElementById("radio-mini");
    if (rm && rm.classList.contains("on")) { var rr = rm.getBoundingClientRect(); if (rr.top > h / 2) bottom = Math.max(bottom, h - rr.top); }
    // L'en-tête (logo, Buts/langue, bandeau) reste collé en haut, au-dessus du cadre : le cadre démarre juste sous lui,
    // sinon le titre « Matchs de foot aujourd'hui » et le début de la page passent dessous (mobile surtout).
    var hd = document.querySelector("body > header") || document.querySelector("header");
    if (hd) { var hb = Math.ceil(hd.getBoundingClientRect().bottom); if (hb > top && hb < h * 0.8) top = hb; }
    box.style.top = top + "px"; box.style.bottom = bottom + "px";
  }
  function build(href) {
    box = document.createElement("div"); box.id = "mj-embed"; box.hidden = true;
    box.style.cssText = "position:fixed;left:0;right:0;z-index:90;background:var(--bg-dark,#070b16)";
    frame = document.createElement("iframe"); frame.title = "Matchs du jour"; frame.src = href;
    frame.style.cssText = "width:100%;height:100%;border:0;display:block;background:var(--bg-dark,#070b16)";
    frame.setAttribute("allow", "fullscreen");
    box.appendChild(frame); document.body.appendChild(box);
    // Mobile : le bandeau de score de l'en-tête est masqué tant que « Matchs » est ouvert (plus de place pour les matchs).
    var st = document.createElement("style");
    st.textContent = "@media(max-width:700px){html.mj-open header #ticker{display:none!important}}";
    document.head.appendChild(st);
    window.addEventListener("resize", place);
    window.addEventListener("load", place);
    var hd = document.querySelector("body > header") || document.querySelector("header");
    if (hd && window.ResizeObserver) new ResizeObserver(place).observe(hd);   // l'en-tête change de hauteur (bandeau chargé, police, rotation)
    var rm = document.getElementById("radio-mini");
    if (rm && window.MutationObserver) new MutationObserver(place).observe(rm, { attributes: true, attributeFilter: ["class"] });
  }
  // Une seule barre de défilement : la page de l'accueil est figée tant que le cadre « Matchs » est ouvert (sinon deux barres se superposent).
  function lock(on) {
    var h = document.documentElement, b = document.body;
    if (on) { h.style.overflow = "hidden"; b.style.overflow = "hidden"; }
    else { h.style.overflow = ""; b.style.overflow = ""; }
  }
  function mark(on) {
    var a = document.querySelector("#tabbar a[data-mj]");
    var all = document.querySelectorAll("#tabbar [data-go]");
    if (on) { for (var i = 0; i < all.length; i++) { all[i].classList.remove("on"); all[i].removeAttribute("aria-current"); } }
    if (a) { a.classList.toggle("on", on); if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); }
  }
  function show(href, push) {
    if (!box) build(href);
    var sh = document.querySelector("#tabbar .more-sheet"); if (sh) sh.hidden = true; document.body.classList.remove("more-open");
    var mb = document.querySelector("#tabbar .more-btn"); if (mb) mb.setAttribute("aria-expanded", "false");
    window.scrollTo(0, 0);   // l'accueil revient en haut : le cadre se cale sous la barre d'onglets, jamais au milieu de la page
    open = true; document.documentElement.classList.add("mj-open"); box.hidden = false; place(); mark(true);
    lock(true); if (window.requestAnimationFrame) requestAnimationFrame(place);
    if (push && location.pathname !== href) { try { history.pushState({ mj: 1 }, "", href); } catch (e) { } }
  }
  function hide() {
    if (!open) return;
    open = false; document.documentElement.classList.remove("mj-open"); box.hidden = true; mark(false);
    lock(false);
  }
  document.addEventListener("click", function (e) {
    var tb = e.target.closest && e.target.closest("#tabbar");
    if (!tb) return;
    var mj = e.target.closest("a[data-mj]");
    if (mj) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.button) return;
      e.preventDefault(); e.stopPropagation();
      show(mj.getAttribute("href"), true); return;
    }
    if (open && e.target.closest("a[data-go]")) { hide(); if (isMj(location.pathname)) { try { history.replaceState(null, "", "/"); } catch (x) { } } }
  }, true);
  // L'adresse du navigateur suit la page affichée dans le cadre : vraie URL (/matchs-du-jour.html, /matchs/xxx.html), jamais « # ».
  function isMj(p) { return p === "/matchs-du-jour.html" || p.indexOf("/matchs/") === 0 || /^\/[a-z]{2}\/(matchs-du-jour\.html|matchs\/)/.test(p); }
  window.addEventListener("message", function (ev) {
    if (ev.origin !== location.origin || !ev.data || !ev.data.fl_url || !open) return;
    var u = String(ev.data.fl_url);
    if (u.charAt(0) === "/" && isMj(u.split("?")[0]) && u !== location.pathname + location.search) { try { history.replaceState({ mj: 1 }, "", u); } catch (e) { } }
  });
  window.addEventListener("popstate", function () { if (location.hash === "#matchs" || isMj(location.pathname)) { var a = document.querySelector("#tabbar a[data-mj]"); if (a) show(a.getAttribute("href"), false); } else hide(); });
  if (location.hash === "#matchs") {   // anciens liens « #matchs » : on ouvre l'onglet puis on remplace par la vraie adresse
    var go = function () { var a = document.querySelector("#tabbar a[data-mj]"); if (a) { show(a.getAttribute("href"), false); try { history.replaceState({ mj: 1 }, "", a.getAttribute("href")); } catch (e) { } } };
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
  }
})();
