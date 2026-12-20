#!/usr/bin/env python3
"""
FootLive Pro : génère des pages statiques (vraies URLs .html) pour le SEO.

  clubs/index.html, clubs/<club>.html        -> prochain match, résultats, buteurs du club
  buteurs/index.html, buteurs/<compet>.html  -> classement des buteurs par compétition
  ar/, en/, es/, it/, nl/, de/ + clubs/... et buteurs/...  -> mêmes pages dans les 6 autres langues
                                                (arabe en RTL ; chaque langue à l'heure de son pays)
  sitemap-seo.xml                            -> à soumettre dans Google Search Console (avec hreflang)

Les textes et noms traduits sont dans scripts/seo_i18n.py.

La liste des clubs (CLUBS) et des compétitions (LEAGUES) est lue directement dans index.html :
ajouter un club dans index.html suffit, il aura sa page au prochain passage du script.

Aucune dépendance : Python 3.9+ uniquement. À lancer depuis la racine du dépôt :
    python scripts/generate_seo_pages.py
"""
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo_i18n as I  # noqa: E402
import generate_match_pages as GM  # noqa: E402  (en-tête, logo, onglets et pied de page identiques à l'accueil)

BASE = "https://www.footlivepro.com"
ROOT = os.environ.get("SEO_ROOT", ".")
INDEX = os.path.join(ROOT, "index.html")
PARIS = ZoneInfo("Europe/Paris")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
ESPN = "https://site.api.espn.com/apis/site/v2/sports/soccer"
BYATH = ("https://site.web.api.espn.com/apis/common/v3/sports/soccer/{sl}/statistics/byathlete"
         "?region=us&lang=en&contentorigin=espn&isqualified=true&page={pg}&limit=50"
         "&sort=offensive.totalGoals%3Adesc")
CORE = "https://sports.core.api.espn.com/v2/sports/soccer/leagues/{sl}/seasons/{yr}/types/1/leaders?limit=25"

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]
EXC = re.compile(r"women|\(w\)|\bu-?\d\d\b| ii$| b$|reserves")
BT_TOP = ["eng.1", "esp.1", "ger.1", "ita.1", "fra.1", "mar.1", "por.1", "ned.1", "bel.1",
          "tur.1", "uefa.champions", "uefa.europa", "uefa.europa.conf"]
BT_SKIP = re.compile(r"nwsl|charity|super_cup|^fifa\.world$|^uefa\.euro")
NATIONAL = re.compile(r"^(uefa|conmebol|caf|concacaf|afc|fifa)\.", re.I)
# Compétitions à écarter des pages clubs : féminines, jeunes / réserves, divisions inférieures (.2, .3...).
# Une division inférieure reste autorisée pour un club qui y joue vraiment (ex. AS Saint-Étienne en Ligue 2).
NOT_MEN_SLUG = re.compile(r"(?:^|\.)w(?:\.|$)|wchampions|wwc|nwsl|women|\.fem|\.u\d\d|youth|reserve|\.[2-9](?:\.|$)", re.I)


# ----------------------------------------------------------------------------- utilitaires
def fetch_json(url, tries=3):
    headers = {"User-Agent": UA, "Accept": "application/json, text/plain, */*",
               "Accept-Language": "en-US,en;q=0.9", "Referer": "https://www.espn.com/",
               "Origin": "https://www.espn.com"}
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            # 400 / 403 / 404 : inutile de réessayer, on abandonne tout de suite cette URL
            print("  ! échec", url[:110], "->", f"HTTP {e.code}", file=sys.stderr)
            if e.code in (400, 403, 404) or i == tries - 1:
                return None
            time.sleep(1.5 * (i + 1))
        except Exception as e:  # noqa
            if i == tries - 1:
                print("  ! échec", url[:110], "->", str(e)[:60], file=sys.stderr)
            else:
                time.sleep(1.5 * (i + 1))
    return None


def norm(s):
    s = unicodedata.normalize("NFD", str(s or "")).encode("ascii", "ignore").decode()
    return s.lower().strip()


def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def parse_dt(s):
    s = str(s or "")
    if re.search(r"T\d\d:\d\d(Z|$)", s):
        s = re.sub(r"(T\d\d:\d\d)(Z|$)", r"\1:00\2", s)
    s = s.replace("Z", "+00:00")
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        return None
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(PARIS)


def fr_day(d):
    return f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month - 1]}"


MOIS_C = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def fr_short(d):
    return f"{JOURS[d.weekday()][:3]}. {d.day} {MOIS_C[d.month - 1]}"


def plural(n, one, many):
    return f"{n} {one if n <= 1 else many}"


# ----------------------------------------------------------------------------- lecture d'index.html
def parse_index():
    src = open(INDEX, encoding="utf-8").read()
    a = src.index("const CLUBS = [")
    b = src.index("const clubOf", a)
    clubs = []
    for m in re.finditer(r'\["([^"]+)", "([^"]+)", "([^"]+)", "([^"]+)", "([^"]+)", "([^"]*)"\]', src[a:b]):
        clubs.append(dict(slug=m[1], name=m[2], country=m[3], flag=m[4], league=m[5], pat=m[6]))
    a = src.index("const LEAGUES = [")
    b = src.index("const lgLabel", a)
    leagues = []
    for m in re.finditer(r'\["([^"]+)", "([^"]*)", "([^"]+)", "([^"]+)"\]', src[a:b]):
        key = m[1].split("|")[0]
        leagues.append(dict(key=key, slugs=m[1].split("|"), name=m[3], group=m[4]))
    return clubs, leagues


# ----------------------------------------------------------------------------- matchs (ESPN scoreboard)
def same_league(l, name):
    a, b = norm(l["name"]), norm(name)
    return a == b or a.startswith(b) or b.startswith(a)


def men_slugs(clubs, leagues):
    """Compétitions masculines à lire : championnats de 1re division, coupes nationales et européennes suivis par le site.
    Féminines, jeunes, réserves et divisions inférieures sont exclues, sauf la division d'un club listé (ex. Ligue 2)."""
    own = set()
    for c in clubs:
        lg = next((l for l in leagues if same_league(l, c["league"])), None)
        if lg:
            own.update(lg["slugs"])
    out = {}
    for l in leagues:
        for sl in l["slugs"]:
            if sl in own or not NOT_MEN_SLUG.search(sl):
                out[sl] = l["name"]
    return out


def load_matches(slug_names, days_back=10, days_fwd=14):
    """Un appel par compétition et par mois : chaque match arrive avec sa compétition exacte,
    donc jamais de match féminin ou de division inférieure mélangé aux clubs masculins.
    ESPN refuse les plages « dates=début-fin » (HTTP 400) : on demande des mois entiers (AAAAMM),
    puis on ne garde que la période voulue."""
    today = datetime.now(PARIS).date()
    first, last = today - timedelta(days=days_back), today + timedelta(days=days_fwd)
    months = sorted({(first + timedelta(days=i)).strftime("%Y%m") for i in range((last - first).days + 1)})

    def one(slug):
        events = []
        for month in months:
            j = fetch_json(f"{ESPN}/{slug}/scoreboard?dates={month}&limit=500")
            if j is None:  # un mois manquant : compétition considérée comme non lue
                return slug, None
            events += j.get("events") or []
        return slug, {"events": events}

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(one, list(slug_names)))
    ok = sum(1 for _, j in results if j is not None)
    print(f"{ok}/{len(results)} compétitions lues")
    seen = {}
    for slug, j in results:
        if not j:
            continue
        for ev in j.get("events", []):
            c = (ev.get("competitions") or [{}])[0]
            cp = c.get("competitors") or []
            h = next((x for x in cp if x.get("homeAway") == "home"), cp[0] if cp else None)
            a = next((x for x in cp if x.get("homeAway") == "away"), cp[1] if len(cp) > 1 else None)
            if not h or not a or ev.get("id") in seen:
                continue
            st = (ev.get("status") or {}).get("type") or {}
            ht, at = h.get("team") or {}, a.get("team") or {}
            seen[ev["id"]] = dict(
                id=ev["id"], start=parse_dt(ev.get("date")), state=st.get("state") or "pre",
                off=bool(re.search(r"postponed|cancel|suspend|abandon",
                                   (st.get("name") or "") + " " + (st.get("description") or ""), re.I)),
                home=ht.get("displayName") or ht.get("name") or "", away=at.get("displayName") or at.get("name") or "",
                hs=_score(h.get("score")), as_=_score(a.get("score")), hid=str(ht.get("id") or ""), aid=str(at.get("id") or ""),
                slug=slug, lg=slug_names[slug],
            )
    return [m for m in seen.values() if m["start"] and first <= m["start"].date() <= last]


def _score(v):
    """Score ESPN (texte « 2 », parfois dict ou vide) -> entier, sinon None. Évite les comparaisons de texte et les erreurs de somme."""
    if isinstance(v, dict):
        v = v.get("value", v.get("displayValue"))
    try:
        return int(float(str(v).strip()))
    except (TypeError, ValueError):
        return None


def club_matches(club, matches, lg_names, own=()):
    pat = re.compile(club["pat"], re.I)
    out = []
    for m in matches:
        nh, na = norm(m["home"]), norm(m["away"])
        is_h = bool(pat.search(nh)) and not EXC.search(nh)
        is_a = bool(pat.search(na)) and not EXC.search(na)
        if not (is_h or is_a):
            continue
        mm = dict(m)
        mm["is_h"] = is_h
        mm["tid"] = m["hid"] if is_h else m["aid"]
        mm["lg"] = lg_names.get(m["slug"]) or m["lg"]
        out.append(mm)
    # Une seule équipe par club : même nom ne veut pas dire même équipe (ex. équipe féminine, club homonyme).
    # On garde l'identifiant ESPN le plus fréquent, en priorité dans le championnat du club.
    ids = Counter(m["tid"] for m in out if m["tid"])
    if len(ids) > 1:
        in_own = Counter(m["tid"] for m in out if m["tid"] and m["slug"] in own)
        keep = (in_own or ids).most_common(1)[0][0]
        out = [m for m in out if m["tid"] == keep]
    return out


# ----------------------------------------------------------------------------- buteurs
_SC_CACHE = {}


HEADSHOT = "https://a.espncdn.com/i/headshots/soccer/players/full/{id}.png"


def photo(at):
    """URL de la photo d'un joueur (ESPN) : champ headshot, sinon adresse construite avec l'identifiant."""
    u = ((at or {}).get("headshot") or {}).get("href")
    if not u and (at or {}).get("id"):
        u = HEADSHOT.format(id=at["id"])
    return str(u or "").replace("http:", "https:")


def initials(n):
    return "".join(w[0] for w in re.findall(r"[A-Za-zÀ-ÿ]\S*", str(n))[:2]).upper()


def _athletes(j):
    rows = []
    for x in (j or {}).get("athletes", []):
        at = x.get("athlete") or {}
        g = a = p = None
        for c in x.get("categories") or []:
            for k, name in enumerate(c.get("names") or []):
                try:
                    v = float(re.sub(r"[^\d.]", "", str((c.get("totals") or [])[k])))
                except (ValueError, IndexError):
                    continue
                if name == "totalGoals":
                    g = v
                elif name == "goalAssists":
                    a = v
                elif name in ("appearances", "gamesPlayed"):
                    p = v
        if g is None or not at.get("displayName"):
            continue
        team = at.get("teamName") or at.get("teamShortName") or \
            ((at.get("teams") or [{}])[0] or {}).get("displayName") or ""
        rows.append(dict(n=at["displayName"], t=team, g=int(g), a=None if a is None else int(a),
                         p=None if p is None else int(p), img=photo(at)))
    return [r for r in rows if r["g"] > 0]


def _core_leaders(sl):
    yr0 = datetime.now(timezone.utc).year
    for yr in (yr0, yr0 - 1):
        j = fetch_json(CORE.format(sl=sl, yr=yr))
        cat = next((c for c in (j or {}).get("categories", [])
                    if re.search(r"goal", c.get("name") or "", re.I)
                    and not re.search(r"assist|against|conced", c.get("name") or "", re.I)), None)
        if not cat:
            continue
        rows = []
        for l in (cat.get("leaders") or [])[:20]:
            ref = lambda o: (o or {}).get("$ref", "").replace("http:", "https:")
            at = fetch_json(ref(l.get("athlete"))) if ref(l.get("athlete")) else None
            tm = fetch_json(ref(l.get("team"))) if ref(l.get("team")) else None
            if at and at.get("displayName"):
                rows.append(dict(n=at["displayName"], t=(tm or {}).get("displayName") or "",
                                 g=int(float(l.get("value") or 0)), a=None, p=None, img=photo(at)))
        rows = [r for r in rows if r["g"] > 0]
        if rows:
            return rows
    return []


def league_scorers(league, pages=1):
    """Meilleurs buteurs d'une compétition (liste triée, éventuellement sur 2 pages)."""
    ck = (league["key"], pages)
    if ck in _SC_CACHE:
        return _SC_CACHE[ck]
    rows = []
    for sl in league["slugs"]:
        for pg in range(1, pages + 1):
            rows += _athletes(fetch_json(BYATH.format(sl=sl, pg=pg)))
        if not rows:
            rows = _core_leaders(sl)
        if rows:
            break
    rows.sort(key=lambda r: (-r["g"], -(r["a"] or 0), r["n"]))
    _SC_CACHE[ck] = rows
    return rows


# ----------------------------------------------------------------------------- statistiques d'équipe (classement ESPN)
STANDINGS = "https://site.api.espn.com/apis/v2/sports/soccer/{sl}/standings"
_STAND = {}


def league_standings(lg):
    """Lignes du classement d'une compétition (une seule requête par compétition)."""
    if lg["key"] in _STAND:
        return _STAND[lg["key"]]
    rows = []

    def walk(n):
        if not isinstance(n, dict):
            return
        for en in ((n.get("standings") or {}).get("entries") or []):
            st = {x.get("name"): x.get("value") for x in (en.get("stats") or []) if isinstance(x, dict)}
            rows.append({"team": (en.get("team") or {}).get("displayName") or "", "st": st})
        for ch in (n.get("children") or []):
            walk(ch)

    for sl in lg["slugs"]:
        walk(fetch_json(STANDINGS.format(sl=sl)) or {})
        if rows:
            break
    _STAND[lg["key"]] = rows
    return rows


def club_standing(c, rows):
    pat = re.compile(c["pat"], re.I)
    for r in rows:
        t = norm(r["team"])
        if pat.search(t) and not EXC.search(t):
            return r["st"]
    return None


def _n(st, k):
    try:
        return float(st.get(k))
    except (TypeError, ValueError):
        return None


# ----------------------------------------------------------------------------- textes et noms par langue
def tx(L, key, **kw):
    return I.S[L][key].format(**kw)


def tz_of(L):
    return ZoneInfo(I.TZNAME[L])


def local(L, d):
    return d.astimezone(tz_of(L))


def cn(L, name):
    return I.club_name(L, name, ROOT)


def pn(L, name):
    return I.player_name(L, name, ROOT)


def ln(L, fr_name):
    return I.league_name(L, fr_name)


def lg_en_ar_name(L, league):
    """Nom de compétition d'un dict league (clé « name » en français)."""
    return ln(L, league["name"]) if league else ""


def stats_html(L, c, st, league):
    """Tableau des statistiques de la saison du club (rang, bilan, buts, points par match)."""
    if not st:
        return "", None
    gp, w, d, l = _n(st, "gamesPlayed"), _n(st, "wins"), _n(st, "ties"), _n(st, "losses")
    gf, ga, pts, rk = _n(st, "pointsFor"), _n(st, "pointsAgainst"), _n(st, "points"), _n(st, "rank")
    if not gp:
        return "", None
    i = lambda v: "" if v is None else str(int(v))
    f2 = lambda v: "" if v is None else I.num(L, v)
    diff = (gf - ga) if gf is not None and ga is not None else None
    name = cn(L, c["name"])
    rows = [(tx(L, "st_rank"), (I.ordinal(L, rk).replace("المركز ", "") if L == "ar" and rk else I.ordinal(L, rk) if rk else "")),
            (tx(L, "st_gp"), i(gp)), (tx(L, "st_w"), i(w)), (tx(L, "st_d"), i(d)), (tx(L, "st_l"), i(l)),
            (tx(L, "st_gf"), i(gf)), (tx(L, "st_ga"), i(ga)),
            (tx(L, "st_gd"), "" if diff is None else f"{int(diff):+d}"), (tx(L, "st_pts"), i(pts)),
            (tx(L, "st_ppg"), f2(pts / gp) if pts is not None else ""),
            (tx(L, "st_gfpg"), f2(gf / gp) if gf is not None else ""),
            (tx(L, "st_gapg"), f2(ga / gp) if ga is not None else ""),
            (tx(L, "st_wr"), (f"{round(w / gp * 100)} %" if L in ("fr", "de") else f"{round(w / gp * 100)}%") if w is not None else "")]
    rows = [r for r in rows if r[1] != ""]
    lgn = lg_en_ar_name(L, league) if league else ln(L, c["league"])
    html_ = (f"<h2>{e(tx(L, 'h_stats', name=name, lg=lgn))}</h2><table><thead><tr><th>{e(tx(L, 'th_stat'))}</th><th>{e(tx(L, 'th_val'))}</th></tr></thead><tbody>"
             + "".join(f"<tr><td>{e(a)}</td><td class='g'>{e(b)}</td></tr>" for a, b in rows) + "</tbody></table>")
    faq = None
    if rk:
        faq = (tx(L, "q_rank", name=name),
               tx(L, "a_rank", name=name, rk=I.ordinal(L, rk), lg=lgn, pts=I.plural(L, pts or 0, "point"), gp=I.plural(L, gp, "match"),
                  w=I.plural(L, w or 0, "win"), d=I.plural(L, d or 0, "draw"), l=I.plural(L, l or 0, "loss"),
                  gf=I.plural(L, gf or 0, "gf"), ga=I.plural(L, ga or 0, "ga")))
    return html_, faq


# ----------------------------------------------------------------------------- gabarit HTML
CSS = """
:root{--bg:#070b16;--card:#111a2e;--bd:#1f2b45;--tx:#e8edf7;--mu:#93a1bd;--ac:#22c55e;--rd:#ef4444}
main{line-height:1.6}
a{color:var(--ac);text-decoration:none}a:hover{text-decoration:underline}
.c{max-width:860px;margin:0 auto;padding:0 16px}
h1{font-size:1.5rem;line-height:1.25;margin:1.4rem 0 .4rem}h2{font-size:1.1rem;margin:1.6rem 0 .6rem}h3{font-size:.95rem;margin:1rem 0 .2rem}
p{margin:.4rem 0;color:var(--mu)}.crumbs{font-size:.8rem;color:var(--mu);margin-top:1rem}
.next{background:linear-gradient(135deg,#0f2a1d,#11202f);border:1px solid rgba(34,197,94,.4);border-radius:16px;padding:14px 16px;margin:12px 0}
.next small{color:var(--ac);font-weight:800;font-size:.7rem;text-transform:uppercase;letter-spacing:.5px}.next b{display:block;font-size:1.1rem;margin:4px 0 2px}.next span{color:var(--mu);font-size:.9rem}
.m{list-style:none;padding:0;margin:0}.m li{display:grid;grid-template-columns:96px 1fr auto;gap:10px;align-items:center;background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:10px 12px;margin-bottom:8px;font-size:.92rem}
.m .d{color:var(--mu);font-size:.78rem;font-weight:700}.m .s{font-weight:800;color:var(--ac);white-space:nowrap}.m .l{color:var(--mu);font-size:.72rem;display:block}
.live{color:var(--rd)!important}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--bd);border-radius:12px;overflow:hidden;font-size:.92rem}
th,td{padding:9px 12px;text-align:start;border-bottom:1px solid var(--bd)}th{color:var(--mu);font-size:.75rem;text-transform:uppercase}td.n,th.n{width:44px;text-align:center}td.g{font-weight:800;color:var(--ac)}tr:last-child td{border-bottom:0}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.chips a{border:1px solid var(--bd);background:var(--card);color:var(--tx);font-weight:700;font-size:.82rem;padding:7px 12px;border-radius:999px}
.cta{display:inline-block;background:var(--ac);color:#04210f;font-weight:800;padding:10px 16px;border-radius:12px;margin:10px 0}.cta:hover{text-decoration:none;filter:brightness(1.1)}
footer{border-top:1px solid var(--bd);margin-top:2.5rem;padding:1rem 0 2rem;color:var(--mu);font-size:.82rem;text-align:center}footer a{color:var(--mu);margin:0 7px}
.lang-links{display:flex;flex-wrap:wrap;gap:6px 14px;justify-content:center;margin:0 0 .8rem}.lang-links a{margin:0}.lang-links a[aria-current]{color:var(--ac);font-weight:700}
.legal-links{margin:0 0 .6rem}
.grp{font-weight:800;margin:1.2rem 0 .3rem}
.frm{margin:6px 0 10px}.fb{display:inline-block;width:30px;height:30px;line-height:30px;text-align:center;border-radius:8px;font-weight:800;margin-inline-end:6px;color:#04210f}.fb.V{background:#22c55e}.fb.N{background:#eab308}.fb.D{background:#ef4444;color:#fff}
.pl{display:flex;align-items:center;gap:10px}.av{position:relative;width:40px;height:40px;flex:0 0 auto;border-radius:50%;overflow:hidden;background:linear-gradient(135deg,#334155,#475569);color:#fff;font-size:.7rem;font-weight:800;display:flex;align-items:center;justify-content:center}
.av::before{content:attr(data-i)}.av img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;background:#1e293b}
html[dir=rtl] body{text-align:right}
html.emb header,html.emb footer,html.emb #tabbar,html.emb .more-sheet{display:none!important}html.emb body{padding-bottom:0!important}
@media(max-width:560px){.m li{grid-template-columns:1fr auto}.m .d{grid-column:1/-1}}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch;border-radius:12px}.tw table{min-width:0}
@media(max-width:700px){
body{padding-bottom:calc(92px + env(safe-area-inset-bottom))}
table{font-size:.82rem}th,td{padding:8px 6px}th{font-size:.62rem;letter-spacing:0}td.n,th.n{width:26px;padding-inline:4px}
.pl{gap:6px}.av{width:28px;height:28px;font-size:.6rem}.av img{width:28px;height:28px}
td:nth-child(n+4),th:nth-child(n+4){text-align:center;width:34px}}
"""

TS_RE = re.compile(r"<!--TS-->.*?<!--/TS-->", re.S)


def url_of(L, rel):
    """URL absolue de la version L d'une page (rel = chemin français : /clubs/x.html ou /clubs/)."""
    return BASE + I.PREFIX[L] + rel


def page(L, title, desc, rel, body, ld, noindex=False):
    url = url_of(L, rel)
    ROBOTS = "noindex,follow" if noindex else "index,follow,max-image-preview:large"
    ld_json = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    now = datetime.now(tz_of(L))
    ts = "<!--TS-->" + tx(L, "updated", d=now.day, m=I.MONTHS[L][now.month - 1], y=now.year, t=f"{now:%H:%M}", tz=tx(L, "tz")) + "<!--/TS-->"
    alts = "".join(f'<link rel="alternate" hreflang="{x}" href="{url_of(x, rel)}">\n' for x in I.LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{url_of("fr", rel)}">\n'
    alt_urls = {x: I.PREFIX[x] + rel for x in I.LANGS}   # sélecteur de langue de l'en-tête : même page dans chaque langue
    direction = "rtl" if L == "ar" else "ltr"
    others = "".join(f'<meta property="og:locale:alternate" content="{I.OG_LOCALE[x]}">' for x in I.LANGS if x != L)
    fontar = GM.FONT_AR if L == "ar" else ""
    header = GM.header_html(L, alt_urls).replace('<a class="on" aria-current="page" ', "<a ", 1)   # aucun onglet « Matchs du jour » actif ici
    footer = GM.footer_html(L, alt_urls).replace("</div></footer>", f"<p>{ts}</p></div></footer>", 1)
    return f"""<!DOCTYPE html>
<html lang="{I.HTML_LANG[L]}" dir="{direction}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{alts}<meta name="robots" content="{ROBOTS}">
<meta name="theme-color" content="#070b16">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png?v=2">
<link rel="icon" href="/favicon.ico?v=2">
<link rel="apple-touch-icon" href="/favicon-192x192.png?v=2">
<link rel="manifest" href="/manifest.webmanifest">
<meta property="og:type" content="website"><meta property="og:site_name" content="FootLive Pro">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/og-image.png">
<meta property="og:locale" content="{I.OG_LOCALE[L]}">{others}
<meta name="twitter:card" content="summary_large_image">
{ld_json}
<link rel="dns-prefetch" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=optional" rel="preload" as="style" onload="this.onload=null;if(matchMedia('(min-width:700px)').matches)this.rel='stylesheet'">
<noscript><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=optional" rel="stylesheet"></noscript>
<link rel="stylesheet" href="/site-shell.css?v=6">
<script>try{{if(self!==top)document.documentElement.classList.add('emb');parent.postMessage({{fl_url:location.pathname+location.search}},location.origin)}}catch(e){{document.documentElement.classList.add('emb')}}</script>
{fontar}<style>{CSS}</style></head><body>
{GM.shell_parts()[1]}
{header}
<main class="c">
{body.replace('<table>', '<div class="tw"><table>').replace('</table>', '</table></div>')}
</main>
{footer}</body></html>
"""


def write_if_changed(rel, content, written):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    written.append(rel)
    if os.path.exists(path):
        old = open(path, encoding="utf-8").read()
        if TS_RE.sub("", old) == TS_RE.sub("", content):
            return False
    open(path, "w", encoding="utf-8").write(content)
    return True


def breadcrumb(L, items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + I.PREFIX[L] + p} for i, (n, p) in enumerate(items)]}


def faq_ld(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


# ----------------------------------------------------------------------------- pages clubs
def match_li(L, m):
    d = local(L, m["start"])
    live = m["state"] == "in"
    if m["off"]:
        s, cls = tx(L, "postponed"), ""
    elif m["state"] == "pre":
        s, cls = f"{d:%H:%M}", ""
    else:
        s, cls = f"{m['hs'] if m['hs'] is not None else 0} – {m['as_'] if m['as_'] is not None else 0}", ("live" if live else "")
    hn, an = cn(L, m["home"]), cn(L, m["away"])
    h = f"<b>{e(hn)}</b>" if m["is_h"] else e(hn)
    a = e(an) if m["is_h"] else f"<b>{e(an)}</b>"
    when = f'<span class="live">{e(tx(L, "live_tag"))}</span>' if live else I.day_short(L, d)
    return (f'<li><span class="d">{when}</span><span>{h} – {a}<span class="l">{e(ln(L, m["lg"]))}</span></span>'
            f'<span class="s {cls}">{s}</span></li>')


def match_text(L, m):
    sc = f"{m['hs'] if m['hs'] is not None else 0}–{m['as_'] if m['as_'] is not None else 0}"
    return f"{cn(L, m['home'])} {sc} {cn(L, m['away'])}"


LEAGUE_PAGE = {"Premier League": "/premier-league.html", "Bundesliga": "/bundesliga.html", "Serie A": "/serie-a.html",
               "LaLiga": "/laliga.html", "Ligue 1": "/ligue-1.html", "Liga Portugal": "/liga-portugal.html",
               "Eredivisie": "/eredivisie.html", "Botola Pro": "/botola-pro.html"}


def result_of(m):
    hs, as_ = (m["hs"] or 0), (m["as_"] or 0)
    mine, opp = (hs, as_) if m["is_h"] else (as_, hs)
    return ("V" if mine > opp else "D" if mine < opp else "N"), mine, opp


def form_block(L, name, past):
    """Forme récente : pastilles V/N/D et résumé des 5 derniers matchs connus."""
    last = past[:5]
    if not last:
        return "", None
    res = [result_of(m) for m in last]
    w = sum(1 for r in res if r[0] == "V")
    d = sum(1 for r in res if r[0] == "N")
    l = sum(1 for r in res if r[0] == "D")
    gf = sum(r[1] for r in res)
    ga = sum(r[2] for r in res)
    lab = {"V": tx(L, "R_W"), "N": tx(L, "R_D"), "D": tx(L, "R_L")}
    badges = "".join(f'<span class="fb {r[0]}">{lab[r[0]]}</span>' for r in reversed(res))
    deb = tx(L, "form_last1") if len(res) == 1 else tx(L, "form_lastn", n=len(res))
    txt = tx(L, "form_txt", deb=deb, name=name, w=I.plural(L, w, "win"), d=I.plural(L, d, "draw"), l=I.plural(L, l, "loss"),
             gf=I.plural(L, gf, "gf"), ga=I.plural(L, ga, "ga"))
    html_ = (f"<h2>{e(tx(L, 'h_form', name=name))}</h2><div class='frm'>{badges}</div><p>{e(txt)}</p>"
             f"<p><small>{e(tx(L, 'form_legend'))}</small></p>")
    return html_, (tx(L, "q_form", name=name), txt)


def season_block(L, c, st, rows, league, scorers):
    """Bilan de la saison rédigé à partir du classement (aucun chiffre inventé)."""
    if not st:
        return "", []
    gp, w, d, l = _n(st, "gamesPlayed"), _n(st, "wins"), _n(st, "ties"), _n(st, "losses")
    gf, ga, pts, rk = _n(st, "pointsFor"), _n(st, "pointsAgainst"), _n(st, "points"), _n(st, "rank")
    if not gp or pts is None:
        return "", []
    name = cn(L, c["name"])
    lgn = lg_en_ar_name(L, league) if league else ln(L, c["league"])
    f1 = lambda v: I.num(L, v)
    parts, faqs = [], []
    n = len(rows or [])
    lead = None
    if rows:
        allp = [_n(r["st"], "points") for r in rows]
        allp = [x for x in allp if x is not None]
        lead = max(allp) if allp else None
    if rk:
        band = ""
        if n >= 6:
            band = tx(L, "s_top") if rk <= n / 3 else tx(L, "s_bot") if rk > 2 * n / 3 else tx(L, "s_mid")
        parts.append(tx(L, "s_rank", name=name, rk=I.ordinal(L, rk), lg=lgn, of=(tx(L, "s_of", n=n) if n else ""),
                        pts=I.plural(L, pts, "point"), gp=I.plural(L, gp, "match"), ppg=f1(pts / gp), band=band))
    if lead is not None and rk and rk != 1:
        gap = int(lead - pts)
        t = tx(L, "s_gap", name=name, gap=I.plural(L, gap, "point"), lg=lgn) if gap > 0 else tx(L, "s_gap0", name=name, lg=lgn)
        parts.append(t)
        faqs.append((tx(L, "q_gap", name=name), t))
    elif rk == 1 and rows and len(rows) > 1:
        sec = sorted([x for x in (_n(r["st"], "points") for r in rows) if x is not None], reverse=True)
        if len(sec) > 1:
            parts.append(tx(L, "s_lead", name=name, lg=lgn, gap=I.plural(L, int(sec[0] - sec[1]), "point")))
    if gf is not None and ga is not None:
        gfm, gam = gf / gp, ga / gp
        att = tx(L, "att_hi") if gfm >= 2.0 else tx(L, "att_lo") if gfm <= 1.0 else tx(L, "att_mid")
        dfn = tx(L, "def_hi") if gam <= 0.9 else tx(L, "def_lo") if gam >= 1.6 else tx(L, "def_mid")
        parts.append(tx(L, "s_gfga", gfm=f1(gfm), gam=f1(gam), name=name, att=att, dfn=dfn))
    if scorers and gf and scorers[0]["g"] <= gf and scorers[0]["g"] > 0:
        t = scorers[0]
        parts.append(tx(L, "s_top_sc", p=pn(L, t["n"]), g=I.plural(L, t["g"], "goal"), gf=int(gf), pct=round(t["g"] / gf * 100)))
    if not parts:
        return "", faqs
    return f"<h2>{e(tx(L, 'h_season', name=name))}</h2>" + "".join(f"<p>{e(x)}</p>" for x in parts), faqs


def more_links(L, c, league):
    px = I.PREFIX[L]
    items = []
    lp = LEAGUE_PAGE.get(c["league"])
    if lp:
        items.append((px + lp, tx(L, "more_lg", lg=ln(L, c["league"]))))
    items += [(px + "/programme-tv.html", tx(L, "more_tv")), (px + "/matchs-du-jour.html", tx(L, "more_today")),
              (px + "/classements.html", tx(L, "more_stand")), (px + "/radio.html", tx(L, "more_radio"))]
    return (f"<h2>{e(tx(L, 'h_more'))}</h2><div class='chips'>"
            + "".join(f'<a href="{u}">{e(t)}</a>' for u, t in items) + "</div>")


def club_page(L, c, ms, scorers, league, same_league, stand=None, rows=None):
    px = I.PREFIX[L]
    up = sorted([m for m in ms if m["state"] != "post" and not m["off"]], key=lambda m: m["start"])
    past = sorted([m for m in ms if m["state"] == "post"], key=lambda m: m["start"], reverse=True)
    name = cn(L, c["name"])
    tzn = tx(L, "tz")
    lgn_club = ln(L, c["league"])
    if up:
        n = up[0]
        nd = local(L, n["start"])
        when = tx(L, "at_tz", t=f"{nd:%H:%M}", tz=tzn) if n["state"] == "pre" else tx(L, "in_progress")
        nlg = ln(L, n["lg"]) if n["lg"] else ""
        nxt = tx(L, "next_line", home=cn(L, n["home"]), away=cn(L, n["away"]), day=I.day_long(L, nd), when=when,
                 lg=(tx(L, "in_lg", lg=nlg) if nlg else ""))
        box = (f'<div class="next"><small>{e(tx(L, "box_live") if n["state"] == "in" else tx(L, "box_next"))}</small>'
               f'<b>{e(cn(L, n["home"]))} – {e(cn(L, n["away"]))}</b><span>{e(I.day_long(L, nd))}'
               + (e(tx(L, "at_tz", t=f"{nd:%H:%M}", tz=tzn)) if n["state"] == "pre" else "")
               + (f" · {e(nlg)}" if nlg else "") + "</span></div>")
    else:
        nxt = None
        box = f'<div class="next"><small>{e(tx(L, "box_next"))}</small><b>{e(tx(L, "box_none"))}</b><span>{e(tx(L, "box_none2"))}</span></div>'
    q_next = tx(L, "q_next", name=name)
    a_next = tx(L, "a_next", name=name, nxt=nxt) if nxt else tx(L, "a_next_none", name=name)
    q_last = tx(L, "q_last", name=name)
    if past:
        pl = ln(L, past[0]["lg"]) if past[0]["lg"] else ""
        a_last = tx(L, "a_last", name=name, m=match_text(L, past[0]), lg=(f" ({pl})" if pl else ""), day=I.day_long(L, local(L, past[0]["start"])))
    else:
        a_last = tx(L, "a_last_none", name=name)
    faqs = [(q_next, a_next), (q_last, a_last)]
    st_html, st_faq = stats_html(L, c, stand, league)
    if st_faq:
        faqs.append(st_faq)
    form_html, form_faq = form_block(L, name, past)
    if form_faq:
        faqs.append(form_faq)
    season_html, season_faqs = season_block(L, c, stand, rows, league, scorers)
    faqs.extend(season_faqs)
    faqs.append((tx(L, "q_where", name=name), tx(L, "a_where", name=name)))
    sc_html = ""
    if scorers:
        t = scorers[0]
        a_top = tx(L, "a_top", p=pn(L, t["n"]), name=name, lg=(lg_en_ar_name(L, league) if league else tx(L, "lg_default")), g=I.plural(L, t["g"], "goal"))
        faqs.append((tx(L, "q_top", name=name), a_top))
        sc_html = (f"<h2>{e(tx(L, 'h_scorers_club', name=name))}</h2><table><thead><tr><th class='n'>#</th><th>{e(tx(L, 'th_player'))}</th><th>{e(tx(L, 'th_mp'))}</th><th>{e(tx(L, 'th_ast'))}</th><th>{e(tx(L, 'th_goals'))}</th></tr></thead><tbody>"
                   + "".join(f"<tr><td class='n'>{i + 1}</td><td>{e(pn(L, r['n']))}</td><td>{'' if r['p'] is None else r['p']}</td><td>{'' if r['a'] is None else r['a']}</td><td class='g'>{r['g']}</td></tr>"
                             for i, r in enumerate(scorers[:10])) + "</tbody></table>")
    sc_txt = tx(L, "and_scorers_intro") if scorers else ""
    intro = tx(L, "club_intro", name=name, country=I.country_name(L, c["country"]), league=lgn_club, sc=sc_txt, nxt=(a_next if nxt else "")).strip()
    links = "".join(f'<a href="{px}/clubs/{x["slug"]}.html">{e(cn(L, x["name"]))}</a>' for x in same_league[:14])
    bt = (f'<p><a href="{px}/buteurs/{league["key"]}.html">{e(tx(L, "bt_link", lg=lg_en_ar_name(L, league)))}</a></p>' if league else "")
    body = (f'<p class="crumbs"><a href="{px}/">{e(tx(L, "home"))}</a> › <a href="{px}/clubs/">{e(tx(L, "nav_clubs"))}</a> › {e(name)}</p>'
            f"<h1>{e(tx(L, 'club_h1', flag=c['flag'], name=name))}</h1><p>{e(intro)}</p>{box}"
            f'<a class="cta" href="{px}/#club-{c["slug"]}">{e(tx(L, "cta_club", name=name))}</a>'
            + (f'<h2>{e(tx(L, "h_next"))}</h2><ul class="m">{"".join(match_li(L, m) for m in up[:5])}</ul>' if up else "")
            + (f'<h2>{e(tx(L, "h_last"))}</h2><ul class="m">{"".join(match_li(L, m) for m in past[:5])}</ul>' if past else "")
            + form_html + st_html + season_html + sc_html
            + f"<h2>{e(tx(L, 'h_faq'))}</h2>" + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in faqs)
            + (f"<h2>{e(tx(L, 'h_others', lg=lgn_club))}</h2><div class='chips'>{links}</div>" if links else "")
            + bt + more_links(L, c, league))
    desc = tx(L, "club_desc", name=name, sc=(tx(L, "and_scorers") if scorers else ""))
    rel = f"/clubs/{c['slug']}.html"
    ld = [{"@context": "https://schema.org", "@type": "SportsTeam", "name": name, "sport": "Soccer",
           "memberOf": {"@type": "SportsOrganization", "name": lgn_club},
           "location": {"@type": "Place", "name": I.country_name(L, c["country"])}, "url": url_of(L, rel)},
          breadcrumb(L, [(tx(L, "home"), "/"), (tx(L, "nav_clubs"), "/clubs/"), (name, rel)]), faq_ld(faqs)]
    return page(L, tx(L, "club_title", name=name), desc, rel, body, ld)


def clubs_index(L, clubs):
    px = I.PREFIX[L]
    groups = {}
    for c in clubs:
        groups.setdefault(c["country"], []).append(c)
    body = (f'<p class="crumbs"><a href="{px}/">{e(tx(L, "home"))}</a> › {e(tx(L, "nav_clubs"))}</p>'
            f"<h1>{e(tx(L, 'idx_club_h1'))}</h1><p>{e(tx(L, 'idx_club_p', n=len(clubs)))}</p>"
            + "".join(f"<div class='grp'>{g[0]['flag']} {e(I.country_name(L, k))}</div><div class='chips'>"
                      + "".join(f'<a href="{px}/clubs/{x["slug"]}.html">{e(cn(L, x["name"]))}</a>' for x in g) + "</div>" for k, g in groups.items())
            + f'<p><a href="{px}/buteurs/">{e(tx(L, "idx_club_see"))}</a></p>')
    return page(L, tx(L, "idx_club_title"), tx(L, "idx_club_desc", n=len(clubs)), "/clubs/", body,
                [breadcrumb(L, [(tx(L, "home"), "/"), (tx(L, "nav_clubs"), "/clubs/")])])


# ----------------------------------------------------------------------------- pages buteurs
def av_img(r):
    return (f'<img src="{e(r["img"])}" alt="{e(r["n"])}" width="40" height="40" loading="lazy" decoding="async" onerror="this.remove()">'
            if r.get("img") else "")


def scorers_page(L, lg, rows, others):
    px = I.PREFIX[L]
    name = ln(L, lg["name"])
    if rows:
        t = rows[0]
        tm = f" ({cn(L, t['t'])})" if t["t"] else ""
        ans = tx(L, "sc_ans", p=pn(L, t["n"]), t=tm, name=name, g=I.plural(L, t["g"], "goal"))
    else:
        ans = tx(L, "sc_ans_none", name=name)
    faqs = [(tx(L, "sc_q1", name=name), ans), (tx(L, "sc_q2"), tx(L, "sc_a2"))]
    table = (f"<table><thead><tr><th class='n'>#</th><th>{e(tx(L, 'th_player'))}</th><th>{e(tx(L, 'th_team'))}</th><th>{e(tx(L, 'th_mp'))}</th><th>{e(tx(L, 'th_ast'))}</th><th>{e(tx(L, 'th_goals'))}</th></tr></thead><tbody>"
             + "".join(f"<tr><td class='n'>{i + 1}</td><td><span class='pl'><span class='av' data-i='{e(initials(r['n']))}'>{av_img(r)}</span>{e(pn(L, r['n']))}</span></td><td>{e(cn(L, r['t']))}</td><td>{'' if r['p'] is None else r['p']}</td><td>{'' if r['a'] is None else r['a']}</td><td class='g'>{r['g']}</td></tr>" for i, r in enumerate(rows[:25]))
             + "</tbody></table>") if rows else f"<p>{e(tx(L, 'sc_na'))}</p>"
    chips = "".join(f'<a href="{px}/buteurs/{o["key"]}.html">{e(ln(L, o["name"]))}</a>' for o in others)
    rel = f"/buteurs/{lg['key']}.html"
    body = (f'<p class="crumbs"><a href="{px}/">{e(tx(L, "home"))}</a> › <a href="{px}/buteurs/">{e(tx(L, "nav_scorers"))}</a> › {e(name)}</p>'
            f"<h1>{e(tx(L, 'sc_h1', name=name))}</h1>"
            f"<p>{e(tx(L, 'sc_p', name=name, ans=ans))}</p>"
            f'<a class="cta" href="{px}/#buteurs-{lg["key"]}">{e(tx(L, "sc_cta"))}</a>{table}'
            f"<h2>{e(tx(L, 'h_faq'))}</h2>" + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in faqs)
            + f"<h2>{e(tx(L, 'sc_others'))}</h2><div class='chips'>{chips}</div>")
    ld = [breadcrumb(L, [(tx(L, "home"), "/"), (tx(L, "nav_scorers"), "/buteurs/"), (name, rel)]), faq_ld(faqs)]
    if rows:
        ld.append({"@context": "https://schema.org", "@type": "ItemList", "name": tx(L, "sc_ld", name=name),
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": tx(L, "sc_item", p=pn(L, r["n"]), g=I.plural(L, r["g"], "goal"))} for i, r in enumerate(rows[:10])]})
    top = tx(L, "sc_desc_top", p=pn(L, rows[0]["n"]), g=I.plural(L, rows[0]["g"], "goal")) if rows else ""
    return page(L, tx(L, "sc_title", name=name), tx(L, "sc_desc", name=name, top=top), rel, body, ld, noindex=not rows)


def scorers_index(L, leagues):
    px = I.PREFIX[L]
    groups = {}
    for l in leagues:
        groups.setdefault(l["group"], []).append(l)
    body = (f'<p class="crumbs"><a href="{px}/">{e(tx(L, "home"))}</a> › {e(tx(L, "nav_scorers"))}</p><h1>{e(tx(L, "idx_sc_h1"))}</h1>'
            f"<p>{e(tx(L, 'idx_sc_p'))}</p>"
            + "".join(f"<div class='grp'>{e(I.group_name(L, k))}</div><div class='chips'>" + "".join(f'<a href="{px}/buteurs/{x["key"]}.html">{e(ln(L, x["name"]))}</a>' for x in g) + "</div>" for k, g in groups.items())
            + f'<p><a href="{px}/clubs/">{e(tx(L, "idx_sc_see"))}</a></p>')
    return page(L, tx(L, "idx_sc_title"), tx(L, "idx_sc_desc"), "/buteurs/", body,
                [breadcrumb(L, [(tx(L, "home"), "/"), (tx(L, "nav_scorers"), "/buteurs/")])])


# ----------------------------------------------------------------------------- principal
def main():
    clubs, leagues = parse_index()
    print(f"{len(clubs)} clubs, {len(leagues)} compétitions lus dans index.html")
    lg_names = {}
    for l in leagues:
        for s in l["slugs"]:
            lg_names[s] = l["name"]
    matches = load_matches(men_slugs(clubs, leagues))
    if not matches:
        print("Aucune donnée de matchs reçue : pages existantes conservées (elles vieillissent). Échec volontaire pour que le workflow passe au rouge.", file=sys.stderr)
        return 1
    print(len(matches), "matchs chargés")
    written = []
    changed = 0
    bt_leagues = [l for l in leagues if not BT_SKIP.search(l["key"])]
    by_key = {l["key"]: l for l in bt_leagues}
    langs = I.LANGS

    def out(L, rel):  # chemin de fichier d'une page dans la langue L
        return (I.PREFIX[L].lstrip("/") + "/" if L != "fr" else "") + rel

    # --- clubs (données lues une fois, pages écrites dans chaque langue)
    for c in clubs:
        try:
            lg = next((l for l in bt_leagues if same_league(l, c["league"])), None)
            ms = club_matches(c, matches, lg_names, set(lg["slugs"]) if lg else set())
            if not lg and ms:  # repli : compétition nationale la plus fréquente dans les matchs trouvés
                cnt = {}
                for m in ms:
                    if m["slug"] and not NATIONAL.match(m["slug"]):
                        cnt[m["slug"]] = cnt.get(m["slug"], 0) + 1
                top = max(cnt, key=cnt.get) if cnt else None
                lg = next((l for l in bt_leagues if top in l["slugs"]), None)
            scorers = []
            if lg:
                pat = re.compile(c["pat"], re.I)
                scorers = [r for r in league_scorers(lg, pages=2) if r["t"] and pat.search(norm(r["t"])) and not EXC.search(norm(r["t"]))]
            same = [x for x in clubs if x["league"] == c["league"] and x["slug"] != c["slug"]]
            rows = league_standings(lg) if lg else []
            stand = club_standing(c, rows) if lg else None
            for L in langs:
                changed += write_if_changed(out(L, f"clubs/{c['slug']}.html"), club_page(L, c, ms, scorers, lg, same, stand, rows), written)
        except Exception as ex:  # noqa : une erreur sur un club ne doit pas bloquer les autres
            print("  ! club", c["slug"], ex, file=sys.stderr)
    for L in langs:
        changed += write_if_changed(out(L, "clubs/index.html"), clubs_index(L, clubs), written)

    # --- buteurs
    done = []
    empty = set()
    for l in bt_leagues:
        try:
            rows = league_scorers(l, pages=1)
            old = os.path.join(ROOT, f"buteurs/{l['key']}.html")
            if not rows and os.path.exists(old) and "Classement indisponible" not in open(old, encoding="utf-8").read():
                for L in langs:  # données indisponibles : on garde les anciennes pages qui, elles, ont des données
                    written.append(out(L, f"buteurs/{l['key']}.html"))
                done.append(l)
                continue
            if not rows:
                for L in langs:  # page vide : noindex et hors sitemap
                    empty.add(out(L, f"buteurs/{l['key']}.html"))
            others = [by_key[k] for k in BT_TOP if k in by_key and k != l["key"]]
            for L in langs:
                changed += write_if_changed(out(L, f"buteurs/{l['key']}.html"), scorers_page(L, l, rows, others), written)
            done.append(l)
        except Exception as ex:  # noqa
            print("  ! buteurs", l["key"], ex, file=sys.stderr)
    for L in langs:
        changed += write_if_changed(out(L, "buteurs/index.html"), scorers_index(L, done), written)

    # --- sitemap (avec les versions linguistiques de chaque page)
    today = datetime.now(PARIS).strftime("%Y-%m-%d")
    pages_fr = ["/clubs/", "/buteurs/"] + [f"/{p}" for p in written
                                          if not p.startswith(tuple(I.PREFIX[x].lstrip("/") + "/" for x in langs if x != "fr")) and p not in ("clubs/index.html", "buteurs/index.html")
                                          and p not in empty]
    urls = []
    for rel in pages_fr:
        for L in langs:
            urls.append((L, rel))
    entries = []
    for L, rel in urls:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{url_of(x, rel)}"/>' for x in langs)
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{url_of("fr", rel)}"/>'
        entries.append(f"  <url><loc>{url_of(L, rel)}</loc><lastmod>{today}</lastmod>{alts}</url>\n")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
           + "".join(entries) + "</urlset>\n")
    sm = os.path.join(ROOT, "sitemap-seo.xml")
    if not os.path.exists(sm) or re.sub(r"<lastmod>.*?</lastmod>", "", open(sm, encoding="utf-8").read()) != re.sub(r"<lastmod>.*?</lastmod>", "", xml):
        open(sm, "w", encoding="utf-8").write(xml)
        changed += 1
    # --- rapport : noms sans traduction arabe (restent en lettres latines sur les pages /ar/) ; à compléter dans names-ar.js
    rep = os.path.join(ROOT, "scripts", "noms-ar-manquants.txt")
    lines = (["# Clubs sans nom arabe"] + sorted(I.MISSING["club"]) + ["", "# Joueurs sans nom arabe"] + sorted(I.MISSING["player"]))
    new = "\n".join(lines) + "\n"
    if not os.path.exists(rep) or open(rep, encoding="utf-8").read() != new:
        open(rep, "w", encoding="utf-8").write(new)
        changed += 1
    print(f"{len(I.MISSING['club'])} clubs et {len(I.MISSING['player'])} joueurs sans nom arabe (voir scripts/noms-ar-manquants.txt)")
    print(f"{len(written)} pages traitées, {changed} fichiers modifiés")
    return 0


if __name__ == "__main__":
    sys.exit(main())
