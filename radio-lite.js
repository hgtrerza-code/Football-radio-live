/* FootLive Pro : lecteur radio persistant pour les pages sans lecteur intégré
 * (pages de matchs, buteurs, clubs, mentions légales, contact…).
 * Reprend automatiquement la radio lancée sur une autre page (sessionStorage "fl_radio"),
 * affiche le lecteur en bas et se reconnecte sans fin en cas de coupure.
 * Si le navigateur bloque la reprise automatique, un simple toucher sur l'écran la relance. */
(function () {
  "use strict";
  /* Page affichée DANS l'onglet « Matchs » d'une autre page (iframe) : c'est la page parente qui garde la radio.
   * Ici : pas de second lecteur, pas de barre d'onglets en double, et les liens hors matchs s'ouvrent dans la page parente. */
  if (window.self !== window.top) {
    try {
      var ec = document.createElement("style");
      ec.textContent = "#tabbar,#radio-mini{display:none!important}body{padding-bottom:0!important}";
      (document.head || document.documentElement).appendChild(ec);
      document.addEventListener("click", function (e) {
        var a = e.target.closest && e.target.closest("a[href]"); if (!a || e.defaultPrevented) return;
        var u; try { u = new URL(a.href, location.href); } catch (x) { return; }
        if (u.origin !== location.origin) { a.target = "_blank"; return; }
        var inner = /\/matchs\/[^\/]+\.html$/.test(u.pathname) || /\/matchs-du-jour\.html$/.test(u.pathname) || /\/match\.html$/.test(u.pathname);
        if (!inner) a.target = "_top";
      }, true);
    } catch (e) { }
    return;
  }
  if (window.__radLite || document.getElementById("radio-mini")) return;
  window.__radLite = 1;
  var saved; try { saved = JSON.parse(sessionStorage.getItem("fl_radio") || "null"); } catch (e) { }
  if (!saved || !saved.s) return;

  var R = { au: new Audio(), want: true, src: saved.s, name: saved.n || "Radio", url: saved.u || "", av: saved.a || "", gr: saved.g || "", hls: null, timer: null, retries: 0, pausedAt: 0, state: "connecting", t0: 0, hn: 0 };
  var au = R.au; au.preload = "none"; au.setAttribute("playsinline", "");
  var bar;

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function css() {
    var st = document.createElement("style");
    st.textContent = "#radio-mini{position:fixed;left:0;right:0;bottom:calc(var(--tbh,0px) + var(--sab,env(safe-area-inset-bottom,0px)));z-index:1500;display:none;align-items:center;gap:12px;padding:10px 16px;background:rgba(13,21,36,.99);border:1px solid var(--accent,#22c55e);border-bottom:0;border-radius:16px 16px 0 0;color:var(--text-main,#e8edf5);font-family:inherit}" +
      "#radio-mini.on{display:flex}" +
      "#radio-mini .rav{width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:.75rem;color:#fff;flex-shrink:0}" +
      "#radio-mini .in{flex:1;min-width:0}#radio-mini b{display:block;font-size:.85rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}" +
      "#radio-mini small{display:block;color:var(--text-muted,#8b9bb4);font-size:.7rem}" +
      "#radio-mini .rlive{background:var(--live-red,#ef4444);color:#fff;font-size:.58rem;font-weight:800;letter-spacing:1px;padding:1px 6px;border-radius:8px}" +
      "#radio-mini button{background:var(--bg-card,#111a2b);color:var(--text-main,#e8edf5);border:1px solid var(--border,#1f2c47);padding:6px 13px;border-radius:20px;font-size:.75rem;font-weight:700;cursor:pointer;font-family:inherit}" +
      "body.radio-on{padding-bottom:calc(var(--tbh,0px) + 76px + var(--sab,env(safe-area-inset-bottom,0px)))}";
    document.head.appendChild(st);
  }
  function paint() {
    if (!bar) return;
    var st = { playing: "\uD83D\uDD0A En lecture", connecting: "\u23F3 Connexion\u2026", blocked: "\uD83D\uDC46 Touchez l'\u00E9cran pour reprendre", error: "\u26A0\uFE0F Flux indisponible" }[R.state] || "\u23F3 Connexion\u2026";
    var av = R.av || String(R.name).slice(0, 2).toUpperCase(), gr = R.gr || "#334155,#475569";
    var h = '<div class="rav" style="background:linear-gradient(135deg,' + esc(gr) + ')">' + esc(av) + '</div><div class="in"><b>' + esc(R.name) + '</b><small><span class="rlive">LIVE</span> ' + st + '</small></div><button type="button" id="rl-stop">\u25A0 Arr\u00EAter</button>';
    if (bar.dataset.h !== h) { bar.innerHTML = h; bar.dataset.h = h; }
    bar.classList.toggle("on", R.want); document.body.classList.toggle("radio-on", R.want);
  }
  function media() {
    if (!("mediaSession" in navigator)) return;
    try {
      navigator.mediaSession.metadata = new MediaMetadata({ title: R.name, artist: "FootLive Pro — Radio en direct", album: "Football" });
      navigator.mediaSession.setActionHandler("play", function () { resume(); });
      navigator.mediaSession.setActionHandler("pause", stop);
      navigator.mediaSession.setActionHandler("stop", stop);
    } catch (e) { }
  }
  var hlsP;
  function loadHls() {
    if (window.Hls) return Promise.resolve(window.Hls);
    return hlsP || (hlsP = new Promise(function (ok, ko) { var s = document.createElement("script"); s.src = "https://cdn.jsdelivr.net/npm/hls.js@1/dist/hls.min.js"; s.onload = function () { ok(window.Hls); }; s.onerror = function () { ko(new Error("hls")); }; document.head.appendChild(s); }));
  }
  function load() {
    var src = R.src; if (!src) return;
    if (R.hls) { try { R.hls.destroy(); } catch (e) { } R.hls = null; }
    R.pausedAt = 0; R.state = "connecting"; R.t0 = Date.now(); R.hn = 0; paint();
    function go() { var p = au.play(); if (p && p.catch) p.catch(function (err) { if (!R.want || (err && err.name === "AbortError")) return; if (err && err.name === "NotAllowedError") { R.state = "blocked"; paint(); } else reconnect(); }); }
    if (/\.m3u8(\?|$)/i.test(src) && !au.canPlayType("application/vnd.apple.mpegurl")) {
      loadHls().then(function (Hls) {
        if (!R.want || R.src !== src) return;
        if (!Hls || !Hls.isSupported()) { R.state = "error"; return paint(); }
        var h = new Hls(); R.hls = h; h.loadSource(src); h.attachMedia(au);
        h.on(Hls.Events.MANIFEST_PARSED, go);
        h.on(Hls.Events.ERROR, function (_, d) {
          if (!d.fatal) return;
          if (d.type === Hls.ErrorTypes.NETWORK_ERROR) { if (++R.hn <= 3) setTimeout(function () { if (R.hls === h && R.want) h.startLoad(); }, 1000 * R.hn); else reconnect(); }
          else if (d.type === Hls.ErrorTypes.MEDIA_ERROR) h.recoverMediaError(); else reconnect();
        });
      }).catch(reconnect);
    } else { au.src = src; au.load(); go(); }
  }
  function reconnect() {
    if (!R.want || R.timer) return;
    R.state = R.retries >= 6 ? "error" : "connecting"; paint();
    var delay = Math.min(15000, 500 * Math.pow(2, Math.min(R.retries++, 10)));
    R.timer = setTimeout(function () { R.timer = null; if (R.want) load(); }, delay);
  }
  function resume() {
    if (!R.want || R.timer) return;
    if (au.paused || au.ended) {
      if (au.ended || au.error || (R.pausedAt && Date.now() - R.pausedAt > 5000) || !au.src && !R.hls) load();
      else { var p = au.play(); if (p && p.catch) p.catch(function (err) { if (err && err.name === "NotAllowedError") { R.state = "blocked"; paint(); } else if (!err || err.name !== "AbortError") reconnect(); }); }
    }
  }
  function kick(force) {
    if (!R.want) return;
    if (R.state !== "playing" && (force || Date.now() - R.t0 > 3000)) { R.retries = 0; if (R.timer) { clearTimeout(R.timer); R.timer = null; } load(); } else resume();
  }
  function stop() {
    try { sessionStorage.removeItem("fl_radio"); } catch (e) { }
    R.want = false; if (R.timer) { clearTimeout(R.timer); R.timer = null; }
    if (R.hls) { try { R.hls.destroy(); } catch (e) { } R.hls = null; }
    au.pause(); au.removeAttribute("src"); au.load(); R.state = ""; paint();
    if ("mediaSession" in navigator) navigator.mediaSession.playbackState = "none";
  }
  function wireAudio() {
    au.addEventListener("playing", function () { R.retries = 0; R.hn = 0; R.pausedAt = 0; R.state = "playing"; paint(); if ("mediaSession" in navigator) navigator.mediaSession.playbackState = "playing"; });
    au.addEventListener("pause", function () { if (!R.want) return; R.pausedAt = R.pausedAt || Date.now(); setTimeout(resume, 300); });
    au.addEventListener("ended", reconnect);
    au.addEventListener("error", function () { if (R.want) reconnect(); });
  }
  function init() {
    css();
    bar = document.createElement("div"); bar.id = "radio-mini"; bar.setAttribute("role", "region"); bar.setAttribute("aria-label", "Lecteur radio");
    document.body.appendChild(bar);
    bar.addEventListener("click", function (e) { if (e.target.closest("#rl-stop")) stop(); });
    var lastT = -1, same = 0;
    setInterval(function () {   // chien de garde : relance si coupé, figé ou coincé en connexion
      if (!R.want) { same = 0; return; }
      if (R.timer) return;
      if (au.paused) { same = 0; resume(); return; }
      if (R.state === "playing") { if (au.currentTime === lastT) { if (++same >= 3) { same = 0; reconnect(); } } else same = 0; }
      else if (Date.now() - R.t0 > 15000) { same = 0; reconnect(); }
      lastT = au.currentTime;
    }, 4000);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) kick(); });
    window.addEventListener("pageshow", function () { kick(); }); window.addEventListener("focus", function () { kick(); }); window.addEventListener("online", function () { kick(true); });
    ["pointerdown", "touchend", "keydown"].forEach(function (ev) { document.addEventListener(ev, function () { if (R.want && au.paused) resume(); }, { passive: true }); });
    media(); paint();
  }
  /* reprise immédiate (avant même que la page soit affichée) : coupure la plus courte possible entre deux pages */
  wireAudio(); load();
  if (document.body) init(); else document.addEventListener("DOMContentLoaded", init);
})();
