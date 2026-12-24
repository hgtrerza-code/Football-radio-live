#!/usr/bin/env python3
"""FootLive Pro : génère une page statique INDEXABLE par match (matchs/<equipes>-<id>.html),
la page hub /matchs-du-jour.html et sitemap-matchs.xml, en français ET dans les 6 autres langues du site
(en, es, it, nl, de, ar : /<langue>/matchs-du-jour.html et /<langue>/matchs/<equipes>-<id>.html).

Pourquoi : les internautes cherchent « PSG Marseille heure chaîne score » ; jusqu'ici aucune page
du site ne pouvait se positionner sur ces requêtes (match.html est en noindex).

Chaque page reprend l'habillage de l'accueil : logo, barre de TOUS les onglets (lue dans index.html),
boutons « Buts » (alertes de but) et langue, et un bloc de texte SEO en bas de page.
Les textes de chaque langue sont dans scripts/match_i18n.py.

Source : matchs-du-jour.json (écrit par scripts/update-apercu.mjs). Bibliothèque standard uniquement.
Un registre (matchs/_registre.json) garde les matchs des derniers jours : la page d'un match reste en ligne
(et passe à « terminé ») au lieu de disparaître en 404. Les pages de plus de KEEP_DAYS jours sont supprimées.
Pour limiter le poids du dépôt, les versions traduites d'un match n'existent que dans une fenêtre de jours
autour d'aujourd'hui (LANG_WINDOW) ; au-delà, seule la page française reste en ligne.

À lancer à la racine du dépôt :  python3 scripts/generate_match_pages.py [--ping]
  --ping : prévient Bing/Yandex (IndexNow) des nouvelles pages.
"""
from urllib.parse import quote
import html, json, os, re, sys, unicodedata, urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from match_i18n import T, LANG_ORDER, LANG_NAMES, LOCALES, prefix, country_lg  # noqa: E402

_AR_T = None


def ar_name(name, lang):
    """Nom de club en arabe pour les pages /ar/ (dictionnaire de teams-ar.js, à la racine du site). Nom absent : inchangé."""
    global _AR_T
    if lang != "ar" or not name:
        return name
    if _AR_T is None:
        _AR_T = {}
        try:
            js = open("teams-ar.js", encoding="utf-8").read()
            d = json.loads(js[js.index("var T={") + 6: js.index("\n};") + 2])
            _AR_T = {**{k.lower(): v for k, v in d.items()}, **d}
        except Exception:
            pass
    name = name.strip()
    return _AR_T.get(name) or _AR_T.get(name.strip().lower()) or name


SITE = "https://www.footlivepro.com"
KEEP_DAYS = 30           # une page match reste en ligne 30 jours ; ensuite elle devient une redirection (voir EXPIRED)
KEEP_DAYS_BIG = 30       # grandes compétitions (COMP_PAGES) : « résultat X Y » reste recherché bien après le match, la page reste en ligne plus longtemps
LANG_WINDOW = (-1, 2)     # versions traduites : de hier à J+2 (jours de Paris)
BIG_LANG_WINDOW = (-3, 3)  # grandes compétitions (COMP_PAGES) : fenêtre plus large, ce sont les requêtes les plus recherchées
DIR = "matchs"
REG = os.path.join(DIR, "_registre.json")
EXPIRED = os.path.join(DIR, "_expirees.json")   # pages expirées : {nom: {"d": date d'expiration, "c": page compétition ou ""}} -> page de redirection
KEEP_STUB_DAYS = 365      # la redirection reste en ligne un an (le temps que Google oublie l'ancienne adresse)
STUB_TXT = {"fr": "Match terminé : redirection…", "en": "Match finished: redirecting…", "es": "Partido terminado: redirigiendo…",
            "it": "Partita conclusa: reindirizzamento…", "nl": "Wedstrijd afgelopen: doorverwijzen…", "de": "Spiel beendet: Weiterleitung…",
            "ar": "انتهت المباراة: جارٍ التحويل…"}
INDEXNOW_KEY = "b7e3f1a94c2d4e08a6d95f3c1e7b2a40"   # le fichier <clé>.txt doit exister à la racine
PARIS = ZoneInfo("Europe/Paris")
WORKER = "https://footlive.hgtrerza.workers.dev/soccer/"

ZONES = ["Europe/Paris", "Europe/London", "Africa/Casablanca", "Africa/Algiers", "Africa/Abidjan", "America/Toronto"]

# nom de compétition -> page du site
COMP_PAGES = [
    (r"^Ligue des champions$", "ligue-des-champions"), (r"^Ligue Europa$", "europa-league"),
    (r"^Ligue Conférence$", "conference-league"), (r"^Premier League$", "premier-league"),
    (r"^LaLiga$", "laliga"), (r"^Serie A$", "serie-a"), (r"^Bundesliga$", "bundesliga"),
    (r"^Ligue 1$", "ligue-1"), (r"^Liga Portugal$", "liga-portugal"), (r"^Eredivisie$", "eredivisie"),
    (r"botola", "botola-pro"),
]

esc = lambda s: html.escape(str(s), quote=True)

FORM_REG = {}   # registre des matchs, rempli dans main() : sert au bloc « derniers résultats » de chaque page
FORM_H = {"fr": "Derniers résultats de {t}", "en": "{t}: recent results", "es": "Últimos resultados de {t}",
          "it": "Ultimi risultati: {t}", "nl": "Laatste uitslagen van {t}", "de": "Letzte Ergebnisse von {t}",
          "ar": "آخر نتائج {t}"}


def form_block(m, lang, today):
    """Derniers résultats (déjà joués) des deux équipes, tirés du registre : contenu propre à chaque match."""
    out = []
    for side in ("home", "away"):
        team = m[side]
        rows = [x for x in FORM_REG.values()
                if x.get("state") == "post" and x["id"] != m["id"] and x["start"] < m["start"]
                and team in (x["home"], x["away"]) and x.get("h") is not None and x.get("a") is not None]
        rows = sorted(rows, key=lambda x: x["start"], reverse=True)[:5]
        if not rows:
            continue
        lis = ""
        for x in rows:
            d = datetime.fromisoformat(x["start"].replace("Z", "+00:00")).astimezone(PARIS)
            lis += (f'<li><span><time datetime="{esc(x["start"])}">{d.strftime("%d/%m")}</time> '
                    f'<a href="{match_href(x, lang, today)}">{esc(ar_name(x["home"], lang))} {x["h"]}–{x["a"]} {esc(ar_name(x["away"], lang))}</a></span>'
                    f'<small>{esc(x.get("lg") or "")}</small></li>')
        out.append(f'<h2>{esc(FORM_H.get(lang, FORM_H["fr"]).format(t=ar_name(team, lang)))}</h2><ul class="m">{lis}</ul>')
    return "".join(out)


# Page /buteurs/ de la compétition (liée depuis chaque fiche match : maillage interne vers les classements de buteurs)
BUT_PAGES = [
    (r"^Ligue des champions$", "uefa.champions"), (r"^Ligue Europa$", "uefa.europa"), (r"^Ligue Conférence$", "uefa.europa.conf"),
    (r"^Premier League$", "eng.1"), (r"^LaLiga$", "esp.1"), (r"^Serie A$", "ita.1"), (r"^Bundesliga$", "ger.1"),
    (r"^Ligue 1$", "fra.1"), (r"^Liga Portugal$", "por.1"), (r"^Eredivisie$", "ned.1"), (r"botola", "mar.1"),
]
BUT_LABEL = {"fr": "Meilleurs buteurs – {lg}", "en": "Top scorers – {lg}", "es": "Máximos goleadores – {lg}",
             "it": "Capocannonieri – {lg}", "nl": "Topscorers – {lg}", "de": "Torschützenliste – {lg}", "ar": "هدافو {lg}"}
H2H_H = {"fr": "Confrontations directes {h} – {a}", "en": "{h} vs {a}: head-to-head", "es": "Enfrentamientos {h} – {a}",
         "it": "Scontri diretti {h} – {a}", "nl": "Onderlinge duels {h} – {a}", "de": "Direkter Vergleich {h} – {a}", "ar": "المواجهات المباشرة {h} – {a}"}
H2H_T = {"fr": "{w} a gagné {n} des {k} dernières confrontations connues, {l} a gagné {m} et {d} se sont terminées par un nul.",
         "en": "{w} won {n} of the last {k} known meetings, {l} won {m} and {d} ended in a draw.",
         "es": "{w} ganó {n} de los últimos {k} duelos conocidos, {l} ganó {m} y {d} acabaron en empate.",
         "it": "{w} ha vinto {n} degli ultimi {k} scontri noti, {l} ne ha vinti {m} e {d} sono finiti in pareggio.",
         "nl": "{w} won {n} van de laatste {k} bekende duels, {l} won er {m} en {d} eindigden in een gelijkspel.",
         "de": "{w} gewann {n} der letzten {k} bekannten Duelle, {l} gewann {m} und {d} endeten unentschieden.",
         "ar": "فاز {w} في {n} من آخر {k} مواجهات معروفة، وفاز {l} في {m}، وانتهت {d} بالتعادل."}


def but_link(lg):
    for rx, slug in BUT_PAGES:
        if re.search(rx, lg or "", re.I) and os.path.exists(os.path.join("buteurs", slug + ".html")):
            return f"/buteurs/{slug}.html"
    return None


def h2h_block(m, lang, today):
    """Confrontations directes déjà jouées entre les deux équipes (registre) : bloc ajouté seulement s'il y en a au moins une."""
    rows = [x for x in FORM_REG.values()
            if x.get("state") == "post" and x["id"] != m["id"] and x["start"] < m["start"]
            and {x["home"], x["away"]} == {m["home"], m["away"]} and x.get("h") is not None and x.get("a") is not None]
    rows = sorted(rows, key=lambda x: x["start"], reverse=True)[:5]
    if not rows:
        return ""
    wins = {m["home"]: 0, m["away"]: 0}
    draws = 0
    lis = ""
    for x in rows:
        if x["h"] == x["a"]:
            draws += 1
        else:
            wins[x["home"] if x["h"] > x["a"] else x["away"]] += 1
        d = datetime.fromisoformat(x["start"].replace("Z", "+00:00")).astimezone(PARIS)
        lis += (f'<li><span><time datetime="{esc(x["start"])}">{d.strftime("%d/%m/%Y")}</time> '
                f'<a href="{match_href(x, lang, today)}">{esc(ar_name(x["home"], lang))} {x["h"]}\u2013{x["a"]} {esc(ar_name(x["away"], lang))}</a></span>'
                f'<small>{esc(x.get("lg") or "")}</small></li>')
    first, second = sorted((m["home"], m["away"]), key=lambda n: -wins[n])
    txt = H2H_T.get(lang, H2H_T["fr"]).format(w=ar_name(first, lang), n=wins[first], k=len(rows), l=ar_name(second, lang), m=wins[second], d=draws)
    h = H2H_H.get(lang, H2H_H["fr"]).format(h=ar_name(m["home"], lang), a=ar_name(m["away"], lang))
    return f'<h2>{esc(h)}</h2>' + (f'<p>{esc(txt)}</p>' if len(rows) > 1 else '') + f'<ul class="m">{lis}</ul>'


# Question supplémentaire de chaque page match (FAQ visible + données structurées) : « compositions » avant le match, « résultat » après.
# Textes factuels (aucun pronostic inventé). Les noms d'onglets sont ceux de match.html.
QA_X = {
    "fr": {"pre": ("Quelle est la composition probable de {h} – {a} ?", "Les compositions officielles sont généralement publiées environ une heure avant le coup d'envoi. Elles s'affichent dans l'onglet « Compos » du suivi en direct de {h} – {a} sur FootLive Pro, avec les titulaires et les remplaçants."),
           "post": ("Quel est le résultat de {h} – {a} ?", "{h} – {a} ({lg}) s'est terminé sur le score de {score}. Les buts, les statistiques et les compositions du match sont dans le suivi du match sur FootLive Pro.")},
    "en": {"pre": ("What is the predicted lineup for {h} vs {a}?", "Official lineups are usually published about an hour before kick-off. They appear in the Lineups tab of the live match view for {h} vs {a} on FootLive Pro, with starters and substitutes."),
           "post": ("What was the result of {h} vs {a}?", "{h} vs {a} ({lg}) finished {score}. Goals, stats and lineups are in the live match view on FootLive Pro.")},
    "es": {"pre": ("¿Cuál es la alineación probable del {h} – {a}?", "Las alineaciones oficiales suelen publicarse una hora antes del inicio. Aparecen en la pestaña «Alineaciones» del seguimiento en directo de {h} – {a} en FootLive Pro, con titulares y suplentes."),
           "post": ("¿Cuál fue el resultado del {h} – {a}?", "{h} – {a} ({lg}) terminó {score}. Los goles, las estadísticas y las alineaciones están en el seguimiento del partido en FootLive Pro.")},
    "it": {"pre": ("Quali sono le formazioni probabili di {h} – {a}?", "Le formazioni ufficiali vengono di solito pubblicate circa un'ora prima del calcio d'inizio. Compaiono nella scheda «Formazioni» della diretta di {h} – {a} su FootLive Pro, con titolari e panchina."),
           "post": ("Com'è finita {h} – {a}?", "{h} – {a} ({lg}) è finita {score}. Gol, statistiche e formazioni sono nella diretta della partita su FootLive Pro.")},
    "nl": {"pre": ("Wat is de verwachte opstelling van {h} – {a}?", "De officiële opstellingen worden meestal ongeveer een uur voor de aftrap bekendgemaakt. Ze staan in het tabblad «Opstellingen» van de live wedstrijdpagina van {h} – {a} op FootLive Pro, met basisspelers en wisselspelers."),
           "post": ("Wat was de uitslag van {h} – {a}?", "{h} – {a} ({lg}) eindigde op {score}. Doelpunten, statistieken en opstellingen staan op de live wedstrijdpagina op FootLive Pro.")},
    "de": {"pre": ("Wie lauten die voraussichtlichen Aufstellungen bei {h} – {a}?", "Die offiziellen Aufstellungen werden meist etwa eine Stunde vor dem Anpfiff veröffentlicht. Sie erscheinen im Tab «Aufstellungen» der Live-Seite zu {h} – {a} auf FootLive Pro, mit Startelf und Bank."),
           "post": ("Wie ist {h} – {a} ausgegangen?", "{h} – {a} ({lg}) endete {score}. Tore, Statistiken und Aufstellungen findest du auf der Live-Seite zum Spiel auf FootLive Pro.")},
    "ar": {"pre": ("ما هي التشكيلة المتوقعة لمباراة {h} – {a}؟", "تُنشر التشكيلات الرسمية عادةً قبل صافرة البداية بنحو ساعة. وتظهر في تبويب «التشكيلات» ضمن المتابعة المباشرة لمباراة {h} – {a} على FootLive Pro، مع الأساسيين والبدلاء."),
           "post": ("ما نتيجة مباراة {h} – {a}؟", "انتهت مباراة {h} – {a} ({lg}) بنتيجة {score}. الأهداف والإحصائيات والتشكيلات في المتابعة المباشرة للمباراة على FootLive Pro.")},
}


def slugify(s):
    s = unicodedata.normalize("NFD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")   # IDENTIQUE à slug() dans update-apercu.mjs


def page_name(m):
    return f"{slugify(m['home'])}-{slugify(m['away'])}-{m['id']}"


# Noms plus courts, utilisés dans le <title> seulement quand le titre complet dépasse 70 caractères
# (Google coupe les titres trop longs). Le H1 et le contenu de la page gardent le nom complet.
SHORT_NAMES = {"Brighton & Hove Albion": "Brighton", "AFC Bournemouth": "Bournemouth", "Wolverhampton Wanderers": "Wolves",
               "Tottenham Hotspur": "Tottenham", "Paris Saint-Germain": "PSG", "West Ham United": "West Ham",
               "Newcastle United": "Newcastle", "Manchester United": "Man United", "Manchester City": "Man City"}


def short_name(n):
    n = str(n)
    if n in SHORT_NAMES:
        return SHORT_NAMES[n]
    n = re.sub(r"^(AFC|FC|CF)\s+", "", n)
    n = re.sub(r"\s+(FC|CF|SC|AFC)$", "", n)
    return n


def dup_map(reg):
    """Deux identifiants pour le même match (mêmes équipes, même jour) : le plus petit est la page principale,
    l'autre pointe vers lui (canonique) et reste hors index, pour ne pas avoir deux pages quasi identiques."""
    seen, dup = {}, {}
    for m in sorted(reg.values(), key=lambda x: (x["start"][:10], str(x["id"]))):
        k = (slugify(m["home"]), slugify(m["away"]), m["start"][:10])
        if k in seen:
            dup[m["id"]] = seen[k]
        else:
            seen[k] = m["id"]
    return dup


def fmt_date(d, t):
    return t["datefmt"].format(wd=t["days"][d.weekday()], d=d.day, ord=t["first_ord"] if d.day == 1 else "",
                               mo=t["months"][d.month - 1], y=d.year)


def hhmm(d):
    return d.strftime("%H:%M")


# Ordre d'affichage des compétitions sur le hub (importance décroissante). Même ordre que TOP dans update-apercu.mjs.
LG_PRIORITY = ["Ligue des champions", "Ligue Europa", "Ligue Conférence", "Premier League", "LaLiga", "Serie A", "Bundesliga",
               "Ligue 1", "Botola Pro", "Liga Portugal", "Eredivisie", "Jupiler Pro League", "Süper Lig", "MLS", "Brasileirão",
               "Liga argentine", "Liga MX", "J1 League", "Championship", "Ligue 2", "LaLiga 2", "Serie B", "2. Bundesliga",
               "FA Cup", "Coupe de la Ligue anglaise", "Coupe du Roi", "Coupe de France", "Coupe d’Allemagne", "Coupe d’Italie",
               "Copa Libertadores", "Copa Sudamericana", "Coupe du monde"]


def lg_rank(lg):
    return LG_PRIORITY.index(lg) if lg in LG_PRIORITY else len(LG_PRIORITY)


def match_order(m):
    """Compétition importante d'abord ; dans une compétition : en direct, puis à venir, puis terminés ; puis par heure."""
    return (lg_rank(m.get("lg") or ""), {"in": 0, "pre": 1, "off": 2, "post": 3}.get(m.get("state"), 1), m["start"])


OTHER_LG = "Football — autres compétitions"


def others_order(m):
    """Autres matchs du jour : compétitions connues d'abord (par importance puis nom), « autres compétitions » en dernier ; en direct, à venir, terminés ; puis heure."""
    lg = m.get("lg") or OTHER_LG
    return (lg == OTHER_LG, lg.startswith("Football · "), lg_rank(lg), lg, str(m.get("lid") or ""), {"in": 0, "pre": 1, "off": 2, "post": 3}.get(m.get("state"), 1), m["start"])


def comp_page(lg):
    for rx, p in COMP_PAGES:
        if re.search(rx, lg or "", re.I):
            return p
    return None


LG_AR_EXTRA = {"Süper Lig": "الدوري التركي", "Liga MX": "الدوري المكسيكي", "J1 League": "الدوري الياباني", "Championship": "دوري البطولة الإنجليزية", "2. Bundesliga": "الدوري الألماني الدرجة الثانية", "FA Cup": "كأس الاتحاد الإنجليزي"}


def lg_name(lg, t):
    if lg and lg.startswith("Football · "):          # compétition sans nom connu : « Football · pays », pays traduit
        return country_lg(lg, next((l for l in LANG_ORDER if T[l] is t), "fr"))
    pre, sep, comp = (lg or "").partition(" · ")
    if sep and pre.lower() in COUNTRY_ISO:          # « South Africa · Premier League » : pays traduit
        full = country_lg("Football · " + pre, next((l for l in LANG_ORDER if T[l] is t), "fr"))
        return full.partition(" · ")[2] + " · " + comp
    if t is T["ar"] and lg in LG_AR_EXTRA:
        return LG_AR_EXTRA[lg]
    return t["lg"].get(lg, lg)


CLUBS = set()
if os.path.isdir("clubs"):
    CLUBS = {f[:-5] for f in os.listdir("clubs") if f.endswith(".html") and f != "index.html"}
CLUB_ALIAS = {"paris-saint-germain": "psg", "marseille": "olympique-de-marseille", "lyon": "olympique-lyonnais",
              "monaco": "as-monaco", "lille": "losc-lille", "nice": "ogc-nice", "barcelona": "fc-barcelone",
              "bayern-munich": "bayern-munich", "inter": "inter-milan", "ac-milan": "ac-milan",
              "atletico-madrid": "atletico-madrid", "sevilla": "seville-fc", "porto": "fc-porto",
              "sporting-cp": "sporting-cp", "wydad-ac": "wydad-casablanca", "raja-casablanca": "raja-casablanca"}


def club_link(name):
    s = slugify(name)
    s = CLUB_ALIAS.get(s, s)
    return f"/clubs/{s}.html" if s in CLUBS else None


def load_registry():
    try:
        return json.load(open(REG, encoding="utf-8"))
    except Exception:
        return {}


def paris_day(m):
    return datetime.fromisoformat(m["start"].replace("Z", "+00:00")).astimezone(PARIS).date()


def in_window(m, today):
    """Les versions traduites d'un match n'existent que près d'aujourd'hui (poids du dépôt)."""
    d = (paris_day(m) - datetime.fromisoformat(today).date()).days
    if m.get("mn") and not comp_page(m.get("lg")):   # « autres matchs du jour » de petites compétitions : page française seulement
        return False
    if LANG_WINDOW[0] <= d <= LANG_WINDOW[1]:
        return True
    return bool(comp_page(m.get("lg"))) and BIG_LANG_WINDOW[0] <= d <= BIG_LANG_WINDOW[1]


def status_label(m, t):
    return t.get({"pre": "s_pre", "in": "s_in", "post": "s_post", "off": "s_off"}.get(m["state"], "s_pre"))


def sib_small(s, t):
    """Texte à droite d'une ligne « Autres matchs » : statut, avec le score si le match a commencé."""
    sc = f'<bdi dir="ltr">{s["h"]}–{s["a"]}</bdi>' if s.get("state") in ("in", "post") and s.get("h") is not None and s.get("a") is not None else ""
    lab = status_label(s, t)
    if s.get("state") == "in":
        return f'{lab} · {sc}' if sc else lab
    if s.get("state") == "post":
        return f'{sc} · {lab}' if sc else lab
    return lab


def score_txt(m):
    if m["state"] in ("pre", "off") or m.get("h") is None or m.get("a") is None:
        return "–"
    return f'<span>{m["h"]}</span><span class="sep">–</span><span>{m["a"]}</span>'


# ───────────────────────── Habillage : identique à l'accueil ─────────────────────────
# En-tête, logo, drapeaux et barre d'onglets viennent de /site-shell.css + index.html (rien n'est recopié à la main : si le logo
# ou les onglets de l'accueil changent, relancer ce script suffit). Ici : le CSS propre au contenu des pages.
CSS = """:root{--bg:#070b16;--card:#111a2b;--bd:#1f2c47;--tx:#e8edf7;--mu:#93a1bd;--ac:#22c55e;--rd:#ef4444}
main{line-height:1.6}
a{color:var(--ac);text-decoration:none}a:hover{text-decoration:underline}
.c{max-width:860px;margin:0 auto;padding:0 16px}
h1{font-size:1.5rem;line-height:1.25;margin:1.2rem 0 .4rem}h2{font-size:1.1rem;margin:1.6rem 0 .6rem}h3{font-size:.95rem;margin:1rem 0 .2rem}
p{margin:.4rem 0;color:var(--mu)}.crumbs{font-size:.8rem;color:var(--mu);margin-top:1rem}
.hero{background:linear-gradient(135deg,#0f2a1d,#11202f);border:1px solid rgba(34,197,94,.4);border-radius:16px;padding:18px 16px;margin:12px 0;text-align:center}
.hero .lg{color:var(--mu);font-size:.8rem}.hero .row{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:12px;align-items:center;margin:10px 0}
.hero .t{font-weight:800;font-size:1.05rem;overflow-wrap:break-word;word-break:normal;hyphens:none;min-width:0}.hero .sc{display:flex;align-items:center;justify-content:center;gap:.55em;padding:0 6px;font-size:2rem;font-weight:800;font-variant-numeric:tabular-nums;direction:ltr;white-space:nowrap}.hero .sc .sep{opacity:.55;font-weight:600;margin:0;padding:0;border:0;font-size:inherit;color:inherit;line-height:inherit}@media(max-width:420px){.hero{padding:16px 10px}.hero .row{gap:6px}.hero .t{font-size:.92rem}.hero .sc{font-size:1.8rem;gap:.4em;padding:0 2px}}
.hero .st{font-weight:800;font-size:.8rem;color:var(--ac);text-transform:uppercase;letter-spacing:.5px}.hero .st.live{color:var(--rd)}html[dir=rtl] .hero .row{direction:ltr}html[dir=rtl] .hero .t{direction:rtl;unicode-bidi:plaintext}
.cta{display:inline-block;background:var(--ac);color:#04210f;font-weight:800;padding:10px 16px;border-radius:12px;margin:8px 6px 0 0}.cta:hover{text-decoration:none;filter:brightness(1.1)}
.cta.alt{background:transparent;color:var(--ac);border:1px solid var(--ac)}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--bd);border-radius:12px;overflow:hidden;font-size:.92rem}
th,td{padding:9px 12px;text-align:start;border-bottom:1px solid var(--bd)}th{color:var(--mu);font-size:.75rem;text-transform:uppercase}
.m{list-style:none;padding:0;margin:0}.m li{display:flex;justify-content:space-between;gap:10px;background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:10px 12px;margin:6px 0}
.m time{color:var(--ac);font-weight:700;margin-inline-end:8px}.m small{color:var(--mu);text-align:end}.m li.lv small{color:var(--rd);font-weight:700}
.mm{list-style:none;padding:0;margin:0}.mm li{background:var(--card);border:1px solid var(--bd);border-radius:12px;margin:6px 0}.mm li.lv{border-color:var(--ac);box-shadow:inset 3px 0 0 var(--ac)}
.mm a.mc{display:grid;grid-template-columns:56px minmax(0,1fr) auto;column-gap:12px;row-gap:6px;align-items:center;padding:10px 12px;color:var(--tx);text-decoration:none}.mm a.mc:hover{text-decoration:none;background:rgba(255,255,255,.03);border-radius:12px}
.mm .mt{grid-column:1;grid-row:1/3;text-align:center;line-height:1.25}.mm .mt time{display:block;color:var(--ac);font-weight:800;font-size:.95rem}.mm .mt small{display:block;color:var(--mu);font-size:.7rem}
.mm li[data-st="post"] .mt time{color:#fff}
.mm .mt .bd{display:inline-block;background:var(--rd);color:#fff;font-weight:800;font-size:.62rem;padding:1px 5px;border-radius:4px;letter-spacing:.3px;margin-top:2px;white-space:nowrap}
.mm .th,.mm .ta{display:flex;align-items:center;gap:8px;min-width:0;font-weight:600;font-size:.95rem}.mm .th{grid-column:2;grid-row:1}.mm .ta{grid-column:2;grid-row:2}
.mm .th i,.mm .ta i{flex:none;width:20px;height:20px;border-radius:50%;background:#26324d;color:var(--mu);font-style:normal;font-size:.65rem;font-weight:800;display:flex;align-items:center;justify-content:center}
.mm .th b,.mm .ta b{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.mm .sh,.mm .sa{grid-column:3;text-align:center;min-width:18px;font-weight:800;font-size:.95rem;font-variant-numeric:tabular-nums;direction:ltr}.mm .sh{grid-row:1}.mm .sa{grid-row:2}.mm .sd{display:none}
.mm .sh.w,.mm .sa.w{color:var(--ac)}.mm a:has(.w) .sh:not(.w),.mm a:has(.w) .sa:not(.w){color:var(--mu)}.mm li.pre .sh,.mm li.pre .sa{color:var(--mu);font-weight:400}
@media(min-width:700px){.mm a.mc{grid-template-columns:124px minmax(0,1fr) 30px 14px 30px minmax(0,1fr);column-gap:10px;row-gap:0;padding:12px 16px}
.mm .mt{grid-row:1;display:flex;align-items:center;justify-content:center;gap:8px;text-align:start}.mm .mt time,.mm .mt small{display:inline;font-size:.9rem}.mm .mt small{font-size:.72rem}.mm .mt .bd{margin-top:0}
.mm .th{grid-column:2;grid-row:1;flex-direction:row-reverse;justify-content:flex-start;text-align:end}.mm .th b{text-align:end}
.mm .sh{grid-column:3;grid-row:1}.mm .sd{display:block;grid-column:4;grid-row:1;text-align:center;color:var(--mu);font-weight:800}.mm .sa{grid-column:5;grid-row:1}
.mm .ta{grid-column:6;grid-row:1}}
.mm .th i.lg,.mm .ta i.lg{background:none;border-radius:0}.mm i.lg img{display:block;width:20px;height:20px;object-fit:contain}
.hero .lg img{height:16px;width:auto;max-width:22px;vertical-align:-4px;margin-inline-end:6px;object-fit:contain}.hero .t img{display:block;width:44px;height:44px;object-fit:contain;margin:0 auto 6px}
.lvd{display:inline-flex;align-items:center;gap:5px;color:#ef4444;font-size:.5em;font-weight:800;letter-spacing:.4px;vertical-align:.25em;margin-inline-end:.7em}.lvd[hidden]{display:none}
.lvd::before{content:"";width:10px;height:10px;border-radius:50%;background:#ef4444;animation:lvb 1s infinite}@keyframes lvb{50%{opacity:.15}}@media(prefers-reduced-motion:reduce){.lvd::before{animation:none}}
.sep{margin:2rem 0 .2rem;padding-top:.9rem;border-top:1px solid var(--bd);font-size:.85rem;color:var(--mu)}.sep b{color:var(--tx);font-size:1rem}
.dtabs{display:flex;gap:8px;overflow-x:auto;margin:12px 0 4px;padding-bottom:4px;scrollbar-width:none}.dtabs::-webkit-scrollbar,.fbar::-webkit-scrollbar{display:none}
.dtabs button{flex:none;display:flex;flex-direction:column;align-items:center;gap:1px;min-width:78px;background:var(--card);border:1px solid var(--bd);color:var(--tx);border-radius:12px;padding:7px 12px;font:inherit;font-weight:700;font-size:.85rem;cursor:pointer}
.dtabs button small{color:var(--mu);font-weight:500;font-size:.68rem}.dtabs button[aria-selected=true]{border-color:var(--ac);box-shadow:inset 0 -3px 0 var(--ac)}
.fbar{display:flex;gap:8px;overflow-x:auto;margin:8px 0 6px;scrollbar-width:none}.fbar button{flex:none;background:var(--card);border:1px solid var(--bd);color:var(--tx);border-radius:999px;padding:6px 14px;font:inherit;font-weight:700;font-size:.82rem;cursor:pointer}
.fbar button[aria-pressed=true]{background:var(--ac);border-color:var(--ac);color:#04130a}
.dtabs[hidden],.fbar[hidden],#fvs[hidden],.none[hidden],.sep[hidden],.day[hidden],h2[hidden],.mm li[hidden]{display:none!important}
.hubjs .dh{display:none}.none{color:var(--mu);text-align:center;padding:1.5rem 0}
.fvb{flex:none;width:26px;height:26px;display:inline-flex;align-items:center;justify-content:center;color:var(--mu);font-size:1.05rem;line-height:1;cursor:pointer;border-radius:50%;margin-inline-start:auto;-webkit-tap-highlight-color:transparent;user-select:none}.fvb.on{color:#fbbf24}
@keyframes glf{0%,55%{background:rgba(34,197,94,.4)}100%{background:transparent}}.gl{animation:glf 1.5s ease-out;border-radius:6px}
@media(prefers-reduced-motion:reduce){.gl{animation:none}}
h2.lgh{min-height:26px}
h2.lgh{display:flex;align-items:center;gap:8px}h2.lgh img{flex:none;display:block;height:22px;width:auto;max-width:30px;object-fit:contain}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.chips a{border:1px solid var(--bd);background:var(--card);color:var(--tx);font-weight:700;font-size:.82rem;padding:7px 12px;border-radius:999px}
.cb-seo{margin:2rem 0 1rem;padding:1rem 4px 0;color:var(--mu);font-size:.85rem;line-height:1.7;border-top:1px solid var(--bd)}
.cb-seo h2{font-size:1rem;font-weight:700;color:var(--tx);margin:0 0 .5rem}.cb-seo h3{font-size:.9rem;font-weight:600;color:var(--tx);margin:.9rem 0 .2rem}
.cb-seo p{margin:.2rem 0}
footer{border-top:1px solid var(--bd);margin-top:2.5rem;padding:1rem 0 2rem;color:var(--mu);font-size:.82rem;text-align:center}footer a{color:var(--mu);margin:0 7px}
.lang-links{display:flex;flex-wrap:wrap;gap:6px 14px;justify-content:center;margin:0 0 .8rem}.lang-links a{margin:0}.lang-links a[aria-current]{color:var(--ac);font-weight:700}
.legal-links{margin:0 0 .6rem}
html[dir=rtl] body{text-align:right}
html.emb header,html.emb footer,html.emb #tabbar,html.emb .more-sheet{display:none!important}html.emb body{padding-bottom:0!important}"""

FONT_AR = ('<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
           '<style id="font-ar">html[lang=ar] body,html[lang=ar] button,html[lang=ar] input{font-family:\'Cairo\',\'Inter\',sans-serif}</style>\n')

HEAD = """<!DOCTYPE html>
<html lang="{lang}" dir="{dir}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="theme-color" content="#070b16">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
{alts}
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png?v=2">
<link rel="icon" href="/favicon.ico?v=2">
<link rel="apple-touch-icon" href="/favicon-192x192.png?v=2">
<link rel="manifest" href="/manifest.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="FootLive Pro">
<meta property="og:locale" content="{locale}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{site}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{site}/og-image.png">
{ld}
<link rel="dns-prefetch" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=optional" rel="preload" as="style" onload="this.onload=null;if(matchMedia('(min-width:700px)').matches)this.rel='stylesheet'">
<noscript><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=optional" rel="stylesheet"></noscript>
<link rel="stylesheet" href="/site-shell.css?v=6">
<script>try{{if(self!==top)document.documentElement.classList.add('emb');parent.postMessage({{fl_url:location.pathname+location.search}},location.origin)}}catch(e){{document.documentElement.classList.add('emb')}}</script>
{fontar}<style>{css}</style></head><body>
{flags}
{header}
"""

GOAL_ICON = ('<svg class="gt-ic" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" '
             'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 5a2 2 0 1 1 4 0a7 7 0 0 1 4 6v3a4 4 0 0 0 2 3h-16a4 4 0 0 0 2-3v-3a7 7 0 0 1 4-6"/>'
             '<path d="M9 17v1a3 3 0 0 0 6 0v-1"/></svg>')
CHEVRON = ('<svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5L6 8l3.5-3.5" fill="none" stroke="currentColor" '
           'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

# Menu du bas mobile (« Plus »), bouton « Buts » (même réglage fl_goal_alerts que l'accueil) et menu de langue.
SHELL_JS = """<script>
(function(){var bar=document.getElementById('tabbar');if(!bar)return;var box=bar.querySelector('.container');if(!box)return;
var C=__CFG__;
function fit(){bar.removeAttribute('data-tight');if(window.innerWidth<701)return;if(box.scrollWidth>box.clientWidth+1)bar.setAttribute('data-tight','1')}
fit();addEventListener('resize',fit);addEventListener('load',function(){fit();setTimeout(fit,700)});
if(box.querySelector('.more-btn'))return;
var SHORT=C.short;
box.querySelectorAll('a[data-go]').forEach(function(a){if(SHORT[a.dataset.go])a.setAttribute('data-short',SHORT[a.dataset.go])});
var btn=document.createElement('button');btn.type='button';btn.className='more-btn';btn.setAttribute('data-short',C.more);btn.setAttribute('aria-label',C.moreAria);btn.setAttribute('aria-haspopup','true');btn.setAttribute('aria-expanded','false');
btn.innerHTML='<span><svg class="svgi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="5" cy="12" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="19" cy="12" r="1.2"/></svg></span>';
box.appendChild(btn);
var sheet=document.createElement('div');sheet.className='more-sheet';sheet.hidden=true;sheet.innerHTML='<div class="more-bd"></div><div class="more-panel" role="menu"></div>';
var panel=sheet.querySelector('.more-panel');
['table','clubs','buteurs','news','women'].forEach(function(k){var o=box.querySelector('a[data-go="'+k+'"]');if(!o)return;var c=o.cloneNode(true);c.classList.remove('on');c.removeAttribute('aria-current');c.setAttribute('role','menuitem');panel.appendChild(c)});
var sl=box.querySelector('a[data-sel]');if(sl){var cs=sl.cloneNode(true);cs.setAttribute('role','menuitem');panel.appendChild(cs)}
bar.appendChild(sheet);
function set(o){sheet.hidden=!o;btn.setAttribute('aria-expanded',o?'true':'false')}
btn.addEventListener('click',function(e){e.stopPropagation();set(sheet.hidden)});
sheet.addEventListener('click',function(e){if(e.target.closest('a')||e.target.closest('.more-bd'))set(false)});
document.addEventListener('keydown',function(e){if(e.key==='Escape')set(false)});
addEventListener('resize',function(){if(innerWidth>700)set(false)});
})();
(function(){var C=__CFG__;
var g=document.getElementById('goal-toggle');
function on(){try{return localStorage.getItem('fl_goal_alerts')!=='false'}catch(e){return true}}
function paint(){if(!g)return;var o=on();g.classList.toggle('off',!o);g.setAttribute('aria-pressed',String(o));g.setAttribute('aria-label',o?C.goalOn:C.goalOff);g.title=o?C.goalOnT:C.goalOffT}
if(g){paint();g.addEventListener('click',function(){var o=!on();try{localStorage.setItem('fl_goal_alerts',JSON.stringify(o))}catch(e){}paint();
if(o&&'Notification' in window&&Notification.permission==='default'){try{Notification.requestPermission()}catch(e){}}});
addEventListener('storage',function(e){if(e.key==='fl_goal_alerts')paint()})}
var b=document.getElementById('lang-btn'),m=document.getElementById('lang-menu');if(!b||!m)return;
function c(){m.hidden=true;b.setAttribute('aria-expanded','false')}
b.addEventListener('click',function(e){e.stopPropagation();var o=m.hidden;m.hidden=!o;b.setAttribute('aria-expanded',o?'true':'false')});
document.addEventListener('click',function(e){if(!m.contains(e.target))c()});document.addEventListener('keydown',function(e){if(e.key==='Escape')c()});
})();
</script>
"""

# --- Éléments de l'accueil : logo, symboles de drapeaux, onglets (lus dans index.html pour rester IDENTIQUES) ---
_SHELL = {}
NAV_RE = re.compile(r'<nav id="tabbar".*?</div></nav>', re.S)
ROOT_PAGES = {"tv": "/programme-tv.html", "radio": "/radio.html", "table": "/classements.html", "news": "/actualites.html",
              "women": "/football-feminin.html"}


def _i18n_dict():
    """Dictionnaire de i18n.js (libellés des onglets par langue)."""
    try:
        t = open("i18n.js", encoding="utf-8").read()
        return json.loads(re.match(r'.*?var D=(\{.*?\});\nvar L=', t, re.S).group(1))
    except Exception:
        return {}


def shell_parts():
    """(logo, symboles de drapeaux, [(clé, html)] des onglets) lus dans index.html."""
    if _SHELL:
        return _SHELL["mark"], _SHELL["flags"], _SHELL["tabs"]
    try:
        t = open("index.html", encoding="utf-8").read()
    except OSError:
        t = ""
    m = re.search(r'<span class="brand-mark">.*?</span>', t, re.S)
    mark = m.group(0) if m else '<span class="brand-mark">⚽</span>'
    fl = re.search(r'<svg width="0" height="0"[^>]*>.*?</defs></svg>', t, re.S)
    flags = fl.group(0) if fl else ""
    nav = NAV_RE.search(t)
    anchors = re.findall(r'<a [^>]*>.*?</a>', nav.group(0), re.S) if nav else []
    tabs = []
    for a in anchors:
        a = re.sub(r'\s+class="on"', "", a)
        a = re.sub(r'\s+aria-current="page"', "", a)
        k = re.search(r'data-go="([^"]+)"', a)
        key = k.group(1) if k else ("mj" if "data-mj" in a else "sel" if "data-sel" in a else "x")
        tabs.append((key, a))
    if not tabs:   # index.html introuvable : barre minimale
        tabs = [("scores", '<a href="/" data-go="scores"><span></span>Scores</a>'),
                ("mj", '<a href="/matchs-du-jour.html" data-mj data-short="Matchs"><span></span>Matchs du jour</a>'),
                ("tv", '<a href="/programme-tv.html" data-go="tv"><span></span>Programme TV</a>'),
                ("radio", '<a href="/radio.html" data-go="radio"><span></span>Radio</a>')]
    _SHELL.update(mark=mark, flags=flags, tabs=tabs)
    return mark, flags, tabs


def _sel_label(lang):
    """Libellé de l'onglet Sélections de la langue (déjà traduit dans <langue>/index.html)."""
    try:
        t = open(("" if lang == "fr" else lang + "/") + "index.html", encoding="utf-8").read()
        a = re.search(r'<a [^>]*data-sel[^>]*>.*?</a>', NAV_RE.search(t).group(0), re.S).group(0)
        return re.sub(r'<[^>]+>', '', re.sub(r'<span>.*?</span>', '', a, flags=re.S)).strip()
    except Exception:
        return None


_LBL = {}
def _lang_labels(lang):
    """{clé d'onglet: libellé} lu dans la barre de <langue>/index.html (déjà traduite) : source de vérité des libellés."""
    if lang in _LBL:
        return _LBL[lang]
    out = {}
    try:
        t = open(("" if lang == "fr" else lang + "/") + "index.html", encoding="utf-8").read()
        for a in re.findall(r'<a [^>]*>.*?</a>', NAV_RE.search(t).group(0), re.S):
            k = re.search(r'data-go="([^"]+)"', a)
            key = k.group(1) if k else ("mj" if "data-mj" in a else "sel" if "data-sel" in a else "x")
            out[key] = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<span>.*?</span>', '', a, flags=re.S))).strip()
    except Exception:
        pass
    _LBL[lang] = out
    return out


def nav_html(lang, active="mj"):
    """Barre d'onglets de l'accueil, dans la langue de la page ; « Matchs du jour » est actif sur le hub et sur les pages match."""
    t, p, D = T[lang], prefix(lang), _i18n_dict().get(lang, {})
    LB = _lang_labels(lang)
    out = []
    for key, a in shell_parts()[2]:
        label = re.search(r'</span>([^<]*)</a>', a)
        label = label.group(1).strip() if label else ""
        if key == "scores": href, new = p + "/", LB.get(key) or D.get(label, label)
        elif key == "mj": href, new = p + "/matchs-du-jour.html", t["mj"]
        elif key == "clubs": href, new = p + "/#clubs", LB.get(key) or D.get(label, label)
        elif key == "buteurs": href, new = p + "/#buteurs", LB.get(key) or D.get(label, label)
        elif key == "sel": href, new = p + "/selections.html", _sel_label(lang) or label
        else: href, new = (p if key in ("tv", "radio", "table", "news", "women") else "") + ROOT_PAGES.get(key, "/"), LB.get(key) or D.get(label, label)   # Radio, Classements, Programme TV : pages traduites (/en/radio.html…)
        a = re.sub(r'href="[^"]*"', 'href="%s"' % href, a, count=1)
        a = re.sub(r'(</span>)[^<]*(</a>)', lambda m: m.group(1) + esc(new) + m.group(2), a, count=1)
        if key == "mj":
            a = re.sub(r'data-short="[^"]*"', 'data-short="%s"' % esc(t["mj_short"]), a)
            if active == "mj":
                a = a.replace("<a ", '<a class="on" aria-current="page" ', 1)
        out.append(a)
    return '<nav id="tabbar" aria-label="%s"><div class="container">%s</div></nav>' % (esc(t["nav_aria"]), "".join(out))


def header_html(lang, alt_urls):
    """En-tête de l'accueil : logo, bouton Buts, bouton de langue (menu vers la même page dans chaque langue), onglets."""
    t, p = T[lang], prefix(lang)
    items = "".join(
        '<a role="menuitem" href="%s" hreflang="%s" lang="%s"%s><svg class="fl" aria-hidden="true"><use href="#f-%s"/></svg>%s</a>'
        % (alt_urls[l], l, l, ' aria-current="true"' if l == lang else "", l, LANG_NAMES[l]) for l in LANG_ORDER)
    goal = ('<button type="button" id="goal-toggle" class="goal-toggle" aria-pressed="true" aria-label="%s" title="%s">%s'
            '<span class="gt-t">%s</span><span class="gt-sw" aria-hidden="true"><i></i></span></button>'
            % (esc(t["goal_on"]), esc(t["goal_on_t"]), GOAL_ICON, esc(t["goal"])))
    langbtn = ('<div class="lang-wrap" id="lang-wrap"><button type="button" class="lang-btn" id="lang-btn" aria-haspopup="true" aria-expanded="false" '
               'aria-label="%s"><svg class="fl" aria-hidden="true"><use href="#f-%s"/></svg><span>%s</span>%s</button>'
               '<div class="lang-menu" id="lang-menu" role="menu" hidden>%s</div></div>'
               % (esc(t["lang_aria"]), lang, lang.upper(), CHEVRON, items))
    return ('<header>\n<div class="container header-content"><a class="brand" href="%s/" aria-label="%s">%s<b>FootLive <span>Pro</span></b></a>'
            '<div class="hdr-capsule"><div class="header-actions">%s</div>%s</div></div>\n%s\n</header>\n'
            % (p, esc(t["brand_aria"]), shell_parts()[0], goal, langbtn, nav_html(lang)))


def footer_html(lang, alt_urls):
    t = T[lang]
    langs = "".join('<a href="%s" hreflang="%s" lang="%s"%s>%s</a>' % (alt_urls[l], l, l, ' aria-current="true"' if l == lang else "", LANG_NAMES[l])
                    for l in LANG_ORDER)
    legal = "".join('<a href="/%s">%s</a>' % (h, esc(n)) for h, n in t["legal"])
    cfg = json.dumps({"short": {"scores": t["short"]["scores"], "table": t["short"]["table"], "tv": t["short"]["tv"], "radio": t["short"]["radio"]},
                      "more": t["more"], "moreAria": t["more_aria"], "goalOn": t["goal_on"], "goalOff": t["goal_off"],
                      "goalOnT": t["goal_on_t"], "goalOffT": t["goal_off_t"]}, ensure_ascii=False)
    return ('<footer><div class="c"><nav class="lang-links" aria-label="%s">%s</nav><nav class="legal-links" aria-label="%s">%s</nav>'
            '<p>%s</p></div></footer>\n' % (esc(t["footer_lang_aria"]), langs, esc(t["footer_legal_aria"]), legal, esc(t["footer_copy"]))
            + SHELL_JS.replace("__CFG__", cfg) + '\n<script src="/radio-lite.js" async></script>\n')


def alternates(lang_urls):
    """<link rel=alternate hreflang> : uniquement les langues où la page existe vraiment ; x-default = français."""
    out = "".join('<link rel="alternate" hreflang="%s" href="%s">\n' % (l, u) for l, u in lang_urls.items())
    return out + '<link rel="alternate" hreflang="x-default" href="%s">' % lang_urls["fr"]


def head(lang, title, desc, url, ld, lang_urls, alt_urls):
    return HEAD.format(lang=lang, dir=T[lang]["dir"], title=esc(title), desc=esc(desc), url=url, site=SITE, css=CSS, ld=ld,
                       locale=LOCALES[lang], fontar=FONT_AR + '<script src="/teams-ar.js?v=5" defer></script>' if lang == "ar" else "", alts=alternates(lang_urls), flags=shell_parts()[1],
                       header=header_html(lang, alt_urls))


def ld_script(objs):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": objs},
                                                              ensure_ascii=False).replace("<", "\\u003c") + "</script>"


def seo_block(h2, blocks, aria, **kw):
    """Texte SEO affiché en bas de page : un titre, un paragraphe d'introduction puis des questions/réponses."""
    out = '<section class="cb-seo" aria-label="%s"><h2>%s</h2>' % (esc(aria.format(**kw)), esc(h2.format(**kw)))
    for q, a in blocks:
        if q:
            out += "<h3>%s</h3>" % esc(q.format(**kw))
        out += "<p>%s</p>" % esc(a.format(**kw))
    return out + "</section>"


def urls_for_match(m, today):
    """(url par langue pour hreflang, lien du sélecteur de langue). Hors fenêtre : seul le français existe."""
    name = page_name(m)
    ok = lambda l: l == "fr" or in_window(m, today)
    lang_urls = {l: f"{SITE}{prefix(l)}/{DIR}/{name}.html" for l in LANG_ORDER if ok(l)}
    alt = {l: (f"{prefix(l)}/{DIR}/{name}.html" if ok(l) else f"{prefix(l)}/matchs-du-jour.html") for l in LANG_ORDER}
    return lang_urls, alt


def match_href(m, lang, today):
    """Lien vers la page d'un match dans la langue voulue (français si la version traduite n'existe pas)."""
    l = lang if (lang == "fr" or in_window(m, today)) else "fr"
    return f"{prefix(l)}/{DIR}/{page_name(m)}.html"


def build_match(m, siblings, lang, today):
    t = T[lang]
    start = datetime.fromisoformat(m["start"].replace("Z", "+00:00"))
    p = start.astimezone(PARIS)
    name = page_name(m)
    pre = prefix(lang)
    url = f"{SITE}{pre}/{DIR}/{name}.html"
    home, away = ar_name(m["home"], lang), ar_name(m["away"], lang)   # noms affichés (arabe sur /ar/) ; les liens et slugs gardent le nom d'origine
    lgfr = m.get("lg") or "Football"
    lg = lg_name(lgfr, t)
    date, tm = fmt_date(p, t), hhmm(p)
    kw = dict(h=home, a=away, lg=lg, date=date, time=tm, tz=t["tzname"], at=t["at"])
    title = t["m_t1"].format(**kw)
    if len(title) > 70:
        title = t["m_t2"].format(**kw)
    if len(title) > 70:   # noms longs : noms courts dans le titre seulement
        ks = dict(kw, h=short_name(home), a=short_name(away))
        title = t["m_t1"].format(**ks)
        if len(title) > 70:
            title = t["m_t2"].format(**ks)
    desc = t["m_desc"].format(**kw)[:158]
    if m.get("state") == "post" and m.get("h") is not None and m.get("a") is not None:
        # match terminé : le titre vise « résultat X Y » et contient le score final
        kw3 = dict(kw, score=f"{m['h']}–{m['a']}")
        title = t["m_t3"].format(**kw3)
        if len(title) > 70:
            title = t["m_t3"].format(**dict(kw3, h=short_name(home), a=short_name(away)))
        desc = t["m_d3"].format(**kw3)[:158]
    cp = comp_page(lgfr)
    hl, al = club_link(m["home"]), club_link(m["away"])
    live_q = f"/match.html?id={m['id']}&amp;lang={lang}&amp;lg={quote(lg)}"
    lang_urls, alt_urls = urls_for_match(m, today)
    sep = "، " if lang == "ar" else ", "
    zones = sep.join(t["zone_fmt"].format(t=hhmm(start.astimezone(ZoneInfo(z))), c=n) for n, z in list(zip(t["zones"], ZONES))[1:4])

    event = {"@type": "SportsEvent", "name": f"{home} – {away}", "sport": "Football", "startDate": m["start"],
             "endDate": (start + timedelta(hours=2)).isoformat().replace("+00:00", "Z"),
             "eventStatus": "https://schema.org/EventPostponed" if m["state"] == "off" else "https://schema.org/EventScheduled",
             "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
             "location": {"@type": "Place", "name": m.get("venue") or lg, "address": m.get("place") or "—"},
             "organizer": {"@type": "Organization", "name": lg, "url": f"{SITE}{pre}/{cp}.html" if cp else SITE + (pre or "") + "/"},
             "image": [SITE + "/og-image.png"],
             "homeTeam": {"@type": "SportsTeam", "name": home}, "awayTeam": {"@type": "SportsTeam", "name": away},
             "url": url}
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": t["home"], "item": SITE + (pre or "") + "/"},
        {"@type": "ListItem", "position": 2, "name": t["mj"], "item": f"{SITE}{pre}/matchs-du-jour.html"},
        {"@type": "ListItem", "position": 3, "name": f"{home} – {away}", "item": url}]}
    stadium = t["a3_venue"].format(v=m["venue"], p=(f" ({m['place']})" if m.get("place") else "")) if m.get("venue") else ""
    faq = [(t["q1"].format(**kw), t["a1"].format(zones=zones, **kw)),
           (t["q2"].format(**kw), t["a2"]),
           (t["q3"].format(**kw), t["a3"].format(**kw) + stadium)]
    xqa = QA_X.get(lang, QA_X["fr"]).get("post" if (m["state"] == "post" and m.get("h") is not None and m.get("a") is not None) else "pre" if m["state"] == "pre" else "")
    score_f = f"{m['h']}–{m['a']}" if m.get("h") is not None and m.get("a") is not None else ""
    if xqa:   # question ajoutée selon l'état du match : compositions avant le coup d'envoi, résultat après
        faq.append((xqa[0].format(score=score_f, **kw), xqa[1].format(score=score_f, **kw)))
    faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}

    rows ="".join(f"<tr><td>{esc(n)}</td><td dir=\"ltr\">{hhmm(start.astimezone(ZoneInfo(z)))}</td></tr>" for n, z in zip(t["zones"], ZONES))
    chips = []
    px_seo = pre  # pages clubs / buteurs : traduites dans les 7 langues (scripts/seo_i18n.py)
    if cp: chips.append(f'<a href="{pre}/{cp}.html">{esc(t["c_comp"].format(lg=lg))}</a>')
    bl = but_link(lgfr)
    if bl: chips.append(f'<a href="{px_seo}{bl}">{esc(BUT_LABEL.get(lang, BUT_LABEL["fr"]).format(lg=lg))}</a>')
    if hl: chips.append(f'<a href="{px_seo}{hl}">{esc(t["c_club"].format(c=ar_name(home, lang)))}</a>')
    if al: chips.append(f'<a href="{px_seo}{al}">{esc(t["c_club"].format(c=ar_name(away, lang)))}</a>')
    chips += [f'<a href="{pre}/programme-tv.html">{esc(t["c_tv"])}</a>', f'<a href="{pre}/radio.html">{esc(t["c_radio"])}</a>',
              f'<a href="{pre}/classements.html">{esc(t["c_table"])}</a>', f'<a href="{pre}/matchs-du-jour.html">{esc(t["c_all"])}</a>']
    sib = "".join(
        f'<li data-id="{esc(s["id"])}" data-iso="{esc(s["start"])}" data-st="{esc(s["state"])}"{" class=\"lv\"" if s["state"] == "in" else ""}>'
        f'<span><time datetime="{esc(s["start"])}">{hhmm(datetime.fromisoformat(s["start"].replace("Z", "+00:00")).astimezone(PARIS))}</time>'
        f'<a href="{match_href(s, lang, today)}">{esc(ar_name(s["home"], lang))} – {esc(ar_name(s["away"], lang))}</a></span><small>{sib_small(s, t)}</small></li>'
        for s in siblings[:8])
    venue = ("<p>" + esc(t["venue"].format(v=m["venue"] + (f", {m['place']}" if m.get("place") else ""))) + "</p>") if m.get("venue") else ""
    stc = "st live" if m["state"] == "in" else "st"
    crumb_sep = "‹" if t["dir"] == "rtl" else "›"
    iso = (lambda x: x if re.search("[\u0600-\u06FF]", x) else "\u2066" + x + "\u2069") if t["dir"] == "rtl" else (lambda x: x)   # noms d'équipes latins dans un texte arabe
    kwb = {**kw, "h": iso(home), "a": iso(away)}
    faq_b = [(t["q1"].format(**kwb), t["a1"].format(zones=zones, **kwb)), (t["q2"].format(**kwb), t["a2"]),
             (t["q3"].format(**kwb), t["a3"].format(**kwb) + stadium)]
    if xqa:
        sb = iso(score_f) if score_f else score_f
        faq_b.append((xqa[0].format(score=sb, **kwb), xqa[1].format(score=sb, **kwb)))
    seo =seo_block(t["seo_m_h2"], t["seo_m"], t["seo_m_h2"], **kwb)
    match_js = (MATCH_JS.replace("__ID__", str(m["id"])).replace("__ISO__", m["start"]).replace("__W__", WORKER)
                .replace("__ST__", json.dumps({"live": t["s_in"], "post": t["s_post"], "pre": t["s_pre"], "off": t["s_off"]}, ensure_ascii=False)))

    if str(m["id"]).startswith("n"):   # match 365Scores (Botola) : compositions, événements, statistiques
        match_js += (DETAIL365_JS.replace("__GID__", str(m["id"])[1:]).replace("__ISO__", m["start"])
                     .replace("__L__", json.dumps(dict(zip(("ev", "xi", "sub", "st"), D365_L[lang])), ensure_ascii=False)))
    d365 = '<div id="d365"></div>' if str(m["id"]).startswith("n") else ""
    body = f"""<main class="c">
<p class="crumbs"><a href="{pre}/">{esc(t['home'])}</a> {crumb_sep} <a href="{pre}/matchs-du-jour.html">{esc(t['mj'])}</a> {crumb_sep} {esc(iso(home))} – {esc(iso(away))}</p>
<h1>{esc(t['m_h1'].format(**kwb))}</h1>
<p>{esc(t['m_sub'].format(**kw))}</p>
<section class="hero" id="match" data-id="{esc(m['id'])}" aria-label="{esc(t['hero_aria'])}">
<div class="lg">{hero_img(m.get("ll"), 16, 48)}{esc(lg)}</div>
<div class="row"><div class="t">{hero_img(m.get("hl"), 44, 96)}{esc(home)}</div><div class="sc" id="sc">{score_txt(m)}</div><div class="t">{hero_img(m.get("al"), 44, 96)}{esc(away)}</div></div>
<div class="{stc}" id="st">{status_label(m, t)}</div>
<a class="cta" href="{live_q}">{esc(t['cta1'])}</a><a class="cta alt" href="{pre}/radio.html">{esc(t['cta2'])}</a>
</section>
{d365}
{venue}
<h2>{esc(t['h2_time'].format(**kwb))}</h2>
<table><thead><tr><th>{esc(t['th_city'])}</th><th>{esc(t['th_ko'])}</th></tr></thead><tbody>{rows}</tbody></table>
<p>{esc(t['time_note'])}</p>
<h2>{esc(t['h2_where'].format(**kwb))}</h2>
<p>{t['p_where'].format(tv=pre + '/programme-tv.html', radio=pre + '/radio.html')}</p>
{form_block(m, lang, today)}
{h2h_block(m, lang, today)}
<h2>{esc(t['h2_links'])}</h2>
<div class="chips">{''.join(chips)}</div>
{('<h2>' + esc(t['h2_others'].format(lg=lg)) + '</h2><ul class="m">' + sib + '</ul>') if sib else ''}
<h2>{esc(t['h2_faq'])}</h2>
{''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in faq_b)}
{seo}
</main>
{match_js}"""
    page = head(lang, title, desc, url, ld_script([event, crumbs, faq_ld]), lang_urls, alt_urls) + body + footer_html(lang, alt_urls)
    return name, page, url


MATCH_JS = r"""<script>
(function(){var ID="__ID__",ISO="__ISO__",ST=__ST__,WK="__W__",sib=[].slice.call(document.querySelectorAll('ul.m li[data-id]')),
sc=document.getElementById("sc"),st=document.getElementById("st");
function near(iso,h){return Math.abs(Date.now()-new Date(iso).getTime())<=h*36e5}
if(!window.fetch||!near(ISO,30))return;
function esc(x){return String(x==null?"":x).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function d(n){var x=new Date(Date.now()+n*864e5);return x.toISOString().slice(0,10).replace(/-/g,"")}
function get(n){return fetch(WK+"all/scoreboard?dates="+d(n)+"&limit=1000").then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(){return null})}
function info(ev){var c=(ev.competitions&&ev.competitions[0]||{}).competitors||[],h=c.filter(function(x){return x.homeAway==="home"})[0]||c[0],a=c.filter(function(x){return x.homeAway==="away"})[0]||c[1],
s=(ev.status&&ev.status.type)||{},off=/postponed|cancel|suspend|abandon/i.test((s.name||"")+" "+(s.description||""));
return{state:off?"off":(s.state||"pre"),clock:(ev.status&&ev.status.displayClock)||"",h:h&&h.score!==""&&h.score!=null?String(h.score):null,a:a&&a.score!==""&&a.score!=null?String(a.score):null}}
function paint(evs){
var me=evs[ID];if(me){var m=info(me);if(m.state==="off"){if(st){st.textContent=ST.off;st.className="st"}}
else if(m.state!=="pre"){if(m.h!=null&&m.a!=null&&sc)sc.innerHTML='<span>'+esc(m.h)+'</span><span class="sep">\u2013</span><span>'+esc(m.a)+'</span>';
if(st){st.textContent=m.state==="in"?ST.live+(m.clock?" \u00b7 "+m.clock:""):ST.post;st.className=m.state==="in"?"st live":"st"}}}
sib.forEach(function(li){var ev=evs[li.dataset.id];if(!ev)return;var m=info(ev),sm=li.querySelector("small");if(!sm)return;
var sc2=(m.state==="in"||m.state==="post")&&m.h!=null&&m.a!=null?'<bdi dir="ltr">'+esc(m.h)+"\u2013"+esc(m.a)+"</bdi>":"";
sm.innerHTML=m.state==="in"?esc(ST.live)+(m.clock?" \u00b7 "+esc(m.clock):"")+(sc2?" \u00b7 "+sc2:""):m.state==="post"?(sc2?sc2+" \u00b7 ":"")+esc(ST.post):m.state==="off"?esc(ST.off):esc(ST.pre);
li.dataset.st=m.state;li.className=m.state==="in"?"lv":""})}
var f365c=null,f365t=0;
function f365(iso){if(f365c&&Date.now()-f365t<15000)return f365c;f365t=Date.now();
var dd=new Date(iso).toLocaleDateString('en-GB',{timeZone:'Europe/Paris'});
var u='https://webws.365scores.com/web/games/allscores/?appTypeId=5&langId=1&timezoneName=Europe%2FParis&userCountryId=-1&startDate='+dd+'&endDate='+dd+'&sports=1&showOdds=false';
return f365c=fetch('https://footlive2.hgtrerza.workers.dev/365?url='+encodeURIComponent(u),{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){return(j.games||[]).map(function(g){
var h=(g.homeCompetitor||{}).score,a=(g.awayCompetitor||{}).score,off=/postpon|cancel|suspend|abandon/i.test(g.statusText||''),st=off?'off':g.statusGroup===4?'post':g.statusGroup===3?'in':'pre';
return{id:'n'+g.id,state:st,label:g.gameTimeDisplay||'',h:st!=='pre'&&h>=0?Number(h):null,a:st!=='pre'&&a>=0?Number(a):null}})}).catch(function(){return[]})}
var N=ID.charAt(0)==='n'||sib.some(function(li){return li.dataset.id.charAt(0)==='n'});
function tick(){if(document.hidden)return;Promise.all([get(0),get(-1),N?f365(ISO):[]]).then(function(r){var evs={};r.slice(0,2).forEach(function(j){((j&&j.events)||[]).forEach(function(e){evs[String(e.id)]=e})});
r[2].forEach(function(m){evs[m.id]={competitions:[{competitors:[{homeAway:'home',score:m.h},{homeAway:'away',score:m.a}]}],status:{type:{state:m.state==='off'?'pre':m.state,name:m.state==='off'?'postponed':''},displayClock:m.label}}});paint(evs)})}
function active(){return near(ISO,6)||sib.some(function(li){return near(li.dataset.iso,4)})}
tick();setInterval(function(){if(active())tick()},ID.charAt(0)==='n'?15000:60000);
document.addEventListener("visibilitychange",function(){if(!document.hidden)tick()})})();
</script>"""


DETAIL365_JS = r"""<style>#d365 h2{margin:18px 0 8px}#d365 .g{display:grid;grid-template-columns:1fr 1fr;gap:12px}#d365 ul{list-style:none;margin:0;padding:0}#d365 li{padding:4px 0}#d365 .s{display:flex;justify-content:space-between;gap:8px;padding:6px 0;border-bottom:1px solid var(--bd)}</style>
<script>
(function(){var GID="__GID__",ISO="__ISO__",L=__L__,box=document.getElementById('d365');if(!box||!window.fetch)return;
var Q='appTypeId=5&langId=1&timezoneName=Europe%2FParis&userCountryId=-1';
function get(path){return fetch('https://footlive2.hgtrerza.workers.dev/365?url='+encodeURIComponent('https://webws.365scores.com/web/'+path),{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(){return null})}
function esc(x){return String(x==null?'':x).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function draw(r){var g=(r[0]||{}).game;if(!g)return;var H=g.homeCompetitor||{},A=g.awayCompetitor||{},P={};
(g.members||[]).forEach(function(m){P[m.id]=m});
function name(id){return(P[id]||{}).name||''}
var html='';
var ev=(g.events||[]).map(function(e){var side=e.competitorId===H.id?H:A;return'<li><bdi dir="ltr">'+esc(e.gameTimeDisplay||(e.gameTime!=null?e.gameTime+"'":''))+'</bdi> · '+esc((e.eventType||{}).name)+' · '+esc(name(e.playerId))+' ('+esc(side.name)+')</li>'}).join('');
if(ev)html+='<h2>'+esc(L.ev)+'</h2><ul>'+ev+'</ul>';
function team(c,status){return((c.lineups||{}).members||[]).filter(function(m){return m.status===status&&name(m.id)}).map(function(m){return'<li><bdi dir="ltr">'+esc((P[m.id]||{}).jerseyNumber)+'</bdi> '+esc(name(m.id))+'</li>'}).join('')}
[[1,L.xi],[2,L.sub]].forEach(function(k){var h=team(H,k[0]),a=team(A,k[0]);if(h||a)html+='<h2>'+esc(k[1])+'</h2><div class="g"><div><b>'+esc(H.name)+'</b><ul>'+h+'</ul></div><div><b>'+esc(A.name)+'</b><ul>'+a+'</ul></div></div>'});
var S={},order=[];((r[1]||{}).statistics||[]).forEach(function(x){if(!S[x.name]){S[x.name]={};order.push(x.name)}S[x.name][x.competitorId]=x.value});
if(order.length)html+='<h2>'+esc(L.st)+'</h2>'+order.map(function(n){return'<div class="s"><b>'+esc(S[n][H.id]==null?'–':S[n][H.id])+'</b><span>'+esc(n)+'</span><b>'+esc(S[n][A.id]==null?'–':S[n][A.id])+'</b></div>'}).join('');
if(html)box.innerHTML=html}
function tick(){if(document.hidden)return;Promise.all([get('game/?'+Q+'&gameId='+GID),get('game/stats/?'+Q+'&games='+GID)]).then(draw)}
tick();setInterval(function(){if(Math.abs(Date.now()-new Date(ISO).getTime())<=4*36e5)tick()},30000);
})();
</script>"""

D365_L = {"fr": ("Buts et événements", "Titulaires", "Remplaçants", "Statistiques"), "en": ("Goals and events", "Starting XI", "Substitutes", "Statistics"),
          "es": ("Goles e incidencias", "Titulares", "Suplentes", "Estadísticas"), "it": ("Gol ed eventi", "Titolari", "Panchina", "Statistiche"),
          "nl": ("Doelpunten en gebeurtenissen", "Basiself", "Wisselspelers", "Statistieken"), "de": ("Tore und Ereignisse", "Startelf", "Ersatzbank", "Statistiken"),
          "ar": ("الأهداف والأحداث", "التشكيلة الأساسية", "البدلاء", "الإحصائيات")}


def upcoming_html(upcoming, today, lang):
    """Liste des matchs des prochains jours, groupés par jour : chaque match est lié à sa page (maillage interne)."""
    t = T[lang]
    days = {}
    for m in sorted(upcoming, key=lambda x: x["start"]):
        days.setdefault(paris_day(m), []).append(m)
    out = ""
    for day, ms in days.items():
        li = "".join(
            f'<li><span><time datetime="{esc(m["start"])}">{hhmm(datetime.fromisoformat(m["start"].replace("Z", "+00:00")).astimezone(PARIS))}</time>'
            f'<a href="{match_href(m, lang, today)}">{esc(ar_name(m["home"], lang))} – {esc(ar_name(m["away"], lang))}</a></span>'
            f'<small>{esc(lg_name(m.get("lg") or "Football", t))}</small></li>' for m in ms)
        d = datetime(day.year, day.month, day.day, 12, tzinfo=timezone.utc)
        out += f'<h3>{esc(fmt_date(d, t))}</h3><ul class="m">{li}</ul>'
    return (f'<h2>{esc(t["h_up_h2"])}</h2><p>{esc(t["h_up_p"])}</p>' + out) if out else ""


HUB_JS = r"""<script>
(function(){var L=__L__,DAY="__D__",WK="__W__",GEN=__G__,CK="flp_hub",list=document.querySelectorAll('.mm li[data-id]');if(!list.length||!window.fetch)return;
var RM=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
function esc(x){return String(x==null?'':x).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function ymd(n){var d=new Date(DAY+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+n);return d.toISOString().slice(0,10).replace(/-/g,'')}
function flash(e){if(RM||!e)return;e.classList.add('gl');setTimeout(function(){e.classList.remove('gl')},1500)}
function paint(li,m){var live=m.state==='in',post=m.state==='post',show=(live||post)&&m.h!=null&&m.a!=null,hh=li.dataset.hh,iso=li.dataset.iso,had=li.dataset.sig;
var sig=m.state+'|'+m.h+'|'+m.a+'|'+(live?m.label:'');if(had===sig)return false;li.dataset.sig=sig;
var mt=li.querySelector('.mt'),sh=li.querySelector('.sh'),sa=li.querySelector('.sa');if(!mt||!sh||!sa)return false;
var oh=sh.textContent,oa=sa.textContent;
var st=live?'s_in':post?'s_post':m.state==='off'?'s_off':'s_pre';
mt.innerHTML=live?'<time datetime="'+iso+'">'+hh+'</time><span class="bd">'+esc(L.s_in).toUpperCase()+'</span>'+(m.label?'<small>'+esc(m.label)+'</small>':''):'<time datetime="'+iso+'">'+hh+'</time><small>'+esc(L[st])+'</small>';
sh.textContent=show?m.h:'\u2013';sa.textContent=show?m.a:'\u2013';var wn=show;sh.className=wn&&m.h>m.a?'sh w':'sh';sa.className=wn&&m.a>m.h?'sa w':'sa';
if(had&&show){if(oh!==String(m.h))flash(sh);if(oa!==String(m.a))flash(sa)}
li.dataset.st=m.state;li.className=live?'lv':show?'':'pre';return true}
var RK={in:0,pre:1,off:2,post:3};
function sortUl(ul){var a=[].slice.call(ul.children);a.forEach(function(n){n._t=n.getBoundingClientRect().top});
a.sort(function(x,y){return(RK[x.dataset.st]||0)-(RK[y.dataset.st]||0)||(x.dataset.iso<y.dataset.iso?-1:1)});a.forEach(function(n){ul.appendChild(n)});
if(RM)return;a.forEach(function(n){var dy=n._t-n.getBoundingClientRect().top;if(dy&&Math.abs(dy)<700){n.style.transition='none';n.style.transform='translateY('+dy+'px)';n.getBoundingClientRect();n.style.transition='transform .35s ease';n.style.transform='';setTimeout(function(){n.style.transition=''},400)}})}
function fromWorker(ev,LG){var c=(ev.competitions&&ev.competitions[0]||{}).competitors||[],h=c.filter(function(x){return x.homeAway==='home'})[0]||c[0],a=c.filter(function(x){return x.homeAway==='away'})[0]||c[1];
var s=(ev.status&&ev.status.type)||{},off=/postponed|cancel|suspend|abandon/i.test((s.name||'')+' '+(s.description||''));
return{id:String(ev.id),state:off?'off':(s.state||'pre'),label:(ev.status&&ev.status.displayClock)||'',h:h&&h.score!==''?Number(h.score):null,a:a&&a.score!==''?Number(a.score):null,hl:h&&h.team&&h.team.logo,al:a&&a.team&&a.team.logo,ll:(LG||{})[((ev.uid||'').match(/l:(\d+)/)||[])[1]]}}
function get(u){return fetch(u,{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()})}
function live(){return Promise.all([ymd(0),ymd(-1)].map(function(d){var q='all/scoreboard?dates='+d+'&limit=1000';return get('https://site.api.espn.com/apis/site/v2/sports/soccer/'+q).catch(function(){return get(WK+q)}).catch(function(){return null})})).then(function(r){
var out=[];r.forEach(function(j){var LG=lgl(j);if(j&&j.events)j.events.forEach(function(e){out.push(fromWorker(e,LG))})});if(!out.length)throw 0;return out})}
function stat(){return get('/matchs-du-jour.json?t='+(Date.now()/60000|0)).then(function(d){return d.matches||[]})}
function lgl(j){var o={};(j&&j.leagues||[]).forEach(function(l){var a=l.logos||[],d=a.filter(function(x){return(x.rel||[]).indexOf('dark')>-1})[0]||a[0];if(d&&d.href)o[String(l.id)]=d.href});return o}
function th(u,s){return u&&u.indexOf('https://')===0?(u.indexOf('https://a.espncdn.com/i/')===0?'https://a.espncdn.com/combiner/i?img='+u.slice(21)+'&w='+s+'&h='+s:u):''}
function badge(i,u){if(!i||!u||i.className==='lg')return;var s=th(u,48);if(!s)return;var ini=i.textContent,im=new Image();im.width=20;im.height=20;im.alt='';im.decoding='async';im.referrerPolicy='no-referrer';im.onerror=function(){i.className='';i.textContent=ini};im.src=s;i.className='lg';i.textContent='';i.appendChild(im)}
function lgh(li,u){var h=li.parentNode.previousElementSibling;if(!h||h.tagName!=='H2'||!u)return;var x=h.querySelector('.lgx'),s=th(u,52);if(!x||!s||x._l)return;x._l=1;var im=new Image();im.width=22;im.height=22;im.alt='';im.referrerPolicy='no-referrer';im.onload=function(){if(x.parentNode)x.parentNode.replaceChild(im,x)};im.src=s}
function logos(li,m){badge(li.querySelector('.th i'),m.hl);badge(li.querySelector('.ta i'),m.al);lgh(li,m.ll)}
var io=window.IntersectionObserver?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){var li=e.target;li._s=1;io.unobserve(li);if(li._m)logos(li,li._m)}})},{rootMargin:'300px'}):null;
function flag(){var e=document.querySelector('.lvd');if(e)e.hidden=!document.querySelector('.mm li[data-st="in"]')}
function apply(by){var ch={};list.forEach(function(li){var m=by[li.dataset.id];if(m&&paint(li,m))ch[li.parentNode.dataset.k||(li.parentNode.dataset.k=Math.random())]=li.parentNode});for(var k in ch)sortUl(ch[k]);flag()}
function save(ms){try{var o={};ms.forEach(function(m){if(m.state==='in'||m.state==='post')o[m.id]={id:m.id,state:m.state,label:m.label,h:m.h,a:m.a}});localStorage.setItem(CK,JSON.stringify({d:DAY,t:Date.now(),m:o}))}catch(e){}}
function cached(){try{var c=JSON.parse(localStorage.getItem(CK)||'null');return c&&c.d===DAY&&c.t>GEN&&Date.now()-c.t<6*36e5?c.m:null}catch(e){return null}}
var f365c=null,f365t=0;
function f365(iso){if(f365c&&Date.now()-f365t<15000)return f365c;f365t=Date.now();
var dd=new Date(iso).toLocaleDateString('en-GB',{timeZone:'Europe/Paris'});
var u='https://webws.365scores.com/web/games/allscores/?appTypeId=5&langId=1&timezoneName=Europe%2FParis&userCountryId=-1&startDate='+dd+'&endDate='+dd+'&sports=1&showOdds=false';
return f365c=fetch('https://footlive2.hgtrerza.workers.dev/365?url='+encodeURIComponent(u),{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){return(j.games||[]).map(function(g){
var h=(g.homeCompetitor||{}).score,a=(g.awayCompetitor||{}).score,off=/postpon|cancel|suspend|abandon/i.test(g.statusText||''),st=off?'off':g.statusGroup===4?'post':g.statusGroup===3?'in':'pre';
return{id:'n'+g.id,state:st,label:g.gameTimeDisplay||'',h:st!=='pre'&&h>=0?Number(h):null,a:st!=='pre'&&a>=0?Number(a):null}})}).catch(function(){return[]})}
function both(){var n=[].some.call(list,function(li){return li.dataset.id.charAt(0)==='n'});
return Promise.all([live().catch(stat),n?stat().catch(function(){return[]}):[],n?f365(DAY+'T12:00:00Z'):[]]).then(function(r){var k=function(m){return String(m.id).charAt(0)==='n'};return r[0].concat(r[1].filter(k),r[2].map(function(m){var old=r[1].filter(function(x){return x.id===m.id})[0];if(old){m.hl=old.hl;m.al=old.al;m.ll=old.ll}return m}))})}
function run(){if(document.hidden)return;both().then(function(ms){var by={};ms.forEach(function(m){by[m.id]=m});
list.forEach(function(li){var m=by[li.dataset.id];if(!m)return;li._m=m;if(li._s||!io)logos(li,m);else if(!li._o){li._o=1;io.observe(li)}});
apply(by);save(ms);if(window.__hubAfter)window.__hubAfter()}).catch(function(){})}
var c0=cached();if(c0){apply(c0);if(window.__hubAfter)window.__hubAfter()}
setInterval(run,8000);document.addEventListener('visibilitychange',function(){if(!document.hidden)run()});run();
})();
</script>"""

# Changement de jour (heure de Paris) : si la page affichée est celle d'hier, on va chercher la version fraîche (une seule fois par 2 min, jamais de boucle).
ROLL_JS = r"""<script>
(function(){var DAY="__D__",busy=false,K="flp_roll";
function pday(){try{return new Date().toLocaleDateString("sv-SE",{timeZone:"Europe/Paris"})}catch(e){return""}}
function check(){var p=pday();if(busy||!p||p<=DAY||!window.fetch)return;busy=true;
fetch(location.pathname+"?r="+Date.now(),{cache:"reload"}).then(function(r){return r.ok?r.text():""}).then(function(t){
busy=false;var m=/var DAY="(\d{4}-\d{2}-\d{2})"/.exec(t||"");if(!m||m[1]<=DAY)return;
try{var l=+sessionStorage.getItem(K)||0;if(Date.now()-l<120000)return;sessionStorage.setItem(K,String(Date.now()))}catch(e){}
location.reload()}).catch(function(){busy=false})}
setInterval(check,60000);document.addEventListener("visibilitychange",function(){if(!document.hidden)check()});setTimeout(check,1500);
})();
</script>"""

HUB_UI_JS = r"""<script>
(function(){var DAY="__D__",TXT=__U__,D=document,FK="flp_fav",tabs=D.querySelector(".dtabs"),fb=D.querySelector(".fbar"),days=[].slice.call(D.querySelectorAll(".day"));
if(!days.length)return;D.documentElement.classList.add("hubjs");var flt="all",RK={in:0,pre:1,off:2,post:3};
function esc(x){return String(x==null?"":x).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function favs(){try{var a=JSON.parse(localStorage.getItem(FK)||"[]");return Array.isArray(a)?a:[]}catch(e){return[]}}
function setFavs(a){try{localStorage.setItem(FK,JSON.stringify(a))}catch(e){}}
function isFav(n){return favs().indexOf(n)>-1}
function ok(li){if(flt==="all")return true;var s=li.dataset.st;if(flt==="live")return s==="in";if(flt==="post")return s==="post";if(flt==="pre")return s==="pre"||s==="off";
if(flt==="fav"){var f=favs();return f.indexOf(li.dataset.h)>-1||f.indexOf(li.dataset.a)>-1}return true}
function apply(){days.forEach(function(day){if(day.hidden)return;var any=false;
[].forEach.call(day.querySelectorAll("ul.mm"),function(ul){var n=0;[].forEach.call(ul.children,function(li){var v=ok(li);li.hidden=!v;if(v)n++});var h=ul.previousElementSibling;if(h&&h.tagName==="H2")h.hidden=!n;if(n&&!ul.closest("#fvs"))any=true});
var sep=day.querySelector(".sep");if(sep)sep.hidden=flt!=="all";var nn=day.querySelector(".none");if(nn)nn.hidden=any||!day.querySelector("ul.mm");
var fv=day.querySelector("#fvs");if(fv)fv.hidden=flt!=="all"||!fv.firstChild})}
function showDay(d){days.forEach(function(x){x.hidden=x.dataset.d!==d});if(tabs)[].forEach.call(tabs.querySelectorAll("button"),function(b){b.setAttribute("aria-selected",b.dataset.d===d?"true":"false")});apply()}
function stars(){[].forEach.call(D.querySelectorAll(".mm li[data-id]"),function(li){[["th","h"],["ta","a"]].forEach(function(p){var s=li.querySelector("."+p[0]);if(!s||s.querySelector(".fvb"))return;var n=li.dataset[p[1]],b=D.createElement("span");
b.className="fvb"+(isFav(n)?" on":"");b.setAttribute("role","button");b.tabIndex=0;b.dataset.t=n;b.title=TXT.fav_t;b.setAttribute("aria-label",TXT.fav_t+" : "+n);b.textContent=isFav(n)?"\u2605":"\u2606";s.appendChild(b)})})}
function rebuild(){var box=D.getElementById("fvs");if(!box)return;box.innerHTML="";var f=favs(),today=D.querySelector('.day[data-d="'+DAY+'"]');if(!f.length||!today){box.hidden=true;return}
var rows=[].filter.call(today.querySelectorAll(".mm li[data-id]"),function(li){return!li.closest("#fvs")&&(f.indexOf(li.dataset.h)>-1||f.indexOf(li.dataset.a)>-1)});
if(!rows.length){box.hidden=true;return}
rows.sort(function(x,y){return(RK[x.dataset.st]||0)-(RK[y.dataset.st]||0)||(x.dataset.iso<y.dataset.iso?-1:1)});
box.innerHTML="<h2>"+esc(TXT.fav_h)+'</h2><ul class="mm"></ul>';var ul=box.querySelector("ul");rows.forEach(function(li){var c=li.cloneNode(true);c.hidden=false;ul.appendChild(c)});box.hidden=false}
function toggle(n){var f=favs(),i=f.indexOf(n);if(i>-1)f.splice(i,1);else f.push(n);setFavs(f);
[].forEach.call(D.querySelectorAll(".fvb"),function(b){if(b.dataset.t===n){var on=i<0;b.classList.toggle("on",on);b.textContent=on?"\u2605":"\u2606"}});rebuild();apply()}
D.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".fvb");if(!b)return;e.preventDefault();e.stopPropagation();toggle(b.dataset.t)},true);
D.addEventListener("keydown",function(e){if(e.key!=="Enter"&&e.key!==" ")return;var b=e.target.closest&&e.target.closest(".fvb");if(!b)return;e.preventDefault();toggle(b.dataset.t)});
if(fb){[].forEach.call(fb.querySelectorAll("button"),function(b){b.addEventListener("click",function(){flt=b.dataset.f;[].forEach.call(fb.querySelectorAll("button"),function(x){x.setAttribute("aria-pressed",x===b?"true":"false")});apply()})});fb.hidden=false}
if(tabs){[].forEach.call(tabs.querySelectorAll("button"),function(b){b.addEventListener("click",function(){showDay(b.dataset.d)})});tabs.hidden=false}
window.__hubAfter=function(){stars();rebuild();apply()};
stars();rebuild();showDay(DAY);
})();
</script>"""


def logo_url(u, size=48):
    """URL de logo sûre (https). Les logos ESPN sont servis en miniature via le redimensionneur ESPN (20 px affichés, 48 px chargés)."""
    u = (u or "").strip()
    if not u.startswith("https://"):
        return ""
    if u.startswith("https://a.espncdn.com/i/"):
        u = f"https://a.espncdn.com/combiner/i?img={u[len('https://a.espncdn.com'):]}&w={size}&h={size}"
    return esc(u)


def hero_img(u, px, size):
    """Logo de la page d'un match (carré px × px, miniature chargée en `size` px). Rien si pas de logo ; retiré si l'image ne charge pas."""
    src = logo_url(u, size)
    if not src:
        return ""
    h = f' height="{px}"' if px else ""
    return f'<img src="{src}" alt="" width="{px}"{h} decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">'


def team_badge(name, logo):
    """Pastille d'équipe : logo si disponible, sinon l'initiale (comportement d'origine, aussi si l'image ne charge pas)."""
    ini = esc((name or "?").strip()[:1].upper())
    src = logo_url(logo)
    if not src:
        return f"<i>{ini}</i>"
    return (f'<i class="lg" data-i="{ini}"><img src="{src}" alt="" width="20" height="20" loading="lazy" decoding="async" '
            f'referrerpolicy="no-referrer" onerror="var p=this.parentNode;p.className=\'\';p.textContent=p.dataset.i"></i>')


def hub_row(m, lang, today, t):
    """Une carte de match du hub (mobile : heure/statut à gauche, une équipe par ligne, score à droite)."""
    hh = hhmm(datetime.fromisoformat(m["start"].replace("Z", "+00:00")).astimezone(PARIS))
    live, post = m["state"] == "in", m["state"] == "post"
    show = (live or post) and m.get("h") is not None and m.get("a") is not None
    if live:
        left = (f'<span class="bd">{esc(t["s_in"]).upper()}</span>')
    else:
        left = f'<time datetime="{esc(m["start"])}">{hh}</time><small>{status_label(m, t)}</small>'
    if live:
        left = f'<time datetime="{esc(m["start"])}">{hh}</time>' + left
    sh, sa = (str(m["h"]), str(m["a"])) if show else ("–", "–")
    wh = ' w' if show and m["h"] > m["a"] else ""
    wa = ' w' if show and m["a"] > m["h"] else ""
    ini = lambda n: esc((n or "?").strip()[:1].upper())
    cls = "lv" if live else ("" if show else "pre")
    return (f'<li class="{cls}" data-st="{esc(m["state"])}" data-id="{esc(m["id"])}" data-hh="{hh}" data-iso="{esc(m["start"])}" data-h="{esc(m["home"])}" data-a="{esc(m["away"])}"><a class="mc" href="{match_href(m, lang, today)}">'
            f'<div class="mt">{left}</div>'
            f'<span class="th">{team_badge(m["home"], m.get("hl"))}<b>{esc(ar_name(m["home"], lang))}</b></span>'
            f'<span class="sh{wh}">{sh}</span><span class="sd">–</span><span class="sa{wa}">{sa}</span>'
            f'<span class="ta">{team_badge(m["away"], m.get("al"))}<b>{esc(ar_name(m["away"], lang))}</b></span></a></li>')


# Drapeau + logo devant chaque titre de compétition (mêmes règles que la page d'accueil)
COUNTRY_ISO = {'england': 'gb-eng', 'scotland': 'gb-sct', 'wales': 'gb-wls', 'northern ireland': 'gb-nir', 'south africa': 'za', 'india': 'in', 'italy': 'it', 'mexico': 'mx', 'saudi arabia': 'sa', 'australia': 'au', 'guatemala': 'gt', 'norway': 'no', 'spain': 'es', 'france': 'fr', 'germany': 'de', 'portugal': 'pt', 'netherlands': 'nl', 'belgium': 'be', 'turkey': 'tr', 'morocco': 'ma', 'egypt': 'eg', 'algeria': 'dz', 'tunisia': 'tn', 'brazil': 'br', 'argentina': 'ar', 'colombia': 'co', 'chile': 'cl', 'uruguay': 'uy', 'paraguay': 'py', 'peru': 'pe', 'ecuador': 'ec', 'venezuela': 've', 'bolivia': 'bo', 'costa rica': 'cr', 'honduras': 'hn', 'el salvador': 'sv', 'united states': 'us', 'usa': 'us', 'canada': 'ca', 'japan': 'jp', 'china': 'cn', 'indonesia': 'id', 'thailand': 'th', 'malaysia': 'my', 'singapore': 'sg', 'israel': 'il', 'cyprus': 'cy', 'greece': 'gr', 'austria': 'at', 'switzerland': 'ch', 'denmark': 'dk', 'sweden': 'se', 'russia': 'ru', 'ukraine': 'ua', 'poland': 'pl', 'czech republic': 'cz', 'croatia': 'hr', 'serbia': 'rs', 'romania': 'ro', 'ireland': 'ie', 'ghana': 'gh', 'nigeria': 'ng', 'kenya': 'ke', 'uganda': 'ug'}
ISO_RULES = [('bra[sz]il|campeonato brasileiro|copa do brasil|paulist|carioca|libertadores.*bra', 'br'), ('argentin|liga profesional|copa argentina', 'ar'), ('colombia|dimayor|categor[ií]a primera a', 'co'), ('chile|primera divisi[oó]n de chile', 'cl'), ('uruguay', 'uy'), ('paraguay', 'py'), ('peru|per[uú]', 'pe'), ('ecuador|liga pro', 'ec'), ('venezuela', 've'), ('bolivia', 'bo'), ('mexic|liga mx|liga de expansi', 'mx'), ('major league soccer|\\bmls\\b|\\busl\\b|us open cup', 'us'), ('canad', 'ca'), ('moroccan|botola|maroc|morocc', 'ma'), ('egypt', 'eg'), ('alger|ligue 1 mobilis', 'dz'), ('tunis', 'tn'), ('south africa|betway|psl\\b', 'za'), ('nigeria', 'ng'), ('saudi|roshn', 'sa'), ('qatar|stars league', 'qa'), ('emirat|uae|adnoc|pro league uae', 'ae'), ('j\\.? ?league|japan', 'jp'), ('k ?league|korea', 'kr'), ('chinese|china|super league china', 'cn'), ('a-league|austral', 'au'), ('india|isl\\b', 'in'), ('indonesia|liga 1 indonesia', 'id'), ('thai', 'th'), ('israel|ligat', 'il'), ('scottish|scotland', 'gb-sct'), ('welsh|wales', 'gb-wls'), ('irish|ireland|league of ireland', 'ie'), ('premier league|english|efl|league one|league two|fa cup|carabao|community shield|england', 'gb-eng'), ('\\bchampionship\\b', 'gb-eng'), ('la ?liga|spanish|spain|copa del rey|segunda divisi|supercopa de espa', 'es'), ('bundesliga|german|dfb|germany', 'de'), ('austria', 'at'), ('swiss|switzerland|super league suisse', 'ch'), ('ligue 1|ligue 2|french|france|coupe de france|trophée des champions', 'fr'), ('serie a|serie b|italian|italy|coppa italia|supercoppa italiana', 'it'), ('portug|primeira liga|ta[cç]a de portugal|liga portugal', 'pt'), ('eredivisie|dutch|netherlands|knvb', 'nl'), ('belgi|pro league|jupiler', 'be'), ('turk|s[uü]per lig|t[uü]rkiye', 'tr'), ('greek|greece|super league 1', 'gr'), ('russia', 'ru'), ('ukrain', 'ua'), ('poland|polish|ekstraklasa', 'pl'), ('denmark|danish|superliga', 'dk'), ('norw|eliteserien', 'no'), ('swed|allsvenskan', 'se'), ('croatia|hnl', 'hr'), ('serbia', 'rs'), ('romania', 'ro'), ('czech|fortuna', 'cz'), ('champions league|europa league|conference league|uefa|nations league|euro\\b|european', 'eu')]

def flag_html(lg):
    name = (lg or "").strip()
    low = name.lower()
    code = emo = ""
    code = COUNTRY_ISO.get(low.partition(" · ")[0], "") if " · " in low else ""
    if low.startswith("football · "):
        code = COUNTRY_ISO.get(low[len("football · "):], "")
    if not code:
        if re.search(r"caf\b|africa cup|afcon", low) and "south africa" not in low:
            emo = "🌍"
        elif re.search(r"fifa|world cup|international|friendl|amical", low):
            emo = "🌐"
        elif re.search(r"libertadores|sudamericana|conmebol|copa am", low):
            emo = "🌎"
        elif "côte d'ivoire" in low:
            code = "ci"
        elif "sénégal" in low or "senegal" in low:
            code = "sn"
        else:
            code = next((c for p, c in ISO_RULES if re.search(p, name, re.I)), "")
    if code:
        return (f'<img class="fl" src="https://flagcdn.com/w40/{code}.png" alt="" width="22" height="15" loading="lazy" '
                'style="width:22px;height:15px;object-fit:cover;border-radius:2px" onerror="this.remove()">')
    return f'<span aria-hidden="true">{emo}</span>' if emo else ""

BALL = '<span class="lgx" aria-hidden="true">⚽</span>'

def lg_heading(lg, logo, title):
    img = (f'<img src="{logo}" alt="" width="22" height="22" loading="lazy" decoding="async" '
           'referrerpolicy="no-referrer" onerror="this.remove()">') if logo else BALL
    return f'<h2 class="lgh">{flag_html(lg)}{img}{title}</h2>'


def lg_sections(ms, lang, today, t):
    """Blocs « compétition » : titre (avec logo si connu) + cartes de match, dans l'ordre reçu."""
    by = {}
    for m in ms:   # une compétition = un bloc (nom + identifiant ESPN) : deux championnats inconnus ne se mélangent pas
        by.setdefault((m.get("lg") or "Football", str(m.get("lid") or "") if m.get("lg") == OTHER_LG else ""), []).append(m)
    out = ""
    for (lgfr, _lid), g in by.items():
        li = "".join(hub_row(m, lang, today, t) for m in g)
        lgl = logo_url(next((x.get("ll") for x in g if x.get("ll")), ""), 52) if lgfr != OTHER_LG else ""
        out += lg_heading(lgfr, lgl, esc(lg_name(lgfr, t))) + f'<ul class="mm">{li}</ul>'
    return out


def day_label(day, kind, t):
    """(libellé, sous-libellé) d'un onglet de jour : Hier / Aujourd'hui / Demain, sinon le jour de la semaine."""
    wd, mo = t["days"][day.weekday()], t["months"][day.month - 1]
    if t["dir"] != "rtl":
        wd, mo = wd[:3], mo[:3]
    main = {"yes": t["d_yes"], "today": t["d_today"], "tom": t["d_tom"]}.get(kind, f"{wd} {day.day}")
    return main, f"{day.day} {mo}"


def build_hub(items, today, upcoming, lang, others=(), yday=(), gen_ms=0):
    t, pre = T[lang], prefix(lang)
    url = f"{SITE}{pre}/matchs-du-jour.html"
    d = datetime.fromisoformat(today + "T12:00:00+00:00")
    date = fmt_date(d, t)
    kw = dict(d=d.day, mo=t["months"][d.month - 1], date=date, n=len(items) + len(others), u=len(upcoming))
    title = t["h_t"].format(**kw)
    desc = (t["h_desc_up"] if upcoming else t["h_desc"]).format(**kw)[:158]
    lang_urls = {l: f"{SITE}{prefix(l)}/matchs-du-jour.html" for l in LANG_ORDER}
    alt_urls = {l: f"{prefix(l)}/matchs-du-jour.html" for l in LANG_ORDER}
    # ── Aujourd'hui : ordre actuel inchangé, puis « Autres matchs du jour »
    secs = lg_sections(sorted(items, key=match_order), lang, today, t)      # compétitions par importance, pas par heure du premier match
    if others:
        secs += f'<p class="sep"><b>{esc(t["h_oth_h2"])}</b> · {esc(t["h_oth_p"])}</p>'
        secs += lg_sections(sorted(others, key=others_order), lang, today, t)
    none = f'<p class="none" hidden>{esc(t["f_none"])}</p>'
    td = datetime.fromisoformat(today).date()
    panels = [("yes", td - timedelta(days=1), yday), ]
    fut = {}
    for m in sorted(upcoming, key=lambda x: x["start"]):
        fut.setdefault(paris_day(m), []).append(m)
    for day in sorted(fut)[:6]:
        panels.append(("tom" if (day - td).days == 1 else "fut", day, fut[day]))
    tabs, days_html = [], ""
    for kind, day, ms in sorted(panels + [("today", td, None)], key=lambda x: x[1]):
        iso = day.isoformat()
        if kind == "today":
            body_d = f'<div id="fvs" hidden></div>{secs or "<p>" + esc(t["h_empty"]) + "</p>"}{none}'
        else:
            if not ms:
                continue
            dd = datetime(day.year, day.month, day.day, 12, tzinfo=timezone.utc)
            head_t = (esc(t["h_up_h2"]) if kind != "yes" else esc(t["d_yes"])) + " : " + esc(fmt_date(dd, t))
            body_d = f'<h2 class="dh">{head_t}</h2>{lg_sections(sorted(ms, key=match_order), lang, today, t)}{none}'
        main_l, sub_l = day_label(day, kind, t)
        tabs.append(f'<button type="button" role="tab" data-d="{iso}" aria-selected="{"true" if kind == "today" else "false"}">{esc(main_l)}<small>{esc(sub_l)}</small></button>')
        days_html += f'<div class="day" data-d="{iso}">{body_d}</div>'
    tabs_html = f'<div class="dtabs" role="tablist" aria-label="{esc(t["d_aria"])}" hidden>{"".join(tabs)}</div>' if len(tabs) > 1 else ""
    flt = "".join(f'<button type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{esc(t[l])}</button>'
                  for k, l in (("all", "f_all"), ("live", "f_live"), ("post", "f_post"), ("pre", "f_pre"), ("fav", "f_fav")))
    fbar_html = f'<div class="fbar" role="group" aria-label="{esc(t["f_aria"])}" hidden>{flt}</div>'
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": t["home"], "item": SITE + (pre or "") + "/"},
        {"@type": "ListItem", "position": 2, "name": t["mj"], "item": url}]}
    live_hidden = "" if any(m["state"] == "in" for m in list(items) + list(others)) else " hidden"
    crumb_sep = "‹" if t["dir"] == "rtl" else "›"
    seo = seo_block(t["seo_h_h2"], t["seo_h"], t["seo_h_h2"])
    # ── Données structurées : SportsEvent (matchs du jour, dans un ItemList) + FAQPage (questions visibles du bloc SEO)
    ld = [crumbs]
    evs = []
    for m in sorted(list(items), key=match_order) + sorted(list(others), key=others_order):
        try:
            st = datetime.fromisoformat(m["start"].replace("Z", "+00:00"))
        except Exception:
            continue
        lgn = m.get("lg") or ""
        cpg = comp_page(lgn)
        evs.append({"@type": "SportsEvent", "name": f"{m['home']} – {m['away']}", "sport": "Football", "startDate": m["start"],
                    "endDate": (st + timedelta(hours=2)).isoformat().replace("+00:00", "Z"),
                    "eventStatus": "https://schema.org/EventPostponed" if m.get("state") == "off" else "https://schema.org/EventScheduled",
                    "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
                    "location": {"@type": "Place", "name": m.get("venue") or lgn, "address": m.get("place") or m.get("venue") or lgn or "—"},
                    "organizer": {"@type": "Organization", "name": lgn, "url": f"{SITE}{pre}/{cpg}.html" if cpg else SITE + (pre or "") + "/"},
                    "image": [SITE + "/og-image.png"],
                    "homeTeam": {"@type": "SportsTeam", "name": m["home"]}, "awayTeam": {"@type": "SportsTeam", "name": m["away"]},
                    "url": SITE + match_href(m, lang, today)})
    if evs:
        ld.append({"@type": "ItemList", "name": title, "numberOfItems": len(evs),
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": e} for i, e in enumerate(evs)]})
    faq_h = [{"@type": "Question", "name": q.format(**kw), "acceptedAnswer": {"@type": "Answer", "text": a.format(**kw)}}
             for q, a in t["seo_h"] if q]
    if faq_h:
        ld.append({"@type": "FAQPage", "mainEntity": faq_h})
    body = f"""<main class="c">
<p class="crumbs"><a href="{pre}/">{esc(t['home'])}</a> {crumb_sep} {esc(t['mj'])}</p>
<h1 class="hv"><span class="lvd" aria-hidden="true"{live_hidden}></span>{esc(t['h_h1'].format(**kw))}</h1>
<p>{esc(t['h_intro'])}</p>
{tabs_html}{fbar_html}
{days_html}
<div class="chips"><a href="{pre}/programme-tv.html">{esc(t['c_tv'])}</a><a href="{pre}/classements.html">{esc(t['c_table'])}</a><a href="{pre}/radio.html">{esc(t['c_radio'])}</a><a href="{pre}/actualites.html">{esc(t['c_news'])}</a><a href="{pre}/">{esc(t['c_scores'])}</a></div>
{seo}
</main>
"""
    hub_js = (HUB_JS.replace("__D__", today).replace("__W__", WORKER).replace("__G__", str(int(gen_ms)))
              .replace("__L__", json.dumps({k: t[k] for k in ("s_pre", "s_in", "s_post", "s_off")}, ensure_ascii=False)))
    ui_js = HUB_UI_JS.replace("__D__", today).replace("__U__", json.dumps({k: t[k] for k in ("fav_h", "fav_t")}, ensure_ascii=False))
    roll_js = ROLL_JS.replace("__D__", today)
    return head(lang, title, desc, url, ld_script(ld), lang_urls, alt_urls) + body + footer_html(lang, alt_urls) + ui_js + hub_js + roll_js


def ping_indexnow(urls):
    if not urls:
        return
    data = json.dumps({"host": "www.footlivepro.com", "key": INDEXNOW_KEY,
                       "keyLocation": f"{SITE}/{INDEXNOW_KEY}.txt", "urlList": urls[:9000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=data,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        print("IndexNow :", urllib.request.urlopen(req, timeout=20).status, len(urls), "URL")
    except Exception as e:  # jamais bloquant
        print("IndexNow ignoré :", e)



LIVE_LOGO = {"fr": "EN DIRECT", "en": "LIVE", "es": "EN VIVO", "it": "LIVE", "nl": "LIVE", "de": "LIVE", "ar": "مباشر"}
def fixlogo(html, lang):
    return html.replace(">EN DIRECT</text>", ">" + LIVE_LOGO.get(lang, "EN DIRECT") + "</text>")

def stub_page(lang, dest):
    """Page d'un match expiré : redirection vers la compétition (ou « Matchs du jour »). Canonical = destination : Google transfère l'adresse."""
    url = SITE + dest
    t = esc(STUB_TXT.get(lang, STUB_TXT["fr"]))
    return (f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>FootLive Pro</title>'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="canonical" href="{url}">'
            f'<meta http-equiv="refresh" content="0; url={dest}"></head><body><p><a href="{dest}">{t}</a></p>'
            f'<script>location.replace({json.dumps(dest)})</script></body></html>\n')


def match_dir(lang):
    return os.path.join(prefix(lang).lstrip("/"), DIR)


TV_FR = {"Premier League": "beIN SPORTS", "LaLiga": "beIN SPORTS", "Ligue 1": "beIN SPORTS", "Botola Pro": "Arryadia"}
TV_TOP = ["Ligue des champions", "Ligue Europa", "Ligue Conférence", "Premier League", "LaLiga", "Serie A", "Bundesliga",
          "Ligue 1", "Botola Pro", "Liga Portugal", "Eredivisie"]


def inject_tv_programme(items, today):
    """Écrit dans programme-tv.html (version sans JavaScript, lue par Google) la liste des matchs du jour avec la chaîne.
    Le bloc est dans #static-seo, que le JavaScript retire pour les visiteurs : aucun doublon à l'écran."""
    path = "programme-tv.html"
    if not os.path.exists(path):
        return
    html = open(path, encoding="utf-8").read()
    d = datetime.fromisoformat(today)
    rows = []
    for lg in TV_TOP:
        ms = sorted([m for m in items if m.get("lg") == lg], key=lambda m: m["start"])
        if not ms:
            continue
        ch = TV_FR.get(lg)
        lis = "".join(
            f'<li>{hhmm(datetime.fromisoformat(m["start"].replace("Z", "+00:00")).astimezone(PARIS))} — '
            f'<a href="/{DIR}/{page_name(m)}.html">{esc(m["home"])} – {esc(m["away"])}</a>'
            f'{(" · " + ch) if ch else ""}</li>' for m in ms)
        rows.append(f'<h3>{esc(lg)}</h3><ul>{lis}</ul>')
    if not rows:
        return
    day = fmt_date(d.date(), T["fr"])
    block = ('<!--TVSTATIC-START--><h2 style="font-size:1rem;font-weight:700;color:var(--text-main);margin-top:1rem">'
             f'Matchs de football à la télé aujourd’hui : {esc(day)}</h2>'
             '<p>Heure de Paris. Chaîne : beIN SPORTS pour la Premier League, LaLiga et Ligue 1 (MENA), Arryadia pour la Botola Pro. '
             'Les autres compétitions : la chaîne dépend de votre pays, elle s’affiche dans le programme.</p>'
             + "".join(rows) + '<!--TVSTATIC-END-->')
    if "<!--TVSTATIC-START-->" in html:
        html = re.sub(r"<!--TVSTATIC-START-->.*?<!--TVSTATIC-END-->", lambda _: block, html, count=1, flags=re.S)
    else:
        marker = "Choisissez un jour dans la bande des dates pour voir les matchs à venir.</p>"
        if marker not in html:
            return
        html = html.replace(marker, marker + block, 1)
    open(path, "w", encoding="utf-8").write(html)


def main():
    ping = "--ping" in sys.argv
    src = json.load(open("matchs-du-jour.json", encoding="utf-8"))
    today = src["date"]
    for l in LANG_ORDER:
        os.makedirs(match_dir(l), exist_ok=True)
    reg = load_registry()
    new_urls = []
    others = [{**m, "mn": 1} for m in src.get("others", [])]   # autres matchs du jour : page française seulement (sauf grandes compétitions)
    for m in src["matches"] + others + src.get("soon", []):   # aujourd'hui + autres matchs du jour + J+1/J+2 (pages en ligne avant le match)
        if m["id"] not in reg:
            new_urls.append(f"{SITE}/{DIR}/{page_name(m)}.html")
            if in_window(m, today):
                new_urls += [f"{SITE}{prefix(l)}/{DIR}/{page_name(m)}.html" for l in LANG_ORDER if l != "fr"]
        reg[m["id"]] = {**m, "seen": today}
    # matchs d'hier (état + score relevés par update-apercu.mjs) : mettent à jour les pages déjà connues, ne créent jamais de nouvelle page
    for y in src.get("yesterday", []):
        r = reg.get(str(y.get("id")))
        if r and y.get("h") is not None and y.get("a") is not None:
            r.update(state=y["state"], h=y["h"], a=y["a"])
    # purge des matchs trop anciens
    def _limit(v):
        return (datetime.fromisoformat(today) - timedelta(days=KEEP_DAYS_BIG if comp_page(v.get("lg")) else KEEP_DAYS)).strftime("%Y-%m-%d")
    try:
        exp = json.load(open(EXPIRED, encoding="utf-8"))
    except (OSError, ValueError):
        exp = {}
    for k in [k for k, v in reg.items() if v["start"][:10] < _limit(v)]:
        v = reg[k]
        exp[page_name(v)] = {"d": today, "c": comp_page(v.get("lg")) or ""}   # le fichier est remplacé plus bas par une redirection
        del reg[k]
    cut = (datetime.fromisoformat(today) - timedelta(days=KEEP_STUB_DAYS)).strftime("%Y-%m-%d")
    exp = {n: e for n, e in exp.items() if e["d"] >= cut and n not in {page_name(m) for m in reg.values()}}

    # Un match n'est mis à jour que tant qu'il figure dans matchs-du-jour.json (jour de Paris du match). Resté « en direct » depuis plus de 4 h
    # (ou « à venir » depuis plus de 6 h avec un score), il est terminé : sans cela sa page garderait un statut périmé et n'afficherait pas « résultat ».
    now_ts = datetime.now(timezone.utc).timestamp()
    for v in reg.values():
        age_h = (now_ts - datetime.fromisoformat(v["start"].replace("Z", "+00:00")).timestamp()) / 3600
        if v.get("h") is not None and v.get("a") is not None and ((v.get("state") == "in" and age_h > 4) or (v.get("state") == "pre" and age_h > 6)):
            v["state"] = "post"

    FORM_REG.clear(); FORM_REG.update(reg)
    DUP = dup_map(reg)
    by_lg = {}
    for m in reg.values():
        by_lg.setdefault(m.get("lg"), []).append(m)
    keep = {l: set() for l in LANG_ORDER}
    for m in reg.values():
        sib = sorted([s for s in by_lg[m.get("lg")] if s["id"] != m["id"] and s["start"][:10] == m["start"][:10]],
                     key=lambda s: s["start"])
        for l in LANG_ORDER:
            if l != "fr" and not in_window(m, today):
                continue
            name, page, _ = build_match(m, sib, l, today)
            if m["id"] in DUP:   # doublon : canonique vers la page principale + hors index
                own = f"{SITE}{prefix(l)}/{DIR}/{name}.html"
                main_url = f"{SITE}{prefix(l)}/{DIR}/{page_name(reg[DUP[m['id']]])}.html"
                page = page.replace(f'<link rel="canonical" href="{own}">', f'<link rel="canonical" href="{main_url}">', 1)
                page = page.replace('content="index, follow, max-image-preview:large"', 'content="noindex, follow"', 1)
            keep[l].add(name + ".html")
            open(os.path.join(match_dir(l), name + ".html"), "w", encoding="utf-8").write(fixlogo(page, l))
    for n, e in exp.items():           # matchs expirés : redirection dans chaque langue (même nom de fichier)
        for l in LANG_ORDER:
            comp = e.get("c") or ""
            dest = f"{prefix(l)}/{comp}.html" if comp and os.path.exists(os.path.join(prefix(l).lstrip("/"), comp + ".html")) else f"{prefix(l)}/matchs-du-jour.html"
            keep[l].add(n + ".html")
            open(os.path.join(match_dir(l), n + ".html"), "w", encoding="utf-8").write(stub_page(l, dest))
    json.dump(exp, open(EXPIRED, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    for l in LANG_ORDER:               # pages orphelines (ex. ancien nom, match sorti de la fenêtre de traduction)
        for f in os.listdir(match_dir(l)):
            if f not in (os.path.basename(REG), os.path.basename(EXPIRED)) and (not f.endswith(".html") or f not in keep[l]):   # inclut les fichiers parasites sans .html (ex. « 3 », « ... »)
                os.remove(os.path.join(match_dir(l), f))
    json.dump(reg, open(REG, "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    hub_items = sorted(src["matches"], key=match_order)
    # matchs des prochains jours (jour de Paris > aujourd'hui) : listés sur le hub pour que chaque page soit liée et explorable
    upcoming = [m for m in reg.values() if paris_day(m) > datetime.fromisoformat(today).date() and m["state"] in ("pre", "off")]
    ytd = datetime.fromisoformat(today).date() - timedelta(days=1)
    now_ms = datetime.now(timezone.utc).timestamp() * 1000
    yday = []
    for m in reg.values():             # matchs d'hier (registre) : page « Hier » du hub ; un match resté « en direct » plus de 4 h est terminé
        if paris_day(m) != ytd:
            continue
        if m["state"] == "in" and m.get("h") is not None and m.get("a") is not None \
                and now_ms - datetime.fromisoformat(m["start"].replace("Z", "+00:00")).timestamp() * 1000 > 4 * 36e5:
            m = {**m, "state": "post"}
        yday.append(m)
    try:                               # date de la dernière donnée (ne change que si les matchs changent : pas de commit inutile)
        gen_ms = datetime.fromisoformat(src["generated"].replace("Z", "+00:00")).timestamp() * 1000
    except Exception:
        gen_ms = 0
    for l in LANG_ORDER:
        out = "matchs-du-jour.html" if l == "fr" else os.path.join(l, "matchs-du-jour.html")
        open(out, "w", encoding="utf-8").write(fixlogo(build_hub(hub_items, today, upcoming, l, sorted(others, key=others_order), yday, gen_ms), l))

    inject_tv_programme(hub_items, today)

    # lastmod : jamais dans le futur (un match de dans 5 jours est « vu » aujourd'hui)
    urls = [(f"{SITE}{prefix(l)}/matchs-du-jour.html", today) for l in LANG_ORDER]
    for m in sorted(reg.values(), key=lambda x: x["start"]):
        if m["id"] in DUP:   # les doublons ne vont pas dans le sitemap
            continue
        for l in LANG_ORDER:
            if l == "fr" or in_window(m, today):
                # page encore « vivante » (hier, aujourd'hui, demain : score, statut, derniers résultats) : lastmod = aujourd'hui ; sinon date du match
                near = abs((paris_day(m) - datetime.fromisoformat(today).date()).days) <= 1
                urls.append((f"{SITE}{prefix(l)}/{DIR}/{page_name(m)}.html", today if near else min(m["start"][:10], today)))
    with open("sitemap-matchs.xml", "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u, lm in urls:
            f.write(f"  <url><loc>{u}</loc><lastmod>{max(lm, today) if u.endswith('jour.html') else lm}</lastmod></url>\n")
        f.write("</urlset>\n")
    n_pages = sum(len(v) for v in keep.values())
    print(f"{len(reg)} matchs, {n_pages} pages match (7 langues), {len(LANG_ORDER)} hubs + sitemap-matchs.xml ; {len(new_urls)} nouvelles URL.")
    if ping and new_urls:   # cron toutes les 10 min : on ne notifie IndexNow que s'il y a de nouvelles pages
        ping_indexnow(new_urls + [f"{SITE}{prefix(l)}/matchs-du-jour.html" for l in LANG_ORDER])


if __name__ == "__main__":
    main()
