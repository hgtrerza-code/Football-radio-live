# -*- coding: utf-8 -*-
"""FootLive Pro : traductions des pages SEO clubs / buteurs (français, arabe, anglais).
Utilisé par generate_seo_pages.py. Pour changer une phrase ou un nom, éditer ici puis relancer le générateur.

Contient : langues, dates, noms de compétitions / pays / groupes, noms de clubs, textes de gabarit."""
import json
import os
import re
import unicodedata

LANGS = ["fr", "ar", "en"]
PREFIX = {"fr": "", "ar": "/ar", "en": "/en"}
HTML_LANG = {"fr": "fr", "ar": "ar", "en": "en"}
OG_LOCALE = {"fr": "fr_FR", "ar": "ar_AR", "en": "en_GB"}
LANG_LABEL = {"fr": "Français", "ar": "العربية", "en": "English"}
TZNAME = {"fr": "Europe/Paris", "ar": "Africa/Casablanca", "en": "Europe/London"}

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
    if L == "en":
        return f"{DAYS[L][d.weekday()]} {d.day} {MONTHS[L][d.month - 1]}"
    return f"{DAYS[L][d.weekday()]} {d.day} {MONTHS[L][d.month - 1]}"


def day_short(L, d):
    if L == "fr":
        return f"{DAYS[L][d.weekday()][:3]}. {d.day} {MONTHS_SHORT[L][d.month - 1]}"
    if L == "en":
        return f"{DAYS[L][d.weekday()][:3]} {d.day} {MONTHS_SHORT[L][d.month - 1]}"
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
    return f"المركز {n}" if n != 1 else "المركز الأول"


def num(L, v, d=2):
    """Nombre décimal : virgule en français et en arabe, point en anglais."""
    s = f"{v:.{d}f}"
    return s if L == "en" else s.replace(".", ",")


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
    t = LEAGUES.get(fr_name)
    if not t:
        return fr_name
    return t[0] if L == "en" else t[1]


def group_name(L, fr_name):
    if L == "fr":
        return fr_name
    t = GROUPS.get(fr_name)
    return fr_name if not t else (t[0] if L == "en" else t[1])


def country_name(L, fr_name):
    if L == "fr":
        return fr_name
    t = COUNTRIES.get(fr_name)
    return fr_name if not t else (t[0] if L == "en" else t[1])


def club_name(L, name, root="."):
    """Nom d'un club (celui d'index.html ou celui d'ESPN) dans la langue voulue ; un nom inconnu reste inchangé."""
    if L == "fr":
        return name
    if L == "en":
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
