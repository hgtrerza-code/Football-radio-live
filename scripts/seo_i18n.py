# -*- coding: utf-8 -*-
"""FootLive Pro : traductions des pages SEO clubs / buteurs (français, arabe, anglais).
Utilisé par generate_seo_pages.py. Pour changer une phrase ou un nom, éditer ici puis relancer le générateur.

Contient : langues, dates, noms de compétitions / pays / groupes, noms de clubs, textes de gabarit."""
import json
import os
import re
import unicodedata

LANGS = ["fr", "ar", "en", "es", "it", "nl", "de"]
PREFIX = {"fr": "", "ar": "/ar", "en": "/en", "es": "/es", "it": "/it", "nl": "/nl", "de": "/de"}
HTML_LANG = {"fr": "fr", "ar": "ar", "en": "en", "es": "es", "it": "it", "nl": "nl", "de": "de"}
OG_LOCALE = {"fr": "fr_FR", "ar": "ar_AR", "en": "en_GB", "es": "es_ES", "it": "it_IT", "nl": "nl_NL", "de": "de_DE"}
LANG_LABEL = {"fr": "Français", "ar": "العربية", "en": "English", "es": "Español", "it": "Italiano", "nl": "Nederlands", "de": "Deutsch"}
TZNAME = {"fr": "Europe/Paris", "ar": "Africa/Casablanca", "en": "Europe/London", "es": "Europe/Madrid", "it": "Europe/Rome", "nl": "Europe/Amsterdam", "de": "Europe/Berlin"}

DAYS = {
    "fr": ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"],
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    "ar": ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"],
}
MONTHS = {
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "ar": ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
}
MONTHS_SHORT = {
    "fr": ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."],
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "ar": MONTHS["ar"],
}


def day_long(L, d):
    wd, mo = DAYS[L][d.weekday()], MONTHS[L][d.month - 1]
    if L == "es":
        return f"{wd} {d.day} de {mo}"
    if L == "de":
        return f"{wd}, {d.day}. {mo}"
    return f"{wd} {d.day} {mo}"


def day_short(L, d):
    if L == "fr":
        return f"{DAYS[L][d.weekday()][:3]}. {d.day} {MONTHS_SHORT[L][d.month - 1]}"
    if L == "nl":
        return f"{DAYS[L][d.weekday()][:2]} {d.day} {MONTHS_SHORT[L][d.month - 1]}"
    if L in ("en", "es", "it"):
        return f"{DAYS[L][d.weekday()][:3]} {d.day} {MONTHS_SHORT[L][d.month - 1]}"
    if L == "de":
        return f"{DAYS[L][d.weekday()][:2]}., {d.day}. {MONTHS_SHORT[L][d.month - 1]}"
    return f"{DAYS[L][d.weekday()]} {d.day} {MONTHS_SHORT[L][d.month - 1]}"


# ----------------------------------------------------------------------------- pluriels
# (un, deux, 3 à 10, 11 et plus)  — le français et l'anglais n'utilisent que (un, plusieurs)
PL = {
    "fr": {"win": ("victoire", "victoires"), "draw": ("nul", "nuls"), "loss": ("défaite", "défaites"),
           "goal": ("but", "buts"), "gf": ("but marqué", "buts marqués"), "ga": ("but encaissé", "buts encaissés"),
           "point": ("point", "points"), "team": ("équipe", "équipes"), "match": ("match", "matchs")},
    "en": {"win": ("win", "wins"), "draw": ("draw", "draws"), "loss": ("defeat", "defeats"),
           "goal": ("goal", "goals"), "gf": ("goal scored", "goals scored"), "ga": ("goal conceded", "goals conceded"),
           "point": ("point", "points"), "team": ("team", "teams"), "match": ("match", "matches")},
    "ar": {"win": ("انتصار واحد", "انتصاران", "انتصارات", "انتصارًا"),
           "draw": ("تعادل واحد", "تعادلان", "تعادلات", "تعادلًا"),
           "loss": ("هزيمة واحدة", "هزيمتان", "هزائم", "هزيمة"),
           "goal": ("هدف واحد", "هدفان", "أهداف", "هدفًا"),
           "gf": ("هدف مسجل", "هدفان مسجلان", "أهداف مسجلة", "هدفًا مسجلًا"),
           "ga": ("هدف مستقبل", "هدفان مستقبلان", "أهداف مستقبلة", "هدفًا مستقبلًا"),
           "point": ("نقطة واحدة", "نقطتان", "نقاط", "نقطة"),
           "team": ("فريق واحد", "فريقان", "فرق", "فريقًا"),
           "match": ("مباراة واحدة", "مباراتان", "مباريات", "مباراة")},
}


def plural(L, n, key):
    n = int(n)
    f = PL[L][key]
    if L == "ar":
        if n == 0:
            return "0 " + f[2]
        if n == 1:
            return f[0]
        if n == 2:
            return f[1]
        return f"{n} {f[2] if n <= 10 else f[3]}"
    return f"{n} {f[0] if (n == 1 or (L == 'fr' and n == 0)) else f[1]}"


def ordinal(L, n):
    n = int(n)
    if L == "fr":
        return "1er" if n == 1 else f"{n}e"
    if L == "en":
        suf = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
        return f"{n}{suf}"
    if L == "es":
        return f"{n}.º"
    if L == "it":
        return f"{n}º"
    if L == "nl":
        return f"{n}e"
    if L == "de":
        return str(n)
    return f"المركز {n}" if n != 1 else "المركز الأول"


def num(L, v, d=2):
    """Nombre décimal : virgule en français et en arabe, point en anglais."""
    s = f"{v:.{d}f}"
    return s if L == "en" else s.replace(".", ",")   # virgule partout sauf en anglais


# ----------------------------------------------------------------------------- noms de compétitions
# nom français (tel qu'écrit dans index.html) -> (anglais, arabe)
LEAGUES = {
    "Premier League": ("Premier League", "الدوري الإنجليزي الممتاز"),
    "LaLiga": ("LaLiga", "الدوري الإسباني"),
    "Bundesliga": ("Bundesliga", "الدوري الألماني"),
    "Serie A": ("Serie A", "الدوري الإيطالي"),
    "Ligue 1": ("Ligue 1", "الدوري الفرنسي"),
    "Botola Pro": ("Botola Pro (Morocco)", "البطولة المغربية"),
    "Botola Pro (Maroc)": ("Botola Pro (Morocco)", "البطولة المغربية"),
    "Liga Portugal": ("Liga Portugal", "الدوري البرتغالي"),
    "Eredivisie": ("Eredivisie", "الدوري الهولندي"),
    "Jupiler Pro League": ("Belgian Pro League", "الدوري البلجيكي"),
    "Pro League": ("Belgian Pro League", "الدوري البلجيكي"),
    "Süper Lig": ("Süper Lig", "الدوري التركي"),
    "Ligue des champions": ("Champions League", "دوري أبطال أوروبا"),
    "Europa League": ("Europa League", "الدوري الأوروبي"),
    "Conference League": ("Conference League", "دوري المؤتمر الأوروبي"),
    "Ligue des nations UEFA": ("UEFA Nations League", "دوري الأمم الأوروبية"),
    "Championnat d’Europe (Euro)": ("European Championship (Euro)", "بطولة أمم أوروبا (اليورو)"),
    "Qualifications Euro": ("Euro Qualifiers", "تصفيات اليورو"),
    "Coupe du monde": ("World Cup", "كأس العالم"),
    "Coupe du monde des clubs": ("Club World Cup", "كأس العالم للأندية"),
    "Coupe d’Afrique des nations": ("Africa Cup of Nations", "كأس الأمم الإفريقية"),
    "Ligue des champions CAF": ("CAF Champions League", "دوري أبطال إفريقيا"),
    "Copa Libertadores": ("Copa Libertadores", "كوبا ليبرتادوريس"),
    "Copa Sudamericana": ("Copa Sudamericana", "كوبا سودأمريكانا"),
    "Ligue des champions CONCACAF": ("CONCACAF Champions Cup", "دوري أبطال الكونكاكاف"),
    "Gold Cup": ("Gold Cup", "الكأس الذهبية"),
    "Ligue des champions AFC": ("AFC Champions League", "دوري أبطال آسيا"),
    "Championship (D2 anglaise)": ("EFL Championship", "التشامبيونشيب (الدرجة الثانية الإنجليزية)"),
    "League One (D3 anglaise)": ("EFL League One", "الدوري الإنجليزي الدرجة الأولى"),
    "League Two (D4 anglaise)": ("EFL League Two", "الدوري الإنجليزي الدرجة الثانية"),
    "LaLiga 2": ("LaLiga 2", "الدوري الإسباني الدرجة الثانية"),
    "2. Bundesliga": ("2. Bundesliga", "الدوري الألماني الدرجة الثانية"),
    "3. Liga": ("3. Liga", "الدوري الألماني الدرجة الثالثة"),
    "Serie B": ("Serie B", "الدوري الإيطالي الدرجة الثانية"),
    "Ligue 2": ("Ligue 2", "الدوري الفرنسي الدرجة الثانية"),
    "Super League (Grèce)": ("Greek Super League", "الدوري اليوناني الممتاز"),
    "Super League grecque": ("Greek Super League", "الدوري اليوناني الممتاز"),
    "Premier League russe": ("Russian Premier League", "الدوري الروسي الممتاز"),
    "Premier League ukrainienne": ("Ukrainian Premier League", "الدوري الأوكراني الممتاز"),
    "Bundesliga autrichienne": ("Austrian Bundesliga", "الدوري النمساوي"),
    "Super League suisse": ("Swiss Super League", "الدوري السويسري"),
    "Superligaen (Danemark)": ("Danish Superliga", "الدوري الدنماركي"),
    "Eliteserien (Norvège)": ("Eliteserien (Norway)", "الدوري النرويجي"),
    "Allsvenskan (Suède)": ("Allsvenskan (Sweden)", "الدوري السويدي"),
    "Ekstraklasa (Pologne)": ("Ekstraklasa (Poland)", "الدوري البولندي"),
    "Première ligue tchèque": ("Czech First League", "الدوري التشيكي الأول"),
    "HNL (Croatie)": ("HNL (Croatia)", "الدوري الكرواتي"),
    "SuperLiga (Serbie)": ("Serbian SuperLiga", "الدوري الصربي"),
    "Liga 1 (Roumanie)": ("Liga 1 (Romania)", "الدوري الروماني"),
    "League of Ireland": ("League of Ireland", "الدوري الأيرلندي"),
    "Ligat ha’Al (Israël)": ("Israeli Premier League", "الدوري الإسرائيلي الممتاز"),
    "FA Cup": ("FA Cup", "كأس الاتحاد الإنجليزي"),
    "Carabao Cup (EFL Cup)": ("Carabao Cup (EFL Cup)", "كأس الرابطة الإنجليزية"),
    "Community Shield": ("Community Shield", "الدرع الخيرية"),
    "Copa del Rey": ("Copa del Rey", "كأس ملك إسبانيا"),
    "Supercopa de España": ("Spanish Super Cup", "كأس السوبر الإسباني"),
    "DFB-Pokal": ("DFB-Pokal", "كأس ألمانيا"),
    "Coppa Italia": ("Coppa Italia", "كأس إيطاليا"),
    "Coupe de France": ("French Cup", "كأس فرنسا"),
    "KNVB Beker": ("KNVB Cup", "كأس هولندا"),
    "Copa do Brasil": ("Copa do Brasil", "كأس البرازيل"),
    "Brasileirão": ("Brasileirão", "الدوري البرازيلي"),
    "Brasileirão Série A": ("Brasileirão Série A", "الدوري البرازيلي الدرجة الأولى"),
    "Brasileirão Série B": ("Brasileirão Série B", "الدوري البرازيلي الدرجة الثانية"),
    "Liga Profesional (Argentine)": ("Argentine Liga Profesional", "الدوري الأرجنتيني"),
    "Liga argentine": ("Argentine Liga Profesional", "الدوري الأرجنتيني"),
    "Liga BetPlay (Colombie)": ("Colombian Liga BetPlay", "الدوري الكولومبي"),
    "Primera División (Chili)": ("Chilean Primera División", "الدوري التشيلي"),
    "Primera División (Uruguay)": ("Uruguayan Primera División", "الدوري الأوروغوياني"),
    "Primera División (Paraguay)": ("Paraguayan Primera División", "الدوري الباراغوياني"),
    "Liga 1 (Pérou)": ("Peruvian Liga 1", "الدوري البيروفي"),
    "LigaPro (Équateur)": ("Ecuadorian LigaPro", "الدوري الإكوادوري"),
    "Liga FUTVE (Venezuela)": ("Venezuelan Liga FUTVE", "الدوري الفنزويلي"),
    "Liga MX": ("Liga MX", "الدوري المكسيكي"),
    "MLS": ("MLS", "الدوري الأمريكي (MLS)"),
    "NWSL (féminin)": ("NWSL (women)", "الدوري الأمريكي للسيدات (NWSL)"),
    "Canadian Premier League": ("Canadian Premier League", "الدوري الكندي الممتاز"),
    "Premier League égyptienne": ("Egyptian Premier League", "الدوري المصري الممتاز"),
    "Ligue 1 algérienne": ("Algerian Ligue 1", "الدوري الجزائري"),
    "Ligue 1 tunisienne": ("Tunisian Ligue 1", "الدوري التونسي"),
    "Betway Premiership (Afrique du Sud)": ("South African Premiership", "الدوري الجنوب إفريقي الممتاز"),
    "Premiership sud-africaine": ("South African Premiership", "الدوري الجنوب إفريقي الممتاز"),
    "NPFL (Nigeria)": ("Nigerian NPFL", "الدوري النيجيري"),
    "Saudi Pro League": ("Saudi Pro League", "الدوري السعودي للمحترفين"),
    "UAE Pro League": ("UAE Pro League", "دوري الإمارات للمحترفين"),
    "Qatar Stars League": ("Qatar Stars League", "دوري نجوم قطر"),
    "J1 League": ("J1 League", "الدوري الياباني (J1)"),
    "K League 1": ("K League 1", "الدوري الكوري (K League 1)"),
    "Super League chinoise": ("Chinese Super League", "الدوري الصيني الممتاز"),
    "A-League": ("A-League", "الدوري الأسترالي (A-League)"),
    "Indian Super League": ("Indian Super League", "الدوري الهندي الممتاز"),
    "Liga 1 (Indonésie)": ("Indonesian Liga 1", "الدوري الإندونيسي"),
    "Thai League 1": ("Thai League 1", "الدوري التايلاندي"),
}

GROUPS = {
    "⭐ Principaux championnats": ("⭐ Top leagues", "⭐ أهم الدوريات"),
    "🏆 Compétitions européennes": ("🏆 European competitions", "🏆 البطولات الأوروبية"),
    "🌐 Monde & continents": ("🌐 World & continents", "🌐 العالم والقارات"),
    "🇪🇺 Autres championnats d’Europe": ("🇪🇺 Other European leagues", "🇪🇺 دوريات أوروبية أخرى"),
    "🏅 Coupes nationales": ("🏅 Domestic cups", "🏅 الكؤوس المحلية"),
    "🌎 Amériques": ("🌎 Americas", "🌎 الأمريكتان"),
    "🌍 Afrique": ("🌍 Africa", "🌍 إفريقيا"),
    "🌏 Asie & Océanie": ("🌏 Asia & Oceania", "🌏 آسيا وأوقيانوسيا"),
}

COUNTRIES = {
    "Afrique du Sud": ("South Africa", "جنوب إفريقيا"), "Allemagne": ("Germany", "ألمانيا"),
    "Angleterre": ("England", "إنجلترا"), "Arabie saoudite": ("Saudi Arabia", "السعودية"),
    "Argentine": ("Argentina", "الأرجنتين"), "Autriche": ("Austria", "النمسا"),
    "Belgique": ("Belgium", "بلجيكا"), "Brésil": ("Brazil", "البرازيل"),
    "Espagne": ("Spain", "إسبانيا"), "France": ("France", "فرنسا"), "Grèce": ("Greece", "اليونان"),
    "Italie": ("Italy", "إيطاليا"), "Japon": ("Japan", "اليابان"), "Maroc": ("Morocco", "المغرب"),
    "Mexique": ("Mexico", "المكسيك"), "Pays-Bas": ("Netherlands", "هولندا"), "Portugal": ("Portugal", "البرتغال"),
    "Qatar": ("Qatar", "قطر"), "Tunisie": ("Tunisia", "تونس"), "Turquie": ("Turkey", "تركيا"),
    "Ukraine": ("Ukraine", "أوكرانيا"), "Égypte": ("Egypt", "مصر"), "États-Unis": ("United States", "الولايات المتحدة"),
}

# Noms de clubs écrits en français dans index.html -> nom anglais (les autres sont déjà les noms internationaux)
CLUB_EN = {
    "FC Barcelone": "FC Barcelona", "Séville FC": "Sevilla FC", "Valence CF": "Valencia CF",
    "Naples (Napoli)": "Napoli", "Bologne": "Bologna", "Eintracht Francfort": "Eintracht Frankfurt",
    "Werder Brême": "Werder Bremen", "SC Fribourg": "SC Freiburg", "Red Bull Salzbourg": "Red Bull Salzburg",
    "Chakhtar Donetsk": "Shakhtar Donetsk", "Olympique de Marseille": "Marseille",
    "Olympique Lyonnais": "Lyon", "Chivas de Guadalajara": "Chivas Guadalajara",
}
# Clubs absents des dictionnaires du site (arabe) ou à orthographe préférée
CLUB_AR_EXTRA = {
    "FC Barcelone": "برشلونة", "Séville FC": "إشبيلية", "Valence CF": "فالنسيا", "Naples (Napoli)": "نابولي",
    "Bologne": "بولونيا", "Eintracht Francfort": "آينتراخت فرانكفورت", "Werder Brême": "فيردر بريمن",
    "SC Fribourg": "فرايبورغ", "Red Bull Salzbourg": "ريد بول سالزبورغ", "Chakhtar Donetsk": "شاختار دونيتسك",
}


def norm(s):
    s = str(s or "").lower()
    for a, b in {"ø": "o", "ł": "l", "đ": "d", "ß": "ss", "æ": "ae", "œ": "oe", "ı": "i", "ð": "d", "þ": "th"}.items():
        s = s.replace(a, b)
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


_AR = {}
MISSING = {"club": set(), "player": set()}  # noms sans traduction arabe rencontrés pendant la génération (rapport écrit par le générateur)


def _obj(src, var):
    i = src.index("var %s={" % var) + len("var %s=" % var)
    depth = 0
    for j in range(i, len(src)):
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                return json.loads(src[i:j + 1])
    return {}


def load_ar_dicts(root="."):
    """Lit les dictionnaires arabes déjà présents sur le site : noms de clubs et de joueurs (names-ar.js, teams-ar.js)."""
    if _AR:
        return _AR
    clubs, players = {}, {}
    try:
        src = open(os.path.join(root, "names-ar.js"), encoding="utf-8").read()
        clubs.update({norm(k): v for k, v in _obj(src, "C").items()})
        players.update({norm(k): v for k, v in _obj(src, "P").items()})
    except Exception:  # noqa
        pass
    for f in ("teams-ar.js", "ar/teams-ar.js"):
        try:
            src = open(os.path.join(root, f), encoding="utf-8").read()
            for m in re.finditer(r'^"([^"]+)":"([^"]+)",?\s*$', src, re.M):
                clubs[norm(m[1])] = m[2]
        except Exception:  # noqa
            pass
    for k, v in CLUB_AR_EXTRA.items():
        clubs[norm(k)] = v
    _AR["club"], _AR["player"] = clubs, players
    return _AR


def league_name(L, fr_name):
    if L == "fr":
        return fr_name
    if L in LEAGUES_X and fr_name in LEAGUES_X[L]:
        return LEAGUES_X[L][fr_name]
    t = LEAGUES.get(fr_name)
    if not t:
        return fr_name
    return t[1] if L == "ar" else t[0]


def group_name(L, fr_name):
    if L == "fr":
        return fr_name
    if L in GROUPS_X and fr_name in GROUPS_X[L]:
        return GROUPS_X[L][fr_name]
    t = GROUPS.get(fr_name)
    return fr_name if not t else (t[1] if L == "ar" else t[0])


def country_name(L, fr_name):
    if L == "fr":
        return fr_name
    if L in COUNTRIES_X and fr_name in COUNTRIES_X[L]:
        return COUNTRIES_X[L][fr_name]
    t = COUNTRIES.get(fr_name)
    return fr_name if not t else (t[1] if L == "ar" else t[0])


def club_name(L, name, root="."):
    """Nom d'un club (celui d'index.html ou celui d'ESPN) dans la langue voulue ; un nom inconnu reste inchangé."""
    if L == "fr":
        return name
    if L != "ar":   # en, es, it, nl, de : noms internationaux (anglais)
        return CLUB_EN.get(name, name)
    d = load_ar_dicts(root)["club"]
    r = d.get(norm(name)) or d.get(norm(CLUB_EN.get(name, name)))
    if not r and name:
        MISSING["club"].add(name)
    return r or name


def player_name(L, name, root="."):
    if L != "ar":
        return name
    d = load_ar_dicts(root)["player"]
    r = d.get(norm(name))
    if not r and name:
        MISSING["player"].add(name)
    return r or name


# ----------------------------------------------------------------------------- textes de gabarit
# Les clés sont identiques dans les trois langues. {x} = champs remplis par le générateur.
S = {
    "fr": {
        "home": "Accueil", "nav_scores": "Scores", "nav_clubs": "Clubs", "nav_scorers": "Buteurs",
        "brand": "⚽ FootLive Pro", "legal": "Mentions légales", "privacy": "Confidentialité", "contact": "Contact",
        "updated": "Page mise à jour le {d} {m} {y} à {t} ({tz}).", "tz": "heure de Paris",
        "nav_aria": "Navigation",
        "live_tag": "● EN DIRECT", "postponed": "Reporté",
        "club_h1": "{flag} {name} : résultats, prochain match et calendrier",
        "club_title": "{name} : résultats, prochain match et calendrier | FootLive Pro",
        "club_desc": "{name} : prochain match, derniers résultats, calendrier{sc}. Scores en direct sur FootLive Pro.",
        "and_scorers": " et meilleurs buteurs", "and_scorers_intro": " et ses meilleurs buteurs",
        "club_intro": "{name} ({country}) évolue en {league}. Retrouvez son prochain match, ses derniers résultats, son calendrier{sc}, mis à jour automatiquement par FootLive Pro. {nxt}",
        "box_live": "En direct", "box_next": "Prochain match",
        "box_none": "Aucun match annoncé dans les prochains jours", "box_none2": "Le calendrier est mis à jour automatiquement.",
        "at_tz": " à {t} ({tz})", "in_progress": " (en cours)", "in_lg": ", en {lg}",
        "next_line": "{home} – {away} le {day}{when}{lg}",
        "q_next": "Quand joue {name} ?",
        "a_next": "Le prochain match de {name} : {nxt}.",
        "a_next_none": "Aucun match de {name} n’est annoncé pour le moment ; le calendrier est mis à jour plusieurs fois par jour.",
        "q_last": "Quel est le dernier résultat de {name} ?",
        "a_last": "Dernier résultat de {name} : {m}{lg}, le {day}.",
        "a_last_none": "Aucun résultat récent n’est disponible pour {name} pour le moment.",
        "q_where": "Où regarder {name} en direct ?",
        "a_where": "Suivez le score de {name} en direct sur FootLive Pro. Les chaînes qui diffusent les matchs du jour sont indiquées sur la page Programme TV.",
        "q_top": "Qui est le meilleur buteur de {name} ?",
        "a_top": "{p} est le meilleur buteur de {name} en {lg} cette saison avec {g}.",
        "lg_default": "championnat",
        "cta_club": "▶ Suivre {name} en direct",
        "h_next": "Prochains matchs", "h_last": "Derniers résultats", "h_faq": "Questions fréquentes",
        "h_form": "Forme récente de {name}", "h_stats": "Statistiques de {name} · {lg}",
        "h_season": "Bilan de la saison de {name}", "h_scorers_club": "Meilleurs buteurs de {name}",
        "h_others": "Autres clubs · {lg}", "h_more": "Pour aller plus loin",
        "th_stat": "Statistique", "th_val": "Valeur", "th_player": "Joueur", "th_team": "Équipe",
        "th_mp": "Matchs", "th_ast": "Passes déc.", "th_goals": "Buts",
        "st_rank": "Classement", "st_gp": "Matchs joués", "st_w": "Victoires", "st_d": "Nuls", "st_l": "Défaites",
        "st_gf": "Buts marqués", "st_ga": "Buts encaissés", "st_gd": "Différence de buts", "st_pts": "Points",
        "st_ppg": "Points par match", "st_gfpg": "Buts marqués par match", "st_gapg": "Buts encaissés par match",
        "st_wr": "Taux de victoire",
        "q_rank": "Où se classe {name} ?",
        "a_rank": "{name} est {rk} de {lg} avec {pts} en {gp} ({w}, {d}, {l}), {gf} et {ga}.",
        "form_last1": "Lors de son dernier match connu", "form_lastn": "Sur ses {n} derniers matchs connus",
        "form_txt": "{deb}, {name} compte {w}, {d} et {l}, avec {gf} et {ga}.",
        "form_legend": "V = victoire, N = match nul, D = défaite. Du plus ancien au plus récent.",
        "q_form": "{name} est-il en forme ?", "R_W": "V", "R_D": "N", "R_L": "D",
        "s_rank": "{name} est {rk} de {lg}{of} avec {pts} en {gp}, soit {ppg} points par match.{band}",
        "s_of": " sur {n} équipes", "s_top": " Le club occupe le haut du classement.",
        "s_bot": " Le club se situe dans le bas du classement.", "s_mid": " Le club se situe dans le ventre mou du classement.",
        "s_gap": "{name} compte {gap} de retard sur le leader de {lg}.", "s_gap0": "{name} est à égalité de points avec le leader de {lg}.",
        "q_gap": "À combien de points {name} est-il du leader ?",
        "s_lead": "{name} est leader de {lg} avec {gap} d’avance sur son premier poursuivant.",
        "s_gfga": "Avec {gfm} buts marqués et {gam} encaissés par match, {name} présente {att} et {dfn}.",
        "att_hi": "une attaque très prolifique", "att_lo": "une attaque en difficulté", "att_mid": "une attaque dans la moyenne",
        "def_hi": "une défense solide", "def_lo": "une défense friable", "def_mid": "une défense dans la moyenne",
        "s_top_sc": "{p} a inscrit {g} sur les {gf} du club, soit {pct} % de la production offensive.",
        "more_lg": "{lg} : scores et classement", "more_tv": "Programme TV du foot", "more_today": "Matchs du jour",
        "more_stand": "Classements", "more_radio": "Radios foot en direct",
        "bt_link": "Classement des buteurs : {lg}",
        "idx_club_h1": "Clubs de football : résultats, prochain match et calendrier",
        "idx_club_title": "Clubs de football : résultats, prochain match et calendrier | FootLive Pro",
        "idx_club_desc": "Résultats, prochain match, calendrier et meilleurs buteurs de {n} grands clubs de football. Gratuit sur FootLive Pro.",
        "idx_club_p": "FootLive Pro suit {n} grands clubs du monde. Choisissez un club pour voir son prochain match, ses derniers résultats, son calendrier et ses meilleurs buteurs.",
        "idx_club_see": "Voir aussi : classements des buteurs par compétition",
        "sc_h1": "Meilleurs buteurs {name} : classement des buteurs",
        "sc_title": "Meilleurs buteurs {name} : classement des buteurs | FootLive Pro",
        "sc_desc": "Meilleurs buteurs {name} : classement des buteurs avec le nombre de buts marqués{top}. Mis à jour automatiquement sur FootLive Pro.",
        "sc_desc_top": ". {p} en tête avec {g}",
        "sc_p": "Classement des meilleurs buteurs de {name} avec le nombre de buts marqués par joueur, mis à jour automatiquement. {ans}",
        "sc_ans": "{p}{t} est en tête du classement des buteurs de {name} avec {g}.",
        "sc_ans_none": "Le classement des buteurs de {name} est mis à jour dès que les statistiques sont disponibles.",
        "sc_q1": "Qui est le meilleur buteur de {name} ?",
        "sc_q2": "Comment est calculé le classement des buteurs ?",
        "sc_a2": "Le classement compte les buts marqués par chaque joueur dans la compétition, d’après les statistiques publiées par ESPN. Les égalités sont départagées par le nombre de passes décisives.",
        "sc_cta": "▶ Voir en direct dans l’application", "sc_na": "Classement indisponible pour le moment.",
        "sc_others": "Autres classements de buteurs", "sc_ld": "Meilleurs buteurs {name}", "sc_item": "{p} : {g}",
        "idx_sc_h1": "Meilleurs buteurs : classement par compétition",
        "idx_sc_title": "Meilleurs buteurs : classement par compétition | FootLive Pro",
        "idx_sc_desc": "Classement des meilleurs buteurs de la Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Ligue des champions et plus. Gratuit sur FootLive Pro.",
        "idx_sc_p": "Le classement des buteurs de chaque championnat et compétition européenne, avec le nombre de buts marqués, mis à jour automatiquement.",
        "idx_sc_see": "Voir aussi : résultats et calendrier des grands clubs",
        "lang_label": "Langue",
    },
    "en": {
        "home": "Home", "nav_scores": "Scores", "nav_clubs": "Clubs", "nav_scorers": "Top scorers",
        "brand": "⚽ FootLive Pro", "legal": "Legal notice", "privacy": "Privacy", "contact": "Contact",
        "updated": "Page updated on {d} {m} {y} at {t} ({tz}).", "tz": "UK time",
        "nav_aria": "Navigation",
        "live_tag": "● LIVE", "postponed": "Postponed",
        "club_h1": "{flag} {name}: results, next match and fixtures",
        "club_title": "{name}: results, next match and fixtures | FootLive Pro",
        "club_desc": "{name}: next match, latest results, fixtures{sc}. Live scores on FootLive Pro.",
        "and_scorers": " and top scorers", "and_scorers_intro": " and their top scorers",
        "club_intro": "{name} ({country}) play in the {league}. Find their next match, latest results, fixtures{sc}, updated automatically by FootLive Pro. {nxt}",
        "box_live": "Live now", "box_next": "Next match",
        "box_none": "No match announced in the coming days", "box_none2": "The fixture list is updated automatically.",
        "at_tz": " at {t} ({tz})", "in_progress": " (in progress)", "in_lg": ", in the {lg}",
        "next_line": "{home} v {away} on {day}{when}{lg}",
        "q_next": "When does {name} play next?",
        "a_next": "{name}’s next match: {nxt}.",
        "a_next_none": "No match is currently announced for {name}; the fixture list is updated several times a day.",
        "q_last": "What was {name}’s latest result?",
        "a_last": "{name}’s latest result: {m}{lg}, on {day}.",
        "a_last_none": "No recent result is available for {name} at the moment.",
        "q_where": "Where can I watch {name} live?",
        "a_where": "Follow {name}’s live score on FootLive Pro. The channels broadcasting today’s matches are listed on the TV Guide page.",
        "q_top": "Who is {name}’s top scorer?",
        "a_top": "{p} is {name}’s top scorer in the {lg} this season with {g}.",
        "lg_default": "league",
        "cta_club": "▶ Follow {name} live",
        "h_next": "Upcoming matches", "h_last": "Latest results", "h_faq": "Frequently asked questions",
        "h_form": "{name} recent form", "h_stats": "{name} statistics · {lg}",
        "h_season": "{name} season review", "h_scorers_club": "{name} top scorers",
        "h_others": "Other clubs · {lg}", "h_more": "Keep exploring",
        "th_stat": "Statistic", "th_val": "Value", "th_player": "Player", "th_team": "Team",
        "th_mp": "Apps", "th_ast": "Assists", "th_goals": "Goals",
        "st_rank": "League position", "st_gp": "Played", "st_w": "Wins", "st_d": "Draws", "st_l": "Defeats",
        "st_gf": "Goals scored", "st_ga": "Goals conceded", "st_gd": "Goal difference", "st_pts": "Points",
        "st_ppg": "Points per game", "st_gfpg": "Goals scored per game", "st_gapg": "Goals conceded per game",
        "st_wr": "Win rate",
        "q_rank": "Where is {name} in the table?",
        "a_rank": "{name} are {rk} in the {lg} with {pts} from {gp} ({w}, {d}, {l}), {gf} and {ga}.",
        "form_last1": "In their last known match", "form_lastn": "In their last {n} known matches",
        "form_txt": "{deb}, {name} have {w}, {d} and {l}, with {gf} and {ga}.",
        "form_legend": "W = win, D = draw, L = defeat. Oldest to most recent.",
        "q_form": "Is {name} in good form?", "R_W": "W", "R_D": "D", "R_L": "L",
        "s_rank": "{name} are {rk} in the {lg}{of} with {pts} from {gp}, or {ppg} points per game.{band}",
        "s_of": " out of {n} teams", "s_top": " The club is in the top third of the table.",
        "s_bot": " The club is in the bottom third of the table.", "s_mid": " The club is in mid-table.",
        "s_gap": "{name} are {gap} behind the {lg} leaders.", "s_gap0": "{name} are level on points with the {lg} leaders.",
        "q_gap": "How many points behind the leaders are {name}?",
        "s_lead": "{name} lead the {lg} by {gap} over their nearest rivals.",
        "s_gfga": "With {gfm} goals scored and {gam} conceded per game, {name} have {att} and {dfn}.",
        "att_hi": "a very prolific attack", "att_lo": "a struggling attack", "att_mid": "an average attack",
        "def_hi": "a solid defence", "def_lo": "a fragile defence", "def_mid": "an average defence",
        "s_top_sc": "{p} has scored {g} of the club’s {gf}, or {pct}% of its attacking output.",
        "more_lg": "{lg}: scores and table", "more_tv": "Football TV guide", "more_today": "Today’s matches",
        "more_stand": "League tables", "more_radio": "Live football radio",
        "bt_link": "Top scorers: {lg}",
        "idx_club_h1": "Football clubs: results, next match and fixtures",
        "idx_club_title": "Football clubs: results, next match and fixtures | FootLive Pro",
        "idx_club_desc": "Results, next match, fixtures and top scorers of {n} major football clubs. Free on FootLive Pro.",
        "idx_club_p": "FootLive Pro follows {n} major clubs around the world. Pick a club to see its next match, latest results, fixtures and top scorers.",
        "idx_club_see": "See also: top scorers by competition",
        "sc_h1": "{name} top scorers: golden boot standings",
        "sc_title": "{name} top scorers: golden boot standings | FootLive Pro",
        "sc_desc": "{name} top scorers: standings with the number of goals scored by each player{top}. Updated automatically on FootLive Pro.",
        "sc_desc_top": ". {p} leads with {g}",
        "sc_p": "Standings of the {name} top scorers with the number of goals scored by each player, updated automatically. {ans}",
        "sc_ans": "{p}{t} leads the {name} top scorers with {g}.",
        "sc_ans_none": "The {name} top scorers table is updated as soon as statistics are available.",
        "sc_q1": "Who is the {name} top scorer?",
        "sc_q2": "How are the top scorer standings calculated?",
        "sc_a2": "The standings count the goals scored by each player in the competition, based on statistics published by ESPN. Ties are broken by the number of assists.",
        "sc_cta": "▶ Watch live in the app", "sc_na": "Standings unavailable at the moment.",
        "sc_others": "Other top scorer standings", "sc_ld": "{name} top scorers", "sc_item": "{p}: {g}",
        "idx_sc_h1": "Top scorers: standings by competition",
        "idx_sc_title": "Top scorers: standings by competition | FootLive Pro",
        "idx_sc_desc": "Top scorer standings for the Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Champions League and more. Free on FootLive Pro.",
        "idx_sc_p": "The top scorers of every league and European competition, with the number of goals scored, updated automatically.",
        "idx_sc_see": "See also: results and fixtures of the biggest clubs",
        "lang_label": "Language",
    },
    "ar": {
        "home": "الرئيسية", "nav_scores": "النتائج", "nav_clubs": "الأندية", "nav_scorers": "الهدافون",
        "brand": "⚽ FootLive Pro", "legal": "الإشعار القانوني", "privacy": "الخصوصية", "contact": "اتصل بنا",
        "updated": "آخر تحديث للصفحة: {d} {m} {y} الساعة {t} ({tz}).", "tz": "بتوقيت المغرب",
        "nav_aria": "التنقل",
        "live_tag": "● مباشر", "postponed": "مؤجلة",
        "club_h1": "{flag} {name}: النتائج والمباراة القادمة وجدول المباريات",
        "club_title": "{name}: النتائج والمباراة القادمة وجدول المباريات | FootLive Pro",
        "club_desc": "{name}: موعد المباراة القادمة وآخر النتائج وجدول المباريات{sc}. نتائج مباشرة على FootLive Pro.",
        "and_scorers": " وأفضل الهدافين", "and_scorers_intro": " وأفضل هدافيه",
        "club_intro": "يلعب {name} ({country}) في {league}. تابع موعد مباراته القادمة وآخر نتائجه وجدول مبارياته{sc}، مع تحديث تلقائي من FootLive Pro. {nxt}",
        "box_live": "مباشر الآن", "box_next": "المباراة القادمة",
        "box_none": "لا توجد مباراة معلنة في الأيام القادمة", "box_none2": "يتم تحديث جدول المباريات تلقائيًا.",
        "at_tz": " الساعة {t} ({tz})", "in_progress": " (جارية الآن)", "in_lg": "، في {lg}",
        "next_line": "{home} ضد {away} يوم {day}{when}{lg}",
        "q_next": "متى يلعب {name}؟",
        "a_next": "المباراة القادمة لفريق {name}: {nxt}.",
        "a_next_none": "لا توجد حاليًا مباراة معلنة لفريق {name}؛ يتم تحديث الجدول عدة مرات في اليوم.",
        "q_last": "ما هي آخر نتيجة لفريق {name}؟",
        "a_last": "آخر نتيجة لفريق {name}: {m}{lg}، يوم {day}.",
        "a_last_none": "لا توجد نتيجة حديثة متاحة لفريق {name} في الوقت الحالي.",
        "q_where": "أين أشاهد مباراة {name} مباشرة؟",
        "a_where": "تابع نتيجة {name} مباشرة على FootLive Pro. القنوات الناقلة لمباريات اليوم مذكورة في صفحة برنامج التلفزيون.",
        "q_top": "من هو هداف {name}؟",
        "a_top": "{p} هو هداف {name} في {lg} هذا الموسم برصيد {g}.",
        "lg_default": "الدوري",
        "cta_club": "▶ تابع {name} مباشرة",
        "h_next": "المباريات القادمة", "h_last": "آخر النتائج", "h_faq": "أسئلة شائعة",
        "h_form": "مستوى {name} في الفترة الأخيرة", "h_stats": "إحصائيات {name} · {lg}",
        "h_season": "حصيلة موسم {name}", "h_scorers_club": "أفضل هدافي {name}",
        "h_others": "أندية أخرى · {lg}", "h_more": "للمزيد",
        "th_stat": "الإحصائية", "th_val": "القيمة", "th_player": "اللاعب", "th_team": "الفريق",
        "th_mp": "المباريات", "th_ast": "التمريرات الحاسمة", "th_goals": "الأهداف",
        "st_rank": "الترتيب", "st_gp": "المباريات الملعوبة", "st_w": "الانتصارات", "st_d": "التعادلات", "st_l": "الهزائم",
        "st_gf": "الأهداف المسجلة", "st_ga": "الأهداف المستقبلة", "st_gd": "فارق الأهداف", "st_pts": "النقاط",
        "st_ppg": "النقاط في المباراة", "st_gfpg": "الأهداف المسجلة في المباراة", "st_gapg": "الأهداف المستقبلة في المباراة",
        "st_wr": "نسبة الفوز",
        "q_rank": "في أي مركز يقع {name}؟",
        "a_rank": "يحتل {name} {rk} في {lg} برصيد {pts} في {gp} ({w}، {d}، {l})، مع {gf} و{ga}.",
        "form_last1": "في آخر مباراة معروفة", "form_lastn": "في آخر {n} مباريات معروفة",
        "form_txt": "{deb}، حقق {name} {w}، و{d}، و{l}، مع {gf} و{ga}.",
        "form_legend": "ف = فوز، ت = تعادل، خ = خسارة. من الأقدم إلى الأحدث.",
        "q_form": "هل {name} في حالة جيدة؟", "R_W": "ف", "R_D": "ت", "R_L": "خ",
        "s_rank": "يحتل {name} {rk} في {lg}{of} برصيد {pts} في {gp}، أي بمعدل {ppg} نقطة في المباراة.{band}",
        "s_of": " من أصل {n} فريقًا", "s_top": " يتواجد النادي في مقدمة الترتيب.",
        "s_bot": " يتواجد النادي في أسفل الترتيب.", "s_mid": " يتواجد النادي في منتصف الترتيب.",
        "s_gap": "يتأخر {name} بفارق {gap} عن متصدر {lg}.", "s_gap0": "يتساوى {name} في النقاط مع متصدر {lg}.",
        "q_gap": "بكم نقطة يتأخر {name} عن المتصدر؟",
        "s_lead": "يتصدر {name} {lg} بفارق {gap} عن أقرب ملاحقيه.",
        "s_gfga": "بمعدل {gfm} هدف مسجل و{gam} هدف مستقبل في المباراة، يقدم {name} {att} و{dfn}.",
        "att_hi": "هجومًا غزيرًا بالأهداف", "att_lo": "هجومًا يعاني", "att_mid": "هجومًا في المتوسط",
        "def_hi": "دفاعًا صلبًا", "def_lo": "دفاعًا هشًّا", "def_mid": "دفاعًا في المتوسط",
        "s_top_sc": "سجل {p} {g} من أصل {gf} هدفًا للنادي، أي {pct}٪ من إنتاجه الهجومي.",
        "more_lg": "{lg}: النتائج والترتيب", "more_tv": "برنامج مباريات كرة القدم على التلفزيون", "more_today": "مباريات اليوم",
        "more_stand": "جداول الترتيب", "more_radio": "إذاعات كرة القدم مباشرة",
        "bt_link": "ترتيب الهدافين: {lg}",
        "idx_club_h1": "أندية كرة القدم: النتائج والمباراة القادمة وجدول المباريات",
        "idx_club_title": "أندية كرة القدم: النتائج والمباراة القادمة وجدول المباريات | FootLive Pro",
        "idx_club_desc": "نتائج وموعد المباراة القادمة وجدول المباريات وأفضل الهدافين لـ {n} من أكبر أندية كرة القدم. مجانًا على FootLive Pro.",
        "idx_club_p": "يتابع FootLive Pro {n} من أكبر أندية العالم. اختر نادييًا لمعرفة موعد مباراته القادمة وآخر نتائجه وجدول مبارياته وأفضل هدافيه.",
        "idx_club_see": "اطلع أيضًا على: ترتيب الهدافين في كل بطولة",
        "sc_h1": "هدافو {name}: ترتيب أفضل الهدافين",
        "sc_title": "هدافو {name}: ترتيب أفضل الهدافين | FootLive Pro",
        "sc_desc": "هدافو {name}: ترتيب أفضل الهدافين مع عدد الأهداف التي سجلها كل لاعب{top}. تحديث تلقائي على FootLive Pro.",
        "sc_desc_top": ". {p} في الصدارة برصيد {g}",
        "sc_p": "ترتيب أفضل هدافي {name} مع عدد الأهداف التي سجلها كل لاعب، يتم تحديثه تلقائيًا. {ans}",
        "sc_ans": "يتصدر {p}{t} ترتيب هدافي {name} برصيد {g}.",
        "sc_ans_none": "يتم تحديث ترتيب هدافي {name} بمجرد توفر الإحصائيات.",
        "sc_q1": "من هو هداف {name}؟",
        "sc_q2": "كيف يتم احتساب ترتيب الهدافين؟",
        "sc_a2": "يحتسب الترتيب الأهداف التي سجلها كل لاعب في البطولة وفق الإحصائيات المنشورة من ESPN. وعند التساوي يُفصل بعدد التمريرات الحاسمة.",
        "sc_cta": "▶ تابع مباشرة في التطبيق", "sc_na": "الترتيب غير متاح حاليًا.",
        "sc_others": "ترتيب هدافين آخر", "sc_ld": "هدافو {name}", "sc_item": "{p}: {g}",
        "idx_sc_h1": "أفضل الهدافين: الترتيب حسب البطولة",
        "idx_sc_title": "أفضل الهدافين: الترتيب حسب البطولة | FootLive Pro",
        "idx_sc_desc": "ترتيب أفضل الهدافين في الدوري الإنجليزي والإسباني والإيطالي والألماني والفرنسي ودوري أبطال أوروبا وغيرها. مجانًا على FootLive Pro.",
        "idx_sc_p": "ترتيب الهدافين في كل دوري وبطولة أوروبية مع عدد الأهداف المسجلة، يتم تحديثه تلقائيًا.",
        "idx_sc_see": "اطلع أيضًا على: نتائج وجدول مباريات أكبر الأندية",
        "lang_label": "اللغة",
    },
}
S["ar"]["idx_club_p"] = "يتابع FootLive Pro {n} من أكبر أندية العالم. اختر ناديًا لمعرفة موعد مباراته القادمة وآخر نتائجه وجدول مبارياته وأفضل هدافيه."


# ============================================================================= es / it / nl / de
# Jours et mois
DAYS.update({
    "es": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"],
    "it": ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"],
    "nl": ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"],
    "de": ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
})
MONTHS.update({
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
    "it": ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
    "nl": ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
})
MONTHS_SHORT.update({
    "es": ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sept.", "oct.", "nov.", "dic."],
    "it": ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"],
    "nl": ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"],
    "de": ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."],
})

# Pluriels (singulier, pluriel)
PL.update({
    "es": {"win": ("victoria", "victorias"), "draw": ("empate", "empates"), "loss": ("derrota", "derrotas"),
           "goal": ("gol", "goles"), "gf": ("gol a favor", "goles a favor"), "ga": ("gol en contra", "goles en contra"),
           "point": ("punto", "puntos"), "team": ("equipo", "equipos"), "match": ("partido", "partidos")},
    "it": {"win": ("vittoria", "vittorie"), "draw": ("pareggio", "pareggi"), "loss": ("sconfitta", "sconfitte"),
           "goal": ("gol", "gol"), "gf": ("gol fatto", "gol fatti"), "ga": ("gol subito", "gol subiti"),
           "point": ("punto", "punti"), "team": ("squadra", "squadre"), "match": ("partita", "partite")},
    "nl": {"win": ("overwinning", "overwinningen"), "draw": ("gelijkspel", "gelijke spelen"), "loss": ("nederlaag", "nederlagen"),
           "goal": ("doelpunt", "doelpunten"), "gf": ("doelpunt voor", "doelpunten voor"), "ga": ("doelpunt tegen", "doelpunten tegen"),
           "point": ("punt", "punten"), "team": ("team", "teams"), "match": ("wedstrijd", "wedstrijden")},
    "de": {"win": ("Sieg", "Siege"), "draw": ("Unentschieden", "Unentschieden"), "loss": ("Niederlage", "Niederlagen"),
           "goal": ("Tor", "Tore"), "gf": ("erzieltes Tor", "erzielte Tore"), "ga": ("Gegentor", "Gegentore"),
           "point": ("Punkt", "Punkte"), "team": ("Team", "Teams"), "match": ("Spiel", "Spiele")},
})

# Compétitions : seules les différences avec l'anglais sont listées (le reste garde le nom anglais / international).
_LX = {  # nom français : (es, it, nl, de)
    "Ligue des champions": ("Liga de Campeones", "Champions League", "Champions League", "Champions League"),
    "Europa League": ("Liga Europa", "Europa League", "Europa League", "Europa League"),
    "Conference League": ("Liga Conferencia", "Conference League", "Conference League", "Conference League"),
    "Ligue des nations UEFA": ("Liga de Naciones de la UEFA", "UEFA Nations League", "UEFA Nations League", "UEFA Nations League"),
    "Championnat d’Europe (Euro)": ("Eurocopa", "Campionato europeo (Euro)", "Europees kampioenschap (EK)", "Europameisterschaft (EM)"),
    "Qualifications Euro": ("Clasificación para la Eurocopa", "Qualificazioni agli Europei", "EK-kwalificatie", "EM-Qualifikation"),
    "Coupe du monde": ("Copa Mundial", "Coppa del Mondo", "Wereldkampioenschap (WK)", "Weltmeisterschaft"),
    "Coupe du monde des clubs": ("Mundial de Clubes", "Mondiale per club", "WK voor clubteams", "Klub-Weltmeisterschaft"),
    "Coupe d’Afrique des nations": ("Copa Africana de Naciones", "Coppa d’Africa", "Afrika Cup", "Afrika-Cup"),
    "Gold Cup": ("Copa Oro", "Gold Cup", "Gold Cup", "Gold Cup"),
    "Botola Pro": ("Botola Pro (Marruecos)", "Botola Pro (Marocco)", "Botola Pro (Marokko)", "Botola Pro (Marokko)"),
    "Botola Pro (Maroc)": ("Botola Pro (Marruecos)", "Botola Pro (Marocco)", "Botola Pro (Marokko)", "Botola Pro (Marokko)"),
    "Jupiler Pro League": ("Liga belga", "Pro League belga", "Belgische Pro League", "belgische Pro League"),
    "Pro League": ("Liga belga", "Pro League belga", "Belgische Pro League", "belgische Pro League"),
    "Championship (D2 anglaise)": ("Championship (2.ª división inglesa)", "Championship (seconda divisione inglese)", "Championship (Engelse tweede divisie)", "Championship (zweite englische Liga)"),
    "Carabao Cup (EFL Cup)": ("Copa de la Liga inglesa (EFL Cup)", "Coppa di Lega inglese (EFL Cup)", "Engelse League Cup (EFL Cup)", "englischer Ligapokal (EFL Cup)"),
    "Copa del Rey": ("Copa del Rey", "Coppa del Re", "Copa del Rey", "Copa del Rey"),
    "Supercopa de España": ("Supercopa de España", "Supercoppa di Spagna", "Spaanse Supercup", "Spanischer Supercup"),
    "DFB-Pokal": ("Copa de Alemania", "Coppa di Germania", "DFB-Pokal", "DFB-Pokal"),
    "Coppa Italia": ("Copa de Italia", "Coppa Italia", "Italiaanse beker", "Coppa Italia"),
    "Coupe de France": ("Copa de Francia", "Coppa di Francia", "Franse beker", "Französischer Pokal"),
    "KNVB Beker": ("Copa de los Países Bajos", "Coppa d’Olanda", "KNVB Beker", "niederländischer Pokal (KNVB-Pokal)"),
    "Copa do Brasil": ("Copa de Brasil", "Coppa del Brasile", "Braziliaanse beker", "Copa do Brasil"),
}
LEAGUES_X = {l: {k: v[i] for k, v in _LX.items()} for i, l in enumerate(("es", "it", "nl", "de"))}

_GX = {  # (es, it, nl, de)
    "⭐ Principaux championnats": ("⭐ Principales ligas", "⭐ Principali campionati", "⭐ Topcompetities", "⭐ Top-Ligen"),
    "🏆 Compétitions européennes": ("🏆 Competiciones europeas", "🏆 Competizioni europee", "🏆 Europese competities", "🏆 Europäische Wettbewerbe"),
    "🌐 Monde & continents": ("🌐 Mundo y continentes", "🌐 Mondo e continenti", "🌐 Wereld en continenten", "🌐 Welt und Kontinente"),
    "🇪🇺 Autres championnats d’Europe": ("🇪🇺 Otras ligas europeas", "🇪🇺 Altri campionati europei", "🇪🇺 Andere Europese competities", "🇪🇺 Weitere europäische Ligen"),
    "🏅 Coupes nationales": ("🏅 Copas nacionales", "🏅 Coppe nazionali", "🏅 Nationale bekers", "🏅 Nationale Pokale"),
    "🌎 Amériques": ("🌎 América", "🌎 Americhe", "🌎 Amerika", "🌎 Amerika"),
    "🌍 Afrique": ("🌍 África", "🌍 Africa", "🌍 Afrika", "🌍 Afrika"),
    "🌏 Asie & Océanie": ("🌏 Asia y Oceanía", "🌏 Asia e Oceania", "🌏 Azië en Oceanië", "🌏 Asien und Ozeanien"),
}
GROUPS_X = {l: {k: v[i] for k, v in _GX.items()} for i, l in enumerate(("es", "it", "nl", "de"))}

_CX = {  # (es, it, nl, de)
    "Afrique du Sud": ("Sudáfrica", "Sudafrica", "Zuid-Afrika", "Südafrika"),
    "Allemagne": ("Alemania", "Germania", "Duitsland", "Deutschland"),
    "Angleterre": ("Inglaterra", "Inghilterra", "Engeland", "England"),
    "Arabie saoudite": ("Arabia Saudita", "Arabia Saudita", "Saoedi-Arabië", "Saudi-Arabien"),
    "Argentine": ("Argentina", "Argentina", "Argentinië", "Argentinien"),
    "Autriche": ("Austria", "Austria", "Oostenrijk", "Österreich"),
    "Belgique": ("Bélgica", "Belgio", "België", "Belgien"),
    "Brésil": ("Brasil", "Brasile", "Brazilië", "Brasilien"),
    "Espagne": ("España", "Spagna", "Spanje", "Spanien"),
    "France": ("Francia", "Francia", "Frankrijk", "Frankreich"),
    "Grèce": ("Grecia", "Grecia", "Griekenland", "Griechenland"),
    "Italie": ("Italia", "Italia", "Italië", "Italien"),
    "Japon": ("Japón", "Giappone", "Japan", "Japan"),
    "Maroc": ("Marruecos", "Marocco", "Marokko", "Marokko"),
    "Mexique": ("México", "Messico", "Mexico", "Mexiko"),
    "Pays-Bas": ("Países Bajos", "Paesi Bassi", "Nederland", "Niederlande"),
    "Portugal": ("Portugal", "Portogallo", "Portugal", "Portugal"),
    "Qatar": ("Catar", "Qatar", "Qatar", "Katar"),
    "Tunisie": ("Túnez", "Tunisia", "Tunesië", "Tunesien"),
    "Turquie": ("Turquía", "Turchia", "Turkije", "Türkei"),
    "Ukraine": ("Ucrania", "Ucraina", "Oekraïne", "Ukraine"),
    "Égypte": ("Egipto", "Egitto", "Egypte", "Ägypten"),
    "États-Unis": ("Estados Unidos", "Stati Uniti", "Verenigde Staten", "USA"),
}
COUNTRIES_X = {l: {k: v[i] for k, v in _CX.items()} for i, l in enumerate(("es", "it", "nl", "de"))}

# Textes de gabarit
S["es"] = {
    "home": "Inicio", "nav_scores": "Resultados", "nav_clubs": "Clubes", "nav_scorers": "Goleadores",
    "brand": "⚽ FootLive Pro", "legal": "Aviso legal", "privacy": "Privacidad", "contact": "Contacto",
    "updated": "Página actualizada el {d} de {m} de {y} a las {t} ({tz}).", "tz": "hora de Madrid",
    "nav_aria": "Navegación",
    "live_tag": "● EN VIVO", "postponed": "Aplazado",
    "club_h1": "{flag} {name}: resultados, próximo partido y calendario",
    "club_title": "{name}: resultados, próximo partido y calendario | FootLive Pro",
    "club_desc": "{name}: próximo partido, últimos resultados, calendario{sc}. Resultados en directo en FootLive Pro.",
    "and_scorers": " y máximos goleadores", "and_scorers_intro": " y sus máximos goleadores",
    "club_intro": "{name} ({country}) juega en {league}. Consulta su próximo partido, sus últimos resultados, su calendario{sc}, actualizados automáticamente por FootLive Pro. {nxt}",
    "box_live": "En directo", "box_next": "Próximo partido",
    "box_none": "Ningún partido anunciado en los próximos días", "box_none2": "El calendario se actualiza automáticamente.",
    "at_tz": " a las {t} ({tz})", "in_progress": " (en juego)", "in_lg": ", en {lg}",
    "next_line": "{home} – {away} el {day}{when}{lg}",
    "q_next": "¿Cuándo juega {name}?",
    "a_next": "El próximo partido de {name}: {nxt}.",
    "a_next_none": "Por ahora no hay ningún partido anunciado de {name}; el calendario se actualiza varias veces al día.",
    "q_last": "¿Cuál fue el último resultado de {name}?",
    "a_last": "Último resultado de {name}: {m}{lg}, el {day}.",
    "a_last_none": "Por ahora no hay ningún resultado reciente de {name}.",
    "q_where": "¿Dónde ver a {name} en directo?",
    "a_where": "Sigue el marcador de {name} en directo en FootLive Pro. Los canales que emiten los partidos del día figuran en la página Programación de TV.",
    "q_top": "¿Quién es el máximo goleador de {name}?",
    "a_top": "{p} es el máximo goleador de {name} en {lg} esta temporada con {g}.",
    "lg_default": "la liga",
    "cta_club": "▶ Seguir a {name} en directo",
    "h_next": "Próximos partidos", "h_last": "Últimos resultados", "h_faq": "Preguntas frecuentes",
    "h_form": "Forma reciente de {name}", "h_stats": "Estadísticas de {name} · {lg}",
    "h_season": "Balance de la temporada de {name}", "h_scorers_club": "Máximos goleadores de {name}",
    "h_others": "Otros clubes · {lg}", "h_more": "Para saber más",
    "th_stat": "Estadística", "th_val": "Valor", "th_player": "Jugador", "th_team": "Equipo",
    "th_mp": "Partidos", "th_ast": "Asistencias", "th_goals": "Goles",
    "st_rank": "Clasificación", "st_gp": "Partidos jugados", "st_w": "Victorias", "st_d": "Empates", "st_l": "Derrotas",
    "st_gf": "Goles a favor", "st_ga": "Goles en contra", "st_gd": "Diferencia de goles", "st_pts": "Puntos",
    "st_ppg": "Puntos por partido", "st_gfpg": "Goles a favor por partido", "st_gapg": "Goles en contra por partido",
    "st_wr": "Porcentaje de victorias",
    "q_rank": "¿En qué posición está {name}?",
    "a_rank": "{name} es {rk} en {lg} con {pts} en {gp} ({w}, {d}, {l}), {gf} y {ga}.",
    "form_last1": "En su último partido conocido", "form_lastn": "En sus últimos {n} partidos conocidos",
    "form_txt": "{deb}, {name} suma {w}, {d} y {l}, con {gf} y {ga}.",
    "form_legend": "G = ganado, E = empatado, P = perdido. Del más antiguo al más reciente.",
    "q_form": "¿Está {name} en buena forma?", "R_W": "G", "R_D": "E", "R_L": "P",
    "s_rank": "{name} es {rk} en {lg}{of} con {pts} en {gp}, es decir, {ppg} puntos por partido.{band}",
    "s_of": " de {n} equipos", "s_top": " El club ocupa los puestos altos de la tabla.",
    "s_bot": " El club está en la parte baja de la tabla.", "s_mid": " El club está en la zona media de la tabla.",
    "s_gap": "{name} está a {gap} del líder de {lg}.", "s_gap0": "{name} está igualado a puntos con el líder de {lg}.",
    "q_gap": "¿A cuántos puntos del líder está {name}?",
    "s_lead": "{name} lidera {lg} con {gap} de ventaja sobre su perseguidor más cercano.",
    "s_gfga": "Con {gfm} goles a favor y {gam} en contra por partido, {name} presenta {att} y {dfn}.",
    "att_hi": "un ataque muy goleador", "att_lo": "un ataque con problemas", "att_mid": "un ataque en la media",
    "def_hi": "una defensa sólida", "def_lo": "una defensa frágil", "def_mid": "una defensa en la media",
    "s_top_sc": "{p} ha marcado {g} de los {gf} del club, el {pct} % de su producción ofensiva.",
    "more_lg": "{lg}: resultados y clasificación", "more_tv": "Fútbol en TV: programación", "more_today": "Partidos de hoy",
    "more_stand": "Clasificaciones", "more_radio": "Radios de fútbol en directo",
    "bt_link": "Máximos goleadores: {lg}",
    "idx_club_h1": "Clubes de fútbol: resultados, próximo partido y calendario",
    "idx_club_title": "Clubes de fútbol: resultados, próximo partido y calendario | FootLive Pro",
    "idx_club_desc": "Resultados, próximo partido, calendario y máximos goleadores de {n} grandes clubes de fútbol. Gratis en FootLive Pro.",
    "idx_club_p": "FootLive Pro sigue a {n} grandes clubes del mundo. Elige un club para ver su próximo partido, sus últimos resultados, su calendario y sus máximos goleadores.",
    "idx_club_see": "Mira también: clasificaciones de goleadores por competición",
    "sc_h1": "Máximos goleadores de {name}: clasificación de goleadores",
    "sc_title": "Máximos goleadores de {name}: clasificación de goleadores | FootLive Pro",
    "sc_desc": "Máximos goleadores de {name}: clasificación con los goles marcados por cada jugador{top}. Actualizada automáticamente en FootLive Pro.",
    "sc_desc_top": ". {p} lidera con {g}",
    "sc_p": "Clasificación de los máximos goleadores de {name} con los goles marcados por cada jugador, actualizada automáticamente. {ans}",
    "sc_ans": "{p}{t} lidera la clasificación de goleadores de {name} con {g}.",
    "sc_ans_none": "La clasificación de goleadores de {name} se actualiza en cuanto hay estadísticas disponibles.",
    "sc_q1": "¿Quién es el máximo goleador de {name}?",
    "sc_q2": "¿Cómo se calcula la clasificación de goleadores?",
    "sc_a2": "La clasificación cuenta los goles marcados por cada jugador en la competición, según las estadísticas publicadas por ESPN. Los empates se deciden por el número de asistencias.",
    "sc_cta": "▶ Ver en directo en la aplicación", "sc_na": "Clasificación no disponible por ahora.",
    "sc_others": "Otras clasificaciones de goleadores", "sc_ld": "Máximos goleadores de {name}", "sc_item": "{p}: {g}",
    "idx_sc_h1": "Máximos goleadores: clasificación por competición",
    "idx_sc_title": "Máximos goleadores: clasificación por competición | FootLive Pro",
    "idx_sc_desc": "Clasificación de máximos goleadores de la Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Liga de Campeones y más. Gratis en FootLive Pro.",
    "idx_sc_p": "Los máximos goleadores de cada liga y competición europea, con los goles marcados, actualizados automáticamente.",
    "idx_sc_see": "Mira también: resultados y calendario de los grandes clubes",
    "lang_label": "Idioma",
}

S["it"] = {
    "home": "Home", "nav_scores": "Risultati", "nav_clubs": "Club", "nav_scorers": "Marcatori",
    "brand": "⚽ FootLive Pro", "legal": "Note legali", "privacy": "Privacy", "contact": "Contatti",
    "updated": "Pagina aggiornata il {d} {m} {y} alle {t} ({tz}).", "tz": "ora di Roma",
    "nav_aria": "Navigazione",
    "live_tag": "● LIVE", "postponed": "Rinviata",
    "club_h1": "{flag} {name}: risultati, prossima partita e calendario",
    "club_title": "{name}: risultati, prossima partita e calendario | FootLive Pro",
    "club_desc": "{name}: prossima partita, ultimi risultati, calendario{sc}. Risultati in diretta su FootLive Pro.",
    "and_scorers": " e migliori marcatori", "and_scorers_intro": " e i suoi migliori marcatori",
    "club_intro": "{name} ({country}) gioca in {league}. Trova la sua prossima partita, i suoi ultimi risultati, il suo calendario{sc}, aggiornati automaticamente da FootLive Pro. {nxt}",
    "box_live": "In diretta", "box_next": "Prossima partita",
    "box_none": "Nessuna partita annunciata nei prossimi giorni", "box_none2": "Il calendario si aggiorna automaticamente.",
    "at_tz": " alle {t} ({tz})", "in_progress": " (in corso)", "in_lg": ", in {lg}",
    "next_line": "{home} – {away} {day}{when}{lg}",
    "q_next": "Quando gioca {name}?",
    "a_next": "La prossima partita di {name}: {nxt}.",
    "a_next_none": "Al momento non è annunciata nessuna partita di {name}; il calendario viene aggiornato più volte al giorno.",
    "q_last": "Qual è l’ultimo risultato di {name}?",
    "a_last": "Ultimo risultato di {name}: {m}{lg}, {day}.",
    "a_last_none": "Al momento non ci sono risultati recenti per {name}.",
    "q_where": "Dove vedere {name} in diretta?",
    "a_where": "Segui il punteggio di {name} in diretta su FootLive Pro. I canali che trasmettono le partite del giorno sono indicati nella pagina Programmi TV.",
    "q_top": "Chi è il miglior marcatore di {name}?",
    "a_top": "{p} è il miglior marcatore di {name} in {lg} in questa stagione con {g}.",
    "lg_default": "campionato",
    "cta_club": "▶ Segui {name} in diretta",
    "h_next": "Prossime partite", "h_last": "Ultimi risultati", "h_faq": "Domande frequenti",
    "h_form": "Forma recente di {name}", "h_stats": "Statistiche di {name} · {lg}",
    "h_season": "Bilancio della stagione di {name}", "h_scorers_club": "Migliori marcatori di {name}",
    "h_others": "Altri club · {lg}", "h_more": "Per approfondire",
    "th_stat": "Statistica", "th_val": "Valore", "th_player": "Giocatore", "th_team": "Squadra",
    "th_mp": "Presenze", "th_ast": "Assist", "th_goals": "Gol",
    "st_rank": "Posizione", "st_gp": "Partite giocate", "st_w": "Vittorie", "st_d": "Pareggi", "st_l": "Sconfitte",
    "st_gf": "Gol fatti", "st_ga": "Gol subiti", "st_gd": "Differenza reti", "st_pts": "Punti",
    "st_ppg": "Punti a partita", "st_gfpg": "Gol fatti a partita", "st_gapg": "Gol subiti a partita",
    "st_wr": "Percentuale di vittorie",
    "q_rank": "In che posizione è {name}?",
    "a_rank": "{name} è {rk} in {lg} con {pts} in {gp} ({w}, {d}, {l}), {gf} e {ga}.",
    "form_last1": "Nell’ultima partita nota", "form_lastn": "Nelle ultime {n} partite note",
    "form_txt": "{deb}, {name} ha {w}, {d} e {l}, con {gf} e {ga}.",
    "form_legend": "V = vittoria, N = pareggio, P = sconfitta. Dalla più vecchia alla più recente.",
    "q_form": "{name} è in buona forma?", "R_W": "V", "R_D": "N", "R_L": "P",
    "s_rank": "{name} è {rk} in {lg}{of} con {pts} in {gp}, ovvero {ppg} punti a partita.{band}",
    "s_of": " su {n} squadre", "s_top": " Il club occupa la parte alta della classifica.",
    "s_bot": " Il club si trova nella parte bassa della classifica.", "s_mid": " Il club si trova a metà classifica.",
    "s_gap": "{name} ha {gap} di ritardo dalla capolista di {lg}.", "s_gap0": "{name} è a pari punti con la capolista di {lg}.",
    "q_gap": "Quanti punti di ritardo ha {name} dalla capolista?",
    "s_lead": "{name} è in testa a {lg} con {gap} di vantaggio sulla seconda.",
    "s_gfga": "Con {gfm} gol fatti e {gam} subiti a partita, {name} ha {att} e {dfn}.",
    "att_hi": "un attacco molto prolifico", "att_lo": "un attacco in difficoltà", "att_mid": "un attacco nella media",
    "def_hi": "una difesa solida", "def_lo": "una difesa fragile", "def_mid": "una difesa nella media",
    "s_top_sc": "{p} ha segnato {g} dei {gf} gol del club, il {pct}% della sua produzione offensiva.",
    "more_lg": "{lg}: risultati e classifica", "more_tv": "Calcio in TV: programmi", "more_today": "Partite di oggi",
    "more_stand": "Classifiche", "more_radio": "Radio calcio in diretta",
    "bt_link": "Classifica marcatori: {lg}",
    "idx_club_h1": "Club di calcio: risultati, prossima partita e calendario",
    "idx_club_title": "Club di calcio: risultati, prossima partita e calendario | FootLive Pro",
    "idx_club_desc": "Risultati, prossima partita, calendario e migliori marcatori di {n} grandi club di calcio. Gratis su FootLive Pro.",
    "idx_club_p": "FootLive Pro segue {n} grandi club del mondo. Scegli un club per vedere la prossima partita, gli ultimi risultati, il calendario e i migliori marcatori.",
    "idx_club_see": "Vedi anche: classifiche marcatori per competizione",
    "sc_h1": "Marcatori {name}: classifica dei cannonieri",
    "sc_title": "Marcatori {name}: classifica dei cannonieri | FootLive Pro",
    "sc_desc": "Marcatori {name}: classifica con i gol segnati da ogni giocatore{top}. Aggiornata automaticamente su FootLive Pro.",
    "sc_desc_top": ". {p} in testa con {g}",
    "sc_p": "Classifica dei migliori marcatori di {name} con i gol segnati da ogni giocatore, aggiornata automaticamente. {ans}",
    "sc_ans": "{p}{t} è in testa alla classifica marcatori di {name} con {g}.",
    "sc_ans_none": "La classifica marcatori di {name} viene aggiornata non appena sono disponibili le statistiche.",
    "sc_q1": "Chi è il miglior marcatore di {name}?",
    "sc_q2": "Come viene calcolata la classifica marcatori?",
    "sc_a2": "La classifica conta i gol segnati da ogni giocatore nella competizione, in base alle statistiche pubblicate da ESPN. In caso di parità decide il numero di assist.",
    "sc_cta": "▶ Guarda in diretta nell’app", "sc_na": "Classifica non disponibile al momento.",
    "sc_others": "Altre classifiche marcatori", "sc_ld": "Marcatori {name}", "sc_item": "{p}: {g}",
    "idx_sc_h1": "Migliori marcatori: classifica per competizione",
    "idx_sc_title": "Migliori marcatori: classifica per competizione | FootLive Pro",
    "idx_sc_desc": "Classifica dei migliori marcatori di Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Champions League e altro. Gratis su FootLive Pro.",
    "idx_sc_p": "I migliori marcatori di ogni campionato e competizione europea, con i gol segnati, aggiornati automaticamente.",
    "idx_sc_see": "Vedi anche: risultati e calendario dei grandi club",
    "lang_label": "Lingua",
}

S["nl"] = {
    "home": "Home", "nav_scores": "Uitslagen", "nav_clubs": "Clubs", "nav_scorers": "Topscorers",
    "brand": "⚽ FootLive Pro", "legal": "Juridische informatie", "privacy": "Privacy", "contact": "Contact",
    "updated": "Pagina bijgewerkt op {d} {m} {y} om {t} ({tz}).", "tz": "Amsterdamse tijd",
    "nav_aria": "Navigatie",
    "live_tag": "● LIVE", "postponed": "Uitgesteld",
    "club_h1": "{flag} {name}: uitslagen, volgende wedstrijd en speelschema",
    "club_title": "{name}: uitslagen, volgende wedstrijd en speelschema | FootLive Pro",
    "club_desc": "{name}: volgende wedstrijd, laatste uitslagen, speelschema{sc}. Live scores op FootLive Pro.",
    "and_scorers": " en topscorers", "and_scorers_intro": " en de topscorers",
    "club_intro": "{name} ({country}) speelt in de {league}. Bekijk de volgende wedstrijd, de laatste uitslagen, het speelschema{sc}, automatisch bijgewerkt door FootLive Pro. {nxt}",
    "box_live": "Nu live", "box_next": "Volgende wedstrijd",
    "box_none": "Geen wedstrijd aangekondigd de komende dagen", "box_none2": "Het speelschema wordt automatisch bijgewerkt.",
    "at_tz": " om {t} ({tz})", "in_progress": " (bezig)", "in_lg": ", in de {lg}",
    "next_line": "{home} – {away} op {day}{when}{lg}",
    "q_next": "Wanneer speelt {name}?",
    "a_next": "De volgende wedstrijd van {name}: {nxt}.",
    "a_next_none": "Er is op dit moment geen wedstrijd van {name} aangekondigd; het speelschema wordt meerdere keren per dag bijgewerkt.",
    "q_last": "Wat was de laatste uitslag van {name}?",
    "a_last": "Laatste uitslag van {name}: {m}{lg}, op {day}.",
    "a_last_none": "Er is op dit moment geen recente uitslag van {name} beschikbaar.",
    "q_where": "Waar kan ik {name} live zien?",
    "a_where": "Volg de live stand van {name} op FootLive Pro. De zenders die de wedstrijden van vandaag uitzenden staan op de pagina TV-gids.",
    "q_top": "Wie is de topscorer van {name}?",
    "a_top": "{p} is dit seizoen de topscorer van {name} in de {lg} met {g}.",
    "lg_default": "competitie",
    "cta_club": "▶ Volg {name} live",
    "h_next": "Komende wedstrijden", "h_last": "Laatste uitslagen", "h_faq": "Veelgestelde vragen",
    "h_form": "Recente vorm van {name}", "h_stats": "Statistieken van {name} · {lg}",
    "h_season": "Seizoensoverzicht van {name}", "h_scorers_club": "Topscorers van {name}",
    "h_others": "Andere clubs · {lg}", "h_more": "Verder kijken",
    "th_stat": "Statistiek", "th_val": "Waarde", "th_player": "Speler", "th_team": "Team",
    "th_mp": "Wedstrijden", "th_ast": "Assists", "th_goals": "Goals",
    "st_rank": "Positie", "st_gp": "Gespeeld", "st_w": "Gewonnen", "st_d": "Gelijkspel", "st_l": "Verloren",
    "st_gf": "Doelpunten voor", "st_ga": "Doelpunten tegen", "st_gd": "Doelsaldo", "st_pts": "Punten",
    "st_ppg": "Punten per wedstrijd", "st_gfpg": "Doelpunten voor per wedstrijd", "st_gapg": "Doelpunten tegen per wedstrijd",
    "st_wr": "Winstpercentage",
    "q_rank": "Waar staat {name} in de stand?",
    "a_rank": "{name} staat op de {rk} plaats in de {lg} met {pts} uit {gp} ({w}, {d}, {l}), {gf} en {ga}.",
    "form_last1": "In de laatste bekende wedstrijd", "form_lastn": "In de laatste {n} bekende wedstrijden",
    "form_txt": "{deb} heeft {name} {w}, {d} en {l}, met {gf} en {ga}.",
    "form_legend": "W = winst, G = gelijkspel, V = verlies. Van oud naar recent.",
    "q_form": "Is {name} in goede vorm?", "R_W": "W", "R_D": "G", "R_L": "V",
    "s_rank": "{name} staat op de {rk} plaats in de {lg}{of} met {pts} uit {gp}, oftewel {ppg} punten per wedstrijd.{band}",
    "s_of": " van {n} teams", "s_top": " De club staat in de bovenste regionen van de stand.",
    "s_bot": " De club staat in de onderste regionen van de stand.", "s_mid": " De club staat in de middenmoot.",
    "s_gap": "{name} staat {gap} achter op de koploper van de {lg}.", "s_gap0": "{name} staat gelijk in punten met de koploper van de {lg}.",
    "q_gap": "Hoeveel punten staat {name} achter op de koploper?",
    "s_lead": "{name} voert de {lg} aan met {gap} voorsprong op de naaste achtervolger.",
    "s_gfga": "Met {gfm} doelpunten voor en {gam} tegen per wedstrijd heeft {name} {att} en {dfn}.",
    "att_hi": "een zeer productieve aanval", "att_lo": "een aanval in moeilijkheden", "att_mid": "een gemiddelde aanval",
    "def_hi": "een solide defensie", "def_lo": "een kwetsbare defensie", "def_mid": "een gemiddelde defensie",
    "s_top_sc": "{p} scoorde {g} van de {gf} doelpunten van de club, oftewel {pct}% van de aanvallende productie.",
    "more_lg": "{lg}: uitslagen en stand", "more_tv": "Voetbal op tv: tv-gids", "more_today": "Wedstrijden van vandaag",
    "more_stand": "Standen", "more_radio": "Voetbalradio live",
    "bt_link": "Topscorers: {lg}",
    "idx_club_h1": "Voetbalclubs: uitslagen, volgende wedstrijd en speelschema",
    "idx_club_title": "Voetbalclubs: uitslagen, volgende wedstrijd en speelschema | FootLive Pro",
    "idx_club_desc": "Uitslagen, volgende wedstrijd, speelschema en topscorers van {n} grote voetbalclubs. Gratis op FootLive Pro.",
    "idx_club_p": "FootLive Pro volgt {n} grote clubs wereldwijd. Kies een club voor de volgende wedstrijd, de laatste uitslagen, het speelschema en de topscorers.",
    "idx_club_see": "Zie ook: topscorerslijsten per competitie",
    "sc_h1": "Topscorers {name}: stand van de topscorers",
    "sc_title": "Topscorers {name}: stand van de topscorers | FootLive Pro",
    "sc_desc": "Topscorers {name}: ranglijst met het aantal doelpunten per speler{top}. Automatisch bijgewerkt op FootLive Pro.",
    "sc_desc_top": ". {p} staat bovenaan met {g}",
    "sc_p": "Ranglijst van de topscorers van {name} met het aantal doelpunten per speler, automatisch bijgewerkt. {ans}",
    "sc_ans": "{p}{t} staat bovenaan de topscorerslijst van {name} met {g}.",
    "sc_ans_none": "De topscorerslijst van {name} wordt bijgewerkt zodra de statistieken beschikbaar zijn.",
    "sc_q1": "Wie is de topscorer van {name}?",
    "sc_q2": "Hoe wordt de topscorerslijst berekend?",
    "sc_a2": "De ranglijst telt de doelpunten die elke speler in de competitie maakte, op basis van statistieken van ESPN. Bij gelijke stand beslist het aantal assists.",
    "sc_cta": "▶ Live bekijken in de app", "sc_na": "Ranglijst momenteel niet beschikbaar.",
    "sc_others": "Andere topscorerslijsten", "sc_ld": "Topscorers {name}", "sc_item": "{p}: {g}",
    "idx_sc_h1": "Topscorers: ranglijst per competitie",
    "idx_sc_title": "Topscorers: ranglijst per competitie | FootLive Pro",
    "idx_sc_desc": "Topscorerslijsten van de Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Champions League en meer. Gratis op FootLive Pro.",
    "idx_sc_p": "De topscorers van elke competitie en elk Europees toernooi, met het aantal doelpunten, automatisch bijgewerkt.",
    "idx_sc_see": "Zie ook: uitslagen en speelschema van de grootste clubs",
    "lang_label": "Taal",
}

S["de"] = {
    "home": "Startseite", "nav_scores": "Ergebnisse", "nav_clubs": "Vereine", "nav_scorers": "Torjäger",
    "brand": "⚽ FootLive Pro", "legal": "Impressum", "privacy": "Datenschutz", "contact": "Kontakt",
    "updated": "Seite aktualisiert am {d}. {m} {y} um {t} Uhr ({tz}).", "tz": "deutsche Zeit",
    "nav_aria": "Navigation",
    "live_tag": "● LIVE", "postponed": "Verschoben",
    "club_h1": "{flag} {name}: Ergebnisse, nächstes Spiel und Spielplan",
    "club_title": "{name}: Ergebnisse, nächstes Spiel und Spielplan | FootLive Pro",
    "club_desc": "{name}: nächstes Spiel, letzte Ergebnisse, Spielplan{sc}. Live-Ergebnisse auf FootLive Pro.",
    "and_scorers": " und Torjäger", "and_scorers_intro": " und seine Torjäger",
    "club_intro": "{name} ({country}) spielt in der {league}. Finde das nächste Spiel, die letzten Ergebnisse, den Spielplan{sc}, automatisch aktualisiert von FootLive Pro. {nxt}",
    "box_live": "Jetzt live", "box_next": "Nächstes Spiel",
    "box_none": "Kein Spiel in den nächsten Tagen angekündigt", "box_none2": "Der Spielplan wird automatisch aktualisiert.",
    "at_tz": " um {t} Uhr ({tz})", "in_progress": " (läuft)", "in_lg": ", in der {lg}",
    "next_line": "{home} – {away} am {day}{when}{lg}",
    "q_next": "Wann spielt {name}?",
    "a_next": "Das nächste Spiel von {name}: {nxt}.",
    "a_next_none": "Derzeit ist kein Spiel von {name} angekündigt; der Spielplan wird mehrmals täglich aktualisiert.",
    "q_last": "Was war das letzte Ergebnis von {name}?",
    "a_last": "Letztes Ergebnis von {name}: {m}{lg}, am {day}.",
    "a_last_none": "Derzeit ist kein aktuelles Ergebnis von {name} verfügbar.",
    "q_where": "Wo kann man {name} live sehen?",
    "a_where": "Verfolge den Live-Spielstand von {name} auf FootLive Pro. Die Sender, die die heutigen Spiele übertragen, stehen auf der Seite TV-Programm.",
    "q_top": "Wer ist der beste Torschütze von {name}?",
    "a_top": "{p} ist in dieser Saison mit {g} der beste Torschütze von {name} in der {lg}.",
    "lg_default": "Liga",
    "cta_club": "▶ {name} live verfolgen",
    "h_next": "Nächste Spiele", "h_last": "Letzte Ergebnisse", "h_faq": "Häufige Fragen",
    "h_form": "Aktuelle Form von {name}", "h_stats": "Statistiken von {name} · {lg}",
    "h_season": "Saisonbilanz von {name}", "h_scorers_club": "Torjäger von {name}",
    "h_others": "Weitere Vereine · {lg}", "h_more": "Mehr entdecken",
    "th_stat": "Statistik", "th_val": "Wert", "th_player": "Spieler", "th_team": "Team",
    "th_mp": "Spiele", "th_ast": "Vorlagen", "th_goals": "Tore",
    "st_rank": "Tabellenplatz", "st_gp": "Spiele", "st_w": "Siege", "st_d": "Unentschieden", "st_l": "Niederlagen",
    "st_gf": "Erzielte Tore", "st_ga": "Gegentore", "st_gd": "Tordifferenz", "st_pts": "Punkte",
    "st_ppg": "Punkte pro Spiel", "st_gfpg": "Erzielte Tore pro Spiel", "st_gapg": "Gegentore pro Spiel",
    "st_wr": "Siegquote",
    "q_rank": "Wo steht {name} in der Tabelle?",
    "a_rank": "{name} steht in der {lg} auf Platz {rk} mit {pts} aus {gp} ({w}, {d}, {l}), {gf} und {ga}.",
    "form_last1": "Im letzten bekannten Spiel", "form_lastn": "In den letzten {n} bekannten Spielen",
    "form_txt": "{deb} verbucht {name} {w}, {d} und {l}; Torbilanz: {gf} und {ga}.",
    "form_legend": "S = Sieg, U = Unentschieden, N = Niederlage. Vom ältesten zum neuesten Spiel.",
    "q_form": "Ist {name} in guter Form?", "R_W": "S", "R_D": "U", "R_L": "N",
    "s_rank": "{name} steht in der {lg}{of} auf Platz {rk} mit {pts} aus {gp}, also {ppg} Punkten pro Spiel.{band}",
    "s_of": " von {n} Teams", "s_top": " Der Verein liegt im oberen Tabellendrittel.",
    "s_bot": " Der Verein liegt im unteren Tabellendrittel.", "s_mid": " Der Verein liegt im Tabellenmittelfeld.",
    "s_gap": "{name} liegt {gap} hinter dem Tabellenführer der {lg}.", "s_gap0": "{name} ist punktgleich mit dem Tabellenführer der {lg}.",
    "q_gap": "Wie viele Punkte liegt {name} hinter dem Tabellenführer?",
    "s_lead": "{name} führt die {lg} mit {gap} Vorsprung auf den ersten Verfolger an.",
    "s_gfga": "Mit {gfm} erzielten Toren und {gam} Gegentoren pro Spiel hat {name} {att} und {dfn}.",
    "att_hi": "einen sehr torgefährlichen Angriff", "att_lo": "einen Angriff in Schwierigkeiten", "att_mid": "einen durchschnittlichen Angriff",
    "def_hi": "eine stabile Abwehr", "def_lo": "eine anfällige Abwehr", "def_mid": "eine durchschnittliche Abwehr",
    "s_top_sc": "{p} erzielte {g} der {gf} Tore des Vereins, also {pct} % der Offensivproduktion.",
    "more_lg": "{lg}: Ergebnisse und Tabelle", "more_tv": "Fußball im TV: Programm", "more_today": "Spiele heute",
    "more_stand": "Tabellen", "more_radio": "Fußballradio live",
    "bt_link": "Torjägerliste: {lg}",
    "idx_club_h1": "Fußballvereine: Ergebnisse, nächstes Spiel und Spielplan",
    "idx_club_title": "Fußballvereine: Ergebnisse, nächstes Spiel und Spielplan | FootLive Pro",
    "idx_club_desc": "Ergebnisse, nächstes Spiel, Spielplan und Torjäger von {n} großen Fußballvereinen. Kostenlos auf FootLive Pro.",
    "idx_club_p": "FootLive Pro verfolgt {n} große Vereine weltweit. Wähle einen Verein, um das nächste Spiel, die letzten Ergebnisse, den Spielplan und die Torjäger zu sehen.",
    "idx_club_see": "Siehe auch: Torjägerlisten nach Wettbewerb",
    "sc_h1": "Torjäger {name}: Torjägerliste",
    "sc_title": "Torjäger {name}: Torjägerliste | FootLive Pro",
    "sc_desc": "Torjäger {name}: Rangliste mit der Anzahl der Tore pro Spieler{top}. Automatisch aktualisiert auf FootLive Pro.",
    "sc_desc_top": ". {p} führt mit {g}",
    "sc_p": "Rangliste der Torjäger von {name} mit der Anzahl der Tore pro Spieler, automatisch aktualisiert. {ans}",
    "sc_ans": "{p}{t} führt die Torjägerliste von {name} mit {g} an.",
    "sc_ans_none": "Die Torjägerliste von {name} wird aktualisiert, sobald Statistiken vorliegen.",
    "sc_q1": "Wer ist der beste Torschütze von {name}?",
    "sc_q2": "Wie wird die Torjägerliste berechnet?",
    "sc_a2": "Die Rangliste zählt die Tore jedes Spielers im Wettbewerb, basierend auf den von ESPN veröffentlichten Statistiken. Bei Gleichstand entscheidet die Zahl der Vorlagen.",
    "sc_cta": "▶ Live in der App ansehen", "sc_na": "Rangliste derzeit nicht verfügbar.",
    "sc_others": "Weitere Torjägerlisten", "sc_ld": "Torjäger {name}", "sc_item": "{p}: {g}",
    "idx_sc_h1": "Torjäger: Ranglisten nach Wettbewerb",
    "idx_sc_title": "Torjäger: Ranglisten nach Wettbewerb | FootLive Pro",
    "idx_sc_desc": "Torjägerlisten der Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Champions League und mehr. Kostenlos auf FootLive Pro.",
    "idx_sc_p": "Die Torjäger jeder Liga und jedes europäischen Wettbewerbs, mit der Anzahl der Tore, automatisch aktualisiert.",
    "idx_sc_see": "Siehe auch: Ergebnisse und Spielplan der größten Vereine",
    "lang_label": "Sprache",
}
