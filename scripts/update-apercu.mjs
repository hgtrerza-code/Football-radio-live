// Génère l'aperçu des matchs du jour en HTML statique (pour les robots sans JavaScript)
// et l'injecte dans index.html entre les repères APERCU-START / APERCU-END.
// Aucune dépendance : Node 18+ suffit.
import fs from "node:fs";

const TZ = "Europe/Paris";
const FILE = "index.html";
const JSON_FILE = "matchs-du-jour.json";
const PROXY = "https://footlive.hgtrerza.workers.dev/soccer/";            // votre Worker (même source que le site)
const ESPN = "https://site.api.espn.com/apis/site/v2/sports/soccer/";     // secours direct
const MAX_PER_LEAGUE = 12, MAX_TOTAL = 80, MAX_LD = 25;
const MAX_OTHERS = 200;   // matchs du jour en plus de l'aperçu : affichés à la suite sur /matchs-du-jour.html
const SOON_DAYS = 7, MAX_SOON = 500;   // pages /matchs/ créées à l'avance : de J+1 à J+7
// En plus des compétitions principales (TOP), on garde ces compétitions pour les matchs à venir (Maroc, sélections nationales).
const SOON_EXTRA = /botola|moroccan|nations league|friendl|amical|world cup|coupe du monde|qualif|africa cup|afcon|euro(pean)? championship/i;
const LOGO = "https://www.footlivepro.com/og-image.png"; // image de partage du site

// Compétitions principales : interrogées une par une, donc leur nom est toujours connu. L'ordre = l'ordre d'affichage.
const TOP = [
  ["uefa.champions", "Ligue des champions"], ["uefa.europa", "Ligue Europa"], ["uefa.europa.conf", "Ligue Conférence"],
  ["eng.1", "Premier League"], ["esp.1", "LaLiga"], ["ita.1", "Serie A"], ["ger.1", "Bundesliga"], ["fra.1", "Ligue 1"], ["mar.1", "Botola Pro"],
  ["por.1", "Liga Portugal"], ["ned.1", "Eredivisie"], ["bel.1", "Jupiler Pro League"], ["tur.1", "Süper Lig"],
  ["usa.1", "MLS"], ["bra.1", "Brasileirão"], ["arg.1", "Liga argentine"], ["mex.1", "Liga MX"], ["jpn.1", "J1 League"],
  ["eng.2", "Championship"], ["fra.2", "Ligue 2"], ["esp.2", "LaLiga 2"], ["ita.2", "Serie B"], ["ger.2", "2. Bundesliga"],
  ["eng.fa", "FA Cup"], ["eng.league_cup", "Coupe de la Ligue anglaise"], ["esp.copa_del_rey", "Coupe du Roi"],
  ["fra.coupe_de_france", "Coupe de France"], ["ger.dfb_pokal", "Coupe d’Allemagne"], ["ita.coppa_italia", "Coupe d’Italie"],
  ["conmebol.libertadores", "Copa Libertadores"], ["conmebol.sudamericana", "Copa Sudamericana"], ["fifa.world", "Coupe du monde"]
];
const BLOCK = /ncaa|bolivia|scotti?s?h|scotland|isra[eëé]l|ligat ha|liga leumit|toto cup|liga portugal 2|liga portugal ii|segunda liga|ligapro|liga 2 sabseg|portug.* liga 2|ligat|leumit|liga alef|winner league/i;
const FR = [
  [/^uefa champions league$/i, "Ligue des champions"], [/^uefa europa league$/i, "Ligue Europa"],
  [/^uefa (europa )?conference league$/i, "Ligue Conférence"], [/^english premier league$/i, "Premier League"],
  [/^spanish la ?liga$/i, "LaLiga"], [/^italian serie a$/i, "Serie A"],
  [/^german bundesliga$/i, "Bundesliga"], [/^french ligue 1$/i, "Ligue 1"]
];
const GENERIC = /^(?:the )?(?:first|second|third|fourth|fifth|sixth|seventh|1st|2nd|3rd|4th|5th|6th|preliminary|qualifying|group|knockout|round|quarter|semi|final|play-?offs?|league phase|matchday|regular season|stage|phase)\b/i;
const OTHER = "Football — autres compétitions";

// Adresse de la compétition (champ "url" demandé par Google pour l'organisateur d'un événement) : sa page si elle existe, sinon l'accueil
const SITE_URL = "https://www.footlivepro.com/";
const ORG_PAGES = [
  [/^Ligue des champions$/i, "ligue-des-champions"], [/^Ligue Europa$/i, "europa-league"], [/^Ligue Conférence$/i, "conference-league"],
  [/^Premier League$/i, "premier-league"], [/^LaLiga$/i, "laliga"], [/^Serie A$/i, "serie-a"], [/^Bundesliga$/i, "bundesliga"],
  [/^Ligue 1$/i, "ligue-1"], [/^Liga Portugal$/i, "liga-portugal"], [/botola/i, "botola-pro"]
];
const orgUrl = name => { const h = ORG_PAGES.find(([re]) => re.test(String(name || "").trim())); return SITE_URL + (h ? h[1] + ".html" : ""); };

const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const dayOf = d => new Date(d).toLocaleDateString("sv-SE", { timeZone: TZ });
const hhmm = iso => new Date(iso).toLocaleTimeString("fr-FR", { timeZone: TZ, hour: "2-digit", minute: "2-digit" });
const frName = raw => { const hit = FR.find(([re]) => re.test(raw.trim())); return hit ? hit[1] : raw.trim(); };

async function getJSON(url, ms = 20000) {
  const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), ms);
  try {
    const r = await fetch(url, { signal: ctl.signal, headers: { "user-agent": "footlivepro-static-preview" } });
    if (!r.ok) throw new Error("HTTP " + r.status);
    return await r.json();
  } finally { clearTimeout(t); }
}
async function firstOf(urls, ms) {
  let last;
  for (const u of urls) { try { return await getJSON(u, ms); } catch (e) { last = e; } }
  throw last;
}
const loadAll = ymd => firstOf([PROXY + "all/scoreboard?dates=" + ymd + "&limit=1000", ESPN + "all/scoreboard?dates=" + ymd + "&limit=1000"]);
const loadSlug = (slug, ymd) => firstOf([PROXY + slug + "/scoreboard?dates=" + ymd + "&limit=300", ESPN + slug + "/scoreboard?dates=" + ymd + "&limit=300"], 10000);

function rawLeague(ev, top) {
  const c = (ev.competitions && ev.competitions[0]) || {};
  const lid = ((ev.uid || "").match(/l:(\d+)/) || [])[1] || "";
  const fromTop = (top.leagues || []).find(l => String(l.id) === lid);
  return { lid, raw: ((ev.league && ev.league.name) || (c.league && c.league.name) || (fromTop && fromTop.name) || "").trim() };
}
// Logo de la compétition (ESPN : top.leagues[].logos). On préfère la variante "dark", le site étant sombre.
function leagueLogo(top, lid) {
  const ls = (top && top.leagues) || [];
  const l = ls.find(x => String(x.id) === String(lid)) || (ls.length === 1 ? ls[0] : null);
  const lg = (l && l.logos) || [];
  const d = lg.find(x => (x.rel || []).includes("dark")) || lg[0];
  return d && d.href ? d.href : "";
}
function normalize(ev, top) {
  const c = (ev.competitions && ev.competitions[0]) || {}, cp = c.competitors || [];
  const home = cp.find(x => x.homeAway === "home") || cp[0], away = cp.find(x => x.homeAway === "away") || cp[1];
  if (!home || !away) return null;
  const st = (ev.status && ev.status.type) || {};
  const off = /postponed|cancel|suspend|abandon/i.test((st.name || "") + " " + (st.description || ""));
  const num = v => (v === undefined || v === "" || v === null) ? null : Number(v);
  const v = c.venue || {};
  return {
    id: String(ev.id), ...rawLeague(ev, top), lg: "", known: false, start: ev.date,
    ...(home.team.logo ? { hl: home.team.logo } : {}), ...(away.team.logo ? { al: away.team.logo } : {}),
    ...(leagueLogo(top, rawLeague(ev, top).lid) ? { ll: leagueLogo(top, rawLeague(ev, top).lid) } : {}),
    state: off ? "off" : (st.state || "pre"),
    label: (ev.status && ev.status.displayClock) || st.shortDetail || "",
    home: home.team.displayName || home.team.name, away: away.team.displayName || away.team.name,
    h: num(home.score), a: num(away.score),
    venue: v.fullName || "",
    place: [v.address && v.address.city, v.address && v.address.country].filter(Boolean).join(", ")
  };
}
// Compétitions hors liste : on retrouve le nom via l'identifiant ESPN (comme le fait le site). Si ça échoue, le match est ignoré.
async function resolveLeagueNames(list) {
  const need = [...new Set(list.filter(m => !m.raw || GENERIC.test(m.raw)).map(m => m.lid).filter(Boolean))];
  const names = {};
  await Promise.allSettled(need.map(async id => {
    try { const j = await getJSON("https://sports.core.api.espn.com/v2/sports/soccer/leagues/" + id, 8000); names[id] = j.name || j.shortName || ""; } catch (e) { }
  }));
  for (const m of list) {
    const ok = m.raw && !GENERIC.test(m.raw);
    const name = ok ? m.raw : (names[m.lid] || "");
    m.lg = name ? frName(name) : OTHER;
  }
  return need.length ? Object.values(names).filter(Boolean).length + "/" + need.length : "0/0";
}
const rank = lg => { const i = TOP.findIndex(([, n]) => n === lg); return i < 0 ? 99 : i; };
function statusText(m) {
  if (m.state === "off") return "reporté";
  if (m.state === "in") return "en direct" + (m.label ? ", " + m.label : "");
  if (m.state === "post") return "terminé";
  return "à venir";
}
// Même algorithme que slugify() dans scripts/generate_match_pages.py : le lien pointe vers la page indexable du match.
const slug = t => String(t).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
const matchUrl = m => "/matchs/" + slug(m.home) + "-" + slug(m.away) + "-" + m.id + ".html";
// Petit logo inline (style en ligne : index.html n'a pas besoin d'être modifié). Miniature ESPN, retiré si l'image ne charge pas.
function tl(u, px) {
  if (!u || !/^https:\/\//.test(u)) return "";
  const src = u.startsWith("https://a.espncdn.com/i/") ? "https://a.espncdn.com/combiner/i?img=" + u.slice("https://a.espncdn.com".length) + "&w=" + px * 3 + "&h=" + px * 3 : u;
  return '<img src="' + esc(src) + '" alt="" width="' + px + '" height="' + px + '" loading="lazy" decoding="async" referrerpolicy="no-referrer" style="vertical-align:-3px;margin-inline-end:5px;object-fit:contain" onerror="this.remove()">';
}
function line(m) {
  const score = m.state === "pre" || m.state === "off" || m.h === null || m.a === null ? " – " : " " + m.h + "–" + m.a + " ";
  return '<li><time datetime="' + esc(m.start) + '">' + hhmm(m.start) + "</time> — <a href=\"" + matchUrl(m) + "\">" + tl(m.hl, 16) + esc(m.home) + score + tl(m.al, 16) + esc(m.away) + "</a> <small>(" + esc(statusText(m)) + ")</small></li>";
}

// Botola Pro : ESPN ne fournit pas ces matchs ; on les prend sur 365Scores (comme la page d'accueil).
async function botola365(day) {
  const dd = day.split("-").reverse().join("/");
  const url = "https://webws.365scores.com/web/games/allscores/?appTypeId=5&langId=1&timezoneName=Europe%2FParis&userCountryId=-1&startDate=" + dd + "&endDate=" + dd + "&sports=1&showOdds=false";
  try {
    const j = await firstOf(["https://footlive2.hgtrerza.workers.dev/365?url=" + encodeURIComponent(url), url], 15000);
    const comps = new Map((j.competitions || []).map(c => [c.id, c])), ctry = new Map((j.countries || []).map(c => [c.id, c]));
    const img = "https://imagecache.365scores.com/image/upload/f_png,w_48,h_48,c_limit,q_auto:eco,dpr_2";
    const num = v => (v === undefined || v === null || v < 0) ? null : Number(v);
    return (j.games || []).filter(g => {
      const c = comps.get(g.competitionId) || {};
      return /botola(?!.*(2|ii)\b)/i.test(g.competitionDisplayName || c.name || "") && /morocco/i.test((ctry.get(c.countryId) || {}).name || "")
        && g.startTime && dayOf(g.startTime) === day && g.homeCompetitor && g.awayCompetitor;
    }).map(g => {
      const h = g.homeCompetitor, a = g.awayCompetitor;
      const off = /postpon|cancel|suspend|abandon/i.test(g.statusText || "");
      const state = off ? "off" : g.statusGroup === 4 ? "post" : g.statusGroup === 3 ? "in" : "pre";
      return {
        id: "n" + g.id, lg: "Botola Pro", start: new Date(g.startTime).toISOString(),
        hl: img + "/v2/Competitors/" + h.id, al: img + "/v2/Competitors/" + a.id,
        ll: img + "/v5/Competitions/light/" + g.competitionId,
        state, label: g.gameTimeDisplay || g.statusText || "",
        home: h.name, away: a.name, h: state === "pre" ? null : num(h.score), a: state === "pre" ? null : num(a.score),
        venue: (g.venue && g.venue.name) || "", place: "Maroc", raw: "", lid: "", known: true
      };
    });
  } catch (e) { console.log("365Scores (Botola) indisponible : " + e.message); return []; }
}
async function main() {
  const now = new Date(), today = dayOf(now);
  const base = new Date(today + "T12:00:00Z");
  const ymdOf = n => new Date(base.getTime() + n * 864e5).toISOString().slice(0, 10).replace(/-/g, "");
  const soonIdx = Array.from({ length: SOON_DAYS }, (_, i) => i + 1);
  const dates = [-1, 0, ...soonIdx].map(ymdOf), topDates = [-1, 0].map(ymdOf);
  const soonRange = ymdOf(1) + "-" + ymdOf(SOON_DAYS);   // ESPN accepte une plage AAAAMMJJ-AAAAMMJJ

  const allRes = await Promise.allSettled(dates.map(loadAll));
  const topJobs = TOP.flatMap(([slug, name]) => topDates.map(d => loadSlug(slug, d).then(j => ({ j, name }))));
  const topRes = await Promise.allSettled(topJobs);
  // Prochains jours : une requête par compétition principale sur toute la plage (nom de compétition fiable)
  const soonTopRes = await Promise.allSettled(TOP.map(([slug, name]) => loadSlug(slug, soonRange).then(j => ({ j, name }))));
  console.log("Prochains jours (J+1 à J+" + SOON_DAYS + ") : " + soonTopRes.filter(r => r.status === "fulfilled").length + "/" + TOP.length + " compétitions lues.");
  const okAll = allRes.filter(r => r.status === "fulfilled").length, okTop = topRes.filter(r => r.status === "fulfilled").length;
  console.log("Flux général : " + okAll + "/" + dates.length + " ; compétitions principales : " + okTop + "/" + topJobs.length + " requêtes réussies.");
  if (!okAll && !okTop) throw new Error("Aucune source de scores n'a répondu : index.html non modifié.");

  const seen = new Map();
  for (const r of allRes) if (r.status === "fulfilled") for (const ev of (r.value.events || [])) {
    const m = normalize(ev, r.value); if (m && dayOf(m.start) === today) seen.set(m.id, m);
  }
  for (const r of topRes) if (r.status === "fulfilled") for (const ev of (r.value.j.events || [])) {
    const m = normalize(ev, r.value.j);
    if (m && dayOf(m.start) === today) { m.lg = r.value.name; m.known = true; seen.set(m.id, m); }
  }
  for (const m of await botola365(today)) {
    const nk = v => v.toLowerCase().normalize("NFD").replace(/[^a-z]/g, "").slice(0, 4);
    const dup = [...seen.values()].some(x => Math.abs(new Date(x.start) - new Date(m.start)) < 4 * 36e5 && nk(x.home) === nk(m.home) && nk(x.away) === nk(m.away));
    if (!dup) seen.set(m.id, m);
  }
  // Matchs des prochains jours (J+1 à J+SOON_DAYS) : alimentent les pages /matchs/ en avance.
  const soonDays = new Set(soonIdx.map(n => dayOf(new Date(base.getTime() + n * 864e5))));
  const soonMap = new Map();
  for (const r of allRes) if (r.status === "fulfilled") for (const ev of (r.value.events || [])) {
    const m = normalize(ev, r.value);
    if (m && soonDays.has(dayOf(m.start))) soonMap.set(m.id, m);
  }
  await resolveLeagueNames([...soonMap.values()]);
  // Flux par compétition principale : nom connu, prioritaire sur le flux général
  for (const r of soonTopRes) if (r.status === "fulfilled") for (const ev of (r.value.j.events || [])) {
    const m = normalize(ev, r.value.j);
    if (m && soonDays.has(dayOf(m.start))) { m.lg = r.value.name; m.known = true; soonMap.set(m.id, m); }
  }
  const soon = [...soonMap.values()].filter(m => (rank(m.lg) < 99 || SOON_EXTRA.test(m.lg + " " + m.raw)) && m.lg !== OTHER && !BLOCK.test(m.lg) && !BLOCK.test(m.raw))
    .sort((a, b) => a.start.localeCompare(b.start)).slice(0, MAX_SOON).map(({ raw, lid, known, ...m }) => m);
  console.log("Matchs à venir retenus (J+1 à J+" + SOON_DAYS + ") : " + soon.length + ".");
  // Matchs d'hier (id, état, score seulement) : permettent à generate_match_pages.py de mettre à jour les pages des matchs
  // terminés après minuit (sans cela leur score reste figé sur le dernier relevé de la veille).
  const yday = dayOf(new Date(base.getTime() - 864e5));
  const ydayMap = new Map();
  for (const r of [...allRes, ...topRes]) if (r.status === "fulfilled") {
    const j = r.value.j || r.value;
    for (const ev of (j.events || [])) {
      const m = normalize(ev, j);
      if (m && dayOf(m.start) === yday && m.h !== null && m.a !== null) ydayMap.set(m.id, { id: m.id, state: m.state, h: m.h, a: m.a });
    }
  }
  for (const m of await botola365(yday)) if (m.h !== null && m.a !== null) ydayMap.set(m.id, { id: m.id, state: m.state, h: m.h, a: m.a });
  const yesterday = [...ydayMap.values()].sort((a, b) => a.id.localeCompare(b.id));
  const stat = await resolveLeagueNames([...seen.values()].filter(m => !m.known));
  // Compétitions restées sans nom (« Football · pays ») : même source que la page d'accueil (365Scores) pour le vrai nom et le logo.
  // On ne renseigne que « comp » et « ll » : ces matchs restent dans « autres matchs », l'aperçu de l'accueil ne change pas.
  try {
    const dd = today.replace(/-/g, "").replace(/(\d{4})(\d\d)(\d\d)/, "$3/$2/$1");
    const url = "https://webws.365scores.com/web/games/allscores/?appTypeId=5&langId=1&timezoneName=Europe%2FParis&userCountryId=-1&startDate=" + dd + "&endDate=" + dd + "&sports=1&showOdds=false";
    const j = await firstOf(["https://footlive2.hgtrerza.workers.dev/365?url=" + encodeURIComponent(url), url], 15000);
    const comps = new Map((j.competitions || []).map(c => [c.id, c])), ctry = new Map((j.countries || []).map(c => [c.id, c]));
    const nk = v => String(v || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\b(fc|cf|afc|sc|ac|as|ud|cd|sd|club|de|the)\b/g, "").replace(/[^a-z0-9]/g, "");
    const same = (x, y) => { x = nk(x); y = nk(y); return !!x && !!y && (x === y || x.includes(y) || y.includes(x)); };
    let found = 0;
    for (const m of seen.values()) {
      if (m.lg !== OTHER) continue;
      const g = (j.games || []).find(g => Math.abs(new Date(g.startTime) - new Date(m.start)) < 4 * 36e5 && same(m.home, (g.homeCompetitor || {}).name) && same(m.away, (g.awayCompetitor || {}).name));
      if (!g) continue;
      const c = comps.get(g.competitionId) || {}, name = g.competitionDisplayName || c.name, country = (ctry.get(c.countryId) || {}).name;
      if (!name) continue;
      m.comp = country ? country + " · " + name : name;
      m.ll = "https://imagecache.365scores.com/image/upload/f_png,w_48,h_48,c_limit,q_auto:eco,dpr_2/v5/Competitions/light/" + g.competitionId;
      found++;
    }
    console.log("365Scores : " + found + " compétition(s) retrouvée(s).");
  } catch (e) { console.log("365Scores indisponible : " + e.message); }
  const kept0 = [...seen.values()].filter(m => !BLOCK.test(m.lg) && !BLOCK.test(m.raw));
  const named = kept0.filter(m => m.lg !== OTHER)
    .sort((a, b) => rank(a.lg) - rank(b.lg) || a.lg.localeCompare(b.lg) || a.start.localeCompare(b.start));
  console.log("Matchs du jour : " + kept0.length + " (compétitions reconnues : " + named.length + ", noms retrouvés via l'identifiant : " + stat + ").");

  const groups = new Map(); let kept = 0;
  for (const m of named) {
    if (kept >= MAX_TOTAL) break;
    const g = groups.get(m.lg) || []; if (g.length >= MAX_PER_LEAGUE) continue;
    g.push(m); groups.set(m.lg, g); kept++;
  }
  const extra = kept0.length - kept;
  const matches = [...groups.values()].flat().map(({ raw, lid, known, ...m }) => m);
  // Tous les autres matchs du jour (hors aperçu : limite par compétition/total, compétitions sans nom connu). NCAA, etc. restent exclus (BLOCK).
  // Chaque championnat garde son identifiant ESPN (lid) : deux compétitions inconnues ne sont jamais mélangées. Sans nom officiel,
  // on prend le nom brut ESPN s'il est utile, sinon « Football · pays » (pays du stade), et en dernier recours le groupe « autres compétitions ».
  const keptIds = new Set(matches.map(m => m.id));
  const USELESS = /^(?:football|soccer|regular season|league|cup|group|stage|round|matchday)?\s*$/i;
  const nameFor = m => {
    if (m.lg && m.lg !== OTHER) return m.lg;
    if (m.comp) return m.comp;
    if (m.raw && !GENERIC.test(m.raw) && !USELESS.test(m.raw)) return frName(m.raw);
    const country = (m.place || "").split(",").pop().trim();
    return country ? "Football · " + country : OTHER;
  };
  const others = kept0.filter(m => !keptIds.has(m.id)).map(m => ({ ...m, lg: nameFor(m) }))
    .sort((a, b) => (a.lg === OTHER) - (b.lg === OTHER) || a.lg.startsWith("Football · ") - b.lg.startsWith("Football · ") || rank(a.lg) - rank(b.lg) || a.lg.localeCompare(b.lg) || String(a.lid).localeCompare(String(b.lid)) || a.start.localeCompare(b.start))
    .slice(0, MAX_OTHERS).map(({ raw, known, ...m }) => m);
  console.log("Autres matchs du jour (page /matchs-du-jour.html) : " + others.length + ".");

  // Rien de changé depuis la dernière exécution : on ne touche à rien (pas de commit inutile).
  let prev = null; try { prev = JSON.parse(fs.readFileSync(JSON_FILE, "utf8")); } catch (e) { }
  if (prev && prev.date === today && JSON.stringify(prev.matches) === JSON.stringify(matches) && JSON.stringify(prev.soon || []) === JSON.stringify(soon) && JSON.stringify(prev.others || []) === JSON.stringify(others) && JSON.stringify(prev.yesterday || []) === JSON.stringify(yesterday) && prev.extra === extra) { console.log("Aucun changement."); return; }

  const longDate = now.toLocaleDateString("fr-FR", { timeZone: TZ, weekday: "long", day: "numeric", month: "long", year: "numeric" });
  const upd = now.toLocaleTimeString("fr-FR", { timeZone: TZ, hour: "2-digit", minute: "2-digit" });
  let body = "";
  if (!matches.length) body = "<p>Aucun match des principales compétitions n’est programmé aujourd’hui.</p>";
  else {
    for (const [lg, ms] of groups) body += "<h3>" + tl((ms.find(x => x.ll) || {}).ll, 18) + esc(lg) + "</h3><ul>" + ms.map(line).join("") + "</ul>";
  }
  if (extra > 0) body += "<p>… et " + extra + " autres matchs à retrouver dans l’application ci-dessus.</p>";
  const section = '<!--APERCU-START--><section id="apercu-matchs" aria-label="Aperçu des matchs du jour">' +
    "<h2>Matchs de football du jour : " + esc(longDate) + "</h2>" +
    "<p class=\"ap-upd\">Aperçu mis à jour à " + upd + " (heure de Paris). Les scores en direct s’actualisent dans l’application ci-dessus.</p>" +
    body + '<p><a href="/matchs-du-jour.html">Tous les matchs du jour : heures, scores et pages dédiées</a></p>' + "</section><!--APERCU-END-->";

  const ld = matches.slice(0, MAX_LD).map(m => ({
    "@type": "SportsEvent", name: m.home + " - " + m.away, sport: "Football",
    startDate: m.start,
    endDate: new Date(new Date(m.start).getTime() + 2 * 36e5).toISOString(), // début + 2 h
    eventStatus: m.state === "off" ? "https://schema.org/EventPostponed" : "https://schema.org/EventScheduled",
    eventAttendanceMode: "https://schema.org/OfflineEventAttendanceMode",
    location: { "@type": "Place", name: m.venue || m.lg, address: m.place || "Non communiqué" },
    organizer: { "@type": "Organization", name: m.lg, url: orgUrl(m.lg) },
    image: [LOGO],
    homeTeam: { "@type": "SportsTeam", name: m.home }, awayTeam: { "@type": "SportsTeam", name: m.away },
    url: "https://www.footlivepro.com" + matchUrl(m)
  }));
  const ldBlock = "<!--APERCU-LD-START-->" + (ld.length ? '<script type="application/ld+json">' + JSON.stringify({ "@context": "https://schema.org", "@graph": ld }).replace(/</g, "\\u003c") + "</script>" : "") + "<!--APERCU-LD-END-->";

  let html = fs.readFileSync(FILE, "utf8");
  const reS = /<!--APERCU-START-->[\s\S]*?<!--APERCU-END-->/, reL = /<!--APERCU-LD-START-->[\s\S]*?<!--APERCU-LD-END-->/;
  if (!reS.test(html) || !reL.test(html)) throw new Error("Repères APERCU-START/END ou APERCU-LD-START/END introuvables dans " + FILE);
  html = html.replace(reS, () => section).replace(reL, () => ldBlock);
  fs.writeFileSync(FILE, html);
  fs.writeFileSync(JSON_FILE, JSON.stringify({ date: today, generated: now.toISOString(), extra, matches, others, soon, yesterday }, null, 1));
  console.log(matches.length + " matchs écrits pour le " + today);
}
main().catch(e => { console.error(e.message); process.exit(1); });
