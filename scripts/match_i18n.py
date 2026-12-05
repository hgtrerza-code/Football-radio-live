# -*- coding: utf-8 -*-
"""FootLive Pro : textes des pages « Matchs du jour » et des pages match dans les 7 langues du site.
Utilisé par generate_match_pages.py. Pour modifier une phrase, éditer ici puis relancer le générateur.

Chaque langue : dates, libellés d'interface, onglet « Matchs du jour », modèles de titre/description/FAQ,
noms des compétitions et textes SEO affichés en bas de page."""

LANG_ORDER = ["fr", "en", "es", "it", "nl", "de", "ar"]
LANG_NAMES = {"fr": "Français", "en": "English", "es": "Español", "it": "Italiano", "nl": "Nederlands", "de": "Deutsch", "ar": "العربية"}
LOCALES = {"fr": "fr_FR", "en": "en_GB", "es": "es_ES", "it": "it_IT", "nl": "nl_NL", "de": "de_DE", "ar": "ar_AR"}


def prefix(lang):
    return "" if lang == "fr" else "/" + lang


# Chaque entrée : valeurs FR d'origine -> traduction (clé = nom français produit par update-apercu.mjs)
_LG = {
    "en": {"Ligue des champions": "Champions League", "Ligue Europa": "Europa League", "Ligue Conférence": "Conference League",
           "Coupe du Roi": "Copa del Rey", "Coupe du monde": "World Cup", "Coupe de France": "French Cup",
           "Coupe de la Ligue anglaise": "EFL Cup", "Coupe d’Allemagne": "DFB-Pokal", "Coupe d’Italie": "Coppa Italia",
           "Liga argentine": "Argentine Liga", "Football — autres compétitions": "Football — other competitions"},
    "es": {"Ligue des champions": "Liga de Campeones", "Ligue Europa": "Liga Europa", "Ligue Conférence": "Conference League",
           "Coupe du Roi": "Copa del Rey", "Coupe du monde": "Copa Mundial", "Coupe de France": "Copa de Francia",
           "Coupe de la Ligue anglaise": "Copa de la Liga inglesa", "Coupe d’Allemagne": "Copa de Alemania", "Coupe d’Italie": "Copa de Italia",
           "Liga argentine": "Liga argentina", "Football — autres compétitions": "Fútbol — otras competiciones"},
    "it": {"Ligue des champions": "Champions League", "Ligue Europa": "Europa League", "Ligue Conférence": "Conference League",
           "Coupe du Roi": "Coppa del Re", "Coupe du monde": "Coppa del Mondo", "Coupe de France": "Coppa di Francia",
           "Coupe de la Ligue anglaise": "Coppa di Lega inglese", "Coupe d’Allemagne": "Coppa di Germania", "Coupe d’Italie": "Coppa Italia",
           "Liga argentine": "Campionato argentino", "Football — autres compétitions": "Calcio — altre competizioni"},
    "nl": {"Ligue des champions": "Champions League", "Ligue Europa": "Europa League", "Ligue Conférence": "Conference League",
           "Coupe du Roi": "Copa del Rey", "Coupe du monde": "Wereldbeker", "Coupe de France": "Franse beker",
           "Coupe de la Ligue anglaise": "EFL Cup", "Coupe d’Allemagne": "DFB-Pokal", "Coupe d’Italie": "Coppa Italia",
           "Liga argentine": "Argentijnse competitie", "Football — autres compétitions": "Voetbal — overige competities"},
    "de": {"Ligue des champions": "Champions League", "Ligue Europa": "Europa League", "Ligue Conférence": "Conference League",
           "Coupe du Roi": "Copa del Rey", "Coupe du monde": "Weltmeisterschaft", "Coupe de France": "Coupe de France",
           "Coupe de la Ligue anglaise": "EFL Cup", "Coupe d’Allemagne": "DFB-Pokal", "Coupe d’Italie": "Coppa Italia",
           "Liga argentine": "Argentinische Liga", "Football — autres compétitions": "Fußball — weitere Wettbewerbe"},
    "ar": {"Ligue des champions": "دوري أبطال أوروبا", "Ligue Europa": "الدوري الأوروبي", "Ligue Conférence": "دوري المؤتمر الأوروبي",
           "Premier League": "الدوري الإنجليزي الممتاز", "LaLiga": "الدوري الإسباني", "Serie A": "الدوري الإيطالي",
           "Bundesliga": "الدوري الألماني", "Ligue 1": "الدوري الفرنسي", "Liga Portugal": "الدوري البرتغالي",
           "Eredivisie": "الدوري الهولندي", "Coupe du Roi": "كأس الملك", "Coupe du monde": "كأس العالم",
           "Coupe de France": "كأس فرنسا", "Coupe de la Ligue anglaise": "كأس الرابطة الإنجليزية", "Coupe d’Allemagne": "كأس ألمانيا",
           "Coupe d’Italie": "كأس إيطاليا", "Liga argentine": "الدوري الأرجنتيني", "Football — autres compétitions": "كرة القدم — مسابقات أخرى"},
}

T = {}

# ───────────────────────── FRANÇAIS ─────────────────────────
T["fr"] = dict(
    dir="ltr",
    days=["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"],
    months=["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    datefmt="{wd} {d}{ord} {mo} {y}", first_ord="er",
    tzname="heure de Paris", at="à",
    home="Accueil", mj="Matchs du jour", mj_short="Matchs", nav_aria="Navigation du site", brand_aria="FootLive Pro : accueil",
    s_pre="à venir", s_in="en direct", s_post="terminé", s_off="reporté",
    goal="Buts", goal_on="Notifications de buts activées", goal_off="Notifications de buts désactivées",
    goal_on_t="Désactiver les notifications de buts", goal_off_t="Activer les notifications de buts",
    lang_aria="Langue : Français", more="Plus", more_aria="Plus de sections",
    short=dict(scores="Scores", table="Classements", tv="Guide TV", radio="Radio"),
    legal=[("mentions-legales.html", "Mentions légales"), ("confidentialite.html", "Confidentialité"), ("contact.html", "Contact"), ("a-propos.html", "À propos")],
    footer_lang_aria="Langue", footer_legal_aria="Informations légales", footer_copy="FootLive Pro © 2026",
    zones=["Paris / Bruxelles", "Londres", "Casablanca", "Alger / Tunis", "Dakar / Abidjan", "Montréal"], zone_fmt="{t} à {c}",
    m_t1="{h} vs {a} : heure, score en direct et où suivre le match | FootLive Pro",
    m_t2="{h} vs {a} : heure et score en direct | FootLive Pro",
    m_t3="Résultat {h} – {a} : score final {score} | FootLive Pro",
    m_d3="Résultat final : {h} {score} {a} ({lg}), {date}. Heure du coup d'envoi dans votre pays, radios et programme TV.",
    m_desc="{h} vs {a} ({lg}) le {date} à {time} (heure de Paris). Score en direct, heure dans votre pays, radios et programme TV.",
    m_h1="{h} vs {a} : heure, score et suivi en direct",
    m_sub="{lg} · {date} à {time} (heure de Paris)",
    hero_aria="Score du match",
    cta1="▶ Suivre le match en direct (stats, compos, buts)", cta2="📻 Écouter une radio foot",
    venue="Lieu : {v}.",
    h2_time="Heure du match {h} – {a} selon votre pays", th_city="Ville", th_ko="Coup d'envoi",
    time_note="Les horaires sont ceux communiqués par l'organisateur et peuvent être modifiés.",
    h2_where="Où voir {h} – {a} ?",
    p_where="Retrouvez les matchs importants, l'heure et la chaîne qui les diffuse dans le <a href=\"{tv}\">programme TV football</a>. Pour écouter le commentaire sans image, ouvrez les <a href=\"{radio}\">radios foot en direct</a> : la lecture continue pendant que vous suivez le score.",
    h2_links="Liens utiles", c_comp="{lg} : scores et classement", c_club="{c} : résultats et calendrier",
    c_tv="Programme TV foot", c_radio="Radios foot en direct", c_table="Classements", c_all="Tous les matchs du jour",
    c_news="Actualités foot", c_scores="Scores en direct",
    h2_others="Autres matchs : {lg}", h2_faq="Questions fréquentes",
    q1="À quelle heure joue {h} contre {a} ?",
    a1="{h} – {a} est programmé le {date} à {time} (heure de Paris), soit {zones}.",
    q2="Où suivre {h} – {a} en direct ?",
    a2="Le score, les buts, les statistiques et la composition sont à suivre en direct sur FootLive Pro. Le programme TV indique les chaînes qui diffusent les matchs importants, et l'onglet Radio réunit des radios sport en direct pour écouter le commentaire.",
    q3="Dans quelle compétition se joue {h} – {a} ?",
    a3="Ce match compte pour : {lg}.", a3_venue=" Le stade est {v}{p}.",
    seo_m_h2="Suivre {h} – {a} sur FootLive Pro",
    seo_m=[
        ("", "FootLive Pro affiche le score en direct de {h} – {a} ({lg}), l'heure du coup d'envoi dans votre pays, les statistiques, les compositions et les buts. Le score de cette page se met à jour automatiquement pendant le match."),
        ("Comment être alerté à chaque but ?", "Activez le bouton « Buts » en haut de la page : les alertes de but (son, vibration et notification avec le buteur) fonctionnent pendant que FootLive Pro est ouvert. Le réglage est mémorisé pour toutes les pages du site."),
        ("Comment connaître l'heure du match dans mon pays ?", "Le tableau ci-dessus convertit le coup d'envoi pour Paris, Londres, Casablanca, Alger, Dakar et Montréal. Pour les autres fuseaux horaires, partez de l'heure de Paris."),
        ("Peut-on écouter {h} – {a} à la radio ?", "Oui : l'onglet Radio réunit des radios sport en direct. Lancez-en une puis revenez suivre le score ici, l'écoute continue. Le programme TV indique, lui, les chaînes qui diffusent les matchs importants."),
    ],
    h_t="Matchs de foot aujourd'hui ({d} {mo}) : heures et scores | FootLive Pro",
    h_desc="Tous les matchs de football du {date} : heure, score en direct, compétition. {n} matchs avec leur page dédiée.",
    h_desc_up="Tous les matchs de football du {date} : heure, score en direct, compétition. {n} matchs avec leur page dédiée et les {u} prochains matchs.",
    h_h1="Matchs de foot aujourd'hui : {date}",
    h_intro="Heure (Paris), score et statut de chaque match. Touchez un match pour sa page : heure dans votre pays, suivi en direct, radios et programme TV.",
    h_empty="Aucun match des principales compétitions n’est programmé aujourd’hui.",
    h_oth_h2="Autres matchs du jour", h_oth_p="Autres compétitions et championnats du monde entier.",
    f_all="Tous", f_live="En direct", f_post="Terminés", f_pre="À venir", f_fav="★ Favoris", f_none="Aucun match dans cette sélection.", d_yes="Hier", d_today="Aujourd’hui", d_tom="Demain", fav_h="★ Mes équipes", fav_t="Suivre cette équipe", f_aria="Filtrer les matchs", d_aria="Choisir le jour",
    h_up_h2="Prochains matchs", h_up_p="Heure, compétition et page dédiée de chaque match des prochains jours (heure de Paris).",
    seo_h_h2="Matchs de foot du jour : programme, heures et scores en direct",
    seo_h=[
        ("", "Cette page réunit tous les matchs de football du jour des grandes compétitions : Ligue des champions, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, coupes nationales et championnats du monde entier. Chaque match a sa page : heure dans votre pays, score en direct, radios et programme TV."),
        ("À quelle heure sont les matchs d'aujourd'hui ?", "Les heures affichées sont celles de Paris. Ouvrez la page d'un match pour la voir convertie à Londres, Casablanca, Alger, Dakar et Montréal."),
        ("Comment suivre un match en direct ?", "Touchez un match puis « Suivre le match en direct » : statistiques, compositions et buts s'affichent en temps réel. Le bouton « Buts » en haut de la page active les alertes de but."),
        ("Où voir et écouter les matchs ?", "Le programme TV indique les chaînes qui diffusent les matchs importants, et l'onglet Radio réunit des radios sport en direct pour écouter le commentaire."),
    ],
    noscript="Activez JavaScript pour recevoir les alertes de but.",
)

# ───────────────────────── ENGLISH ─────────────────────────
T["en"] = dict(
    dir="ltr",
    days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    months=["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    datefmt="{wd} {d} {mo} {y}", first_ord="",
    tzname="Paris time", at="at",
    home="Home", mj="Today's matches", mj_short="Matches", nav_aria="Site navigation", brand_aria="FootLive Pro: home",
    s_pre="upcoming", s_in="live", s_post="finished", s_off="postponed",
    goal="Goals", goal_on="Goal notifications on", goal_off="Goal notifications off",
    goal_on_t="Turn off goal notifications", goal_off_t="Turn on goal notifications",
    lang_aria="Language: English", more="More", more_aria="More sections",
    short=dict(scores="Scores", table="Standings", tv="TV guide", radio="Radio"),
    legal=[("mentions-legales.html", "Legal notice"), ("confidentialite.html", "Privacy"), ("contact.html", "Contact"), ("a-propos.html", "About")],
    footer_lang_aria="Language", footer_legal_aria="Legal information", footer_copy="FootLive Pro © 2026",
    zones=["Paris / Brussels", "London", "Casablanca", "Algiers / Tunis", "Dakar / Abidjan", "Montreal"], zone_fmt="{t} in {c}",
    m_t1="{h} vs {a}: kick-off time, live score and where to watch | FootLive Pro",
    m_t2="{h} vs {a}: time and live score | FootLive Pro",
    m_t3="{h} vs {a} result: final score {score} | FootLive Pro",
    m_d3="Final result: {h} {score} {a} ({lg}), {date}. Kick-off time in your country, radio and TV guide.",
    m_desc="{h} vs {a} ({lg}) on {date} at {time} (Paris time). Live score, kick-off time in your country, radio and TV guide.",
    m_h1="{h} vs {a}: kick-off time, score and live updates",
    m_sub="{lg} · {date} at {time} (Paris time)",
    hero_aria="Match score",
    cta1="▶ Follow the match live (stats, line-ups, goals)", cta2="📻 Listen to football radio",
    venue="Venue: {v}.",
    h2_time="{h} vs {a} kick-off time in your country", th_city="City", th_ko="Kick-off",
    time_note="Times are those given by the organiser and may change.",
    h2_where="Where to watch {h} vs {a}?",
    p_where="Find the big matches, their kick-off time and the channel showing them in the <a href=\"{tv}\">football TV guide</a>. To follow the commentary without pictures, open the <a href=\"{radio}\">live football radio</a>: it keeps playing while you follow the score.",
    h2_links="Useful links", c_comp="{lg}: scores and standings", c_club="{c}: results and fixtures",
    c_tv="Football TV guide", c_radio="Live football radio", c_table="Standings", c_all="All of today's matches",
    c_news="Football news", c_scores="Live scores",
    h2_others="More matches: {lg}", h2_faq="Frequently asked questions",
    q1="What time does {h} play {a}?",
    a1="{h} vs {a} is scheduled for {date} at {time} (Paris time), which is {zones}.",
    q2="Where can I follow {h} vs {a} live?",
    a2="The score, goals, stats and line-ups are available live on FootLive Pro. The TV guide lists the channels showing the big matches, and the Radio tab gathers live sports radio stations so you can listen to the commentary.",
    q3="Which competition is {h} vs {a} part of?",
    a3="This match counts for: {lg}.", a3_venue=" The stadium is {v}{p}.",
    seo_m_h2="Follow {h} vs {a} on FootLive Pro",
    seo_m=[
        ("", "FootLive Pro shows the live score of {h} vs {a} ({lg}), the kick-off time in your country, stats, line-ups and goals. The score on this page updates automatically during the match."),
        ("How do I get an alert for every goal?", "Turn on the “Goals” button at the top of the page: goal alerts (sound, vibration and a notification with the scorer) work while FootLive Pro is open. Your choice is remembered across the whole site."),
        ("How do I find the kick-off time in my country?", "The table above converts the kick-off time for Paris, London, Casablanca, Algiers, Dakar and Montreal. For other time zones, start from Paris time."),
        ("Can I listen to {h} vs {a} on the radio?", "Yes: the Radio tab gathers live sports radio stations. Start one, then come back to follow the score here while the audio keeps playing. The TV guide lists the channels showing the big matches."),
    ],
    h_t="Football matches today ({d} {mo}): times and scores | FootLive Pro",
    h_desc="All football matches on {date}: kick-off time, live score, competition. {n} matches with their own page.",
    h_desc_up="All football matches on {date}: kick-off time, live score, competition. {n} matches with their own page and the next {u} fixtures.",
    h_h1="Football matches today: {date}",
    h_intro="Kick-off time (Paris), score and status of every match. Tap a match for its page: time in your country, live updates, radio and TV guide.",
    h_empty="No match from the main competitions is scheduled today.",
    h_oth_h2="More matches today", h_oth_p="Other competitions and leagues from around the world.",
    f_all="All", f_live="Live", f_post="Finished", f_pre="Upcoming", f_fav="★ Favorites", f_none="No match in this selection.", d_yes="Yesterday", d_today="Today", d_tom="Tomorrow", fav_h="★ My teams", fav_t="Follow this team", f_aria="Filter matches", d_aria="Choose the day",
    h_up_h2="Upcoming matches", h_up_p="Kick-off time, competition and dedicated page for every match in the coming days (Paris time).",
    seo_h_h2="Today's football matches: schedule, times and live scores",
    seo_h=[
        ("", "This page lists all of today's football matches from the major competitions: Champions League, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, domestic cups and leagues around the world. Every match has its own page: kick-off time in your country, live score, radio and TV guide."),
        ("What time are today's matches?", "Times shown are Paris time. Open a match page to see it converted for London, Casablanca, Algiers, Dakar and Montreal."),
        ("How do I follow a match live?", "Tap a match, then “Follow the match live”: stats, line-ups and goals appear in real time. The “Goals” button at the top of the page turns goal alerts on."),
        ("Where can I watch and listen to the matches?", "The TV guide lists the channels showing the big matches, and the Radio tab gathers live sports radio stations to listen to the commentary."),
    ],
    noscript="Turn on JavaScript to receive goal alerts.",
)

# ───────────────────────── ESPAÑOL ─────────────────────────
T["es"] = dict(
    dir="ltr",
    days=["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"],
    months=["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
    datefmt="{wd} {d} de {mo} de {y}", first_ord="",
    tzname="hora de París", at="a las",
    home="Inicio", mj="Partidos de hoy", mj_short="Partidos", nav_aria="Navegación del sitio", brand_aria="FootLive Pro: inicio",
    s_pre="próximo", s_in="en directo", s_post="finalizado", s_off="aplazado",
    goal="Goles", goal_on="Notificaciones de goles activadas", goal_off="Notificaciones de goles desactivadas",
    goal_on_t="Desactivar las notificaciones de goles", goal_off_t="Activar las notificaciones de goles",
    lang_aria="Idioma: Español", more="Más", more_aria="Más secciones",
    short=dict(scores="Resultados", table="Tablas", tv="Guía TV", radio="Radio"),
    legal=[("mentions-legales.html", "Aviso legal"), ("confidentialite.html", "Privacidad"), ("contact.html", "Contacto"), ("a-propos.html", "Acerca de")],
    footer_lang_aria="Idioma", footer_legal_aria="Información legal", footer_copy="FootLive Pro © 2026",
    zones=["París / Bruselas", "Londres", "Casablanca", "Argel / Túnez", "Dakar / Abiyán", "Montreal"], zone_fmt="{t} en {c}",
    m_t1="{h} – {a}: hora, marcador y dónde ver el partido | FootLive Pro",
    m_t2="{h} – {a}: hora y marcador en directo | FootLive Pro",
    m_t3="Resultado {h} – {a}: marcador final {score} | FootLive Pro",
    m_d3="Resultado final: {h} {score} {a} ({lg}), {date}. Hora en tu país, radios y programación TV.",
    m_desc="{h} – {a} ({lg}) el {date} a las {time} (hora de París). Marcador en directo, hora en tu país, radios y programación TV.",
    m_h1="{h} – {a}: hora, marcador y seguimiento en directo",
    m_sub="{lg} · {date} a las {time} (hora de París)",
    hero_aria="Marcador del partido",
    cta1="▶ Seguir el partido en directo (estadísticas, alineaciones, goles)", cta2="📻 Escuchar una radio de fútbol",
    venue="Lugar: {v}.",
    h2_time="Hora del partido {h} – {a} según tu país", th_city="Ciudad", th_ko="Hora de inicio",
    time_note="Los horarios son los comunicados por el organizador y pueden cambiar.",
    h2_where="¿Dónde ver {h} – {a}?",
    p_where="Encuentra los partidos importantes, la hora y el canal que los emite en la <a href=\"{tv}\">programación TV de fútbol</a>. Para escuchar la narración sin imagen, abre las <a href=\"{radio}\">radios de fútbol en directo</a>: el audio continúa mientras sigues el marcador.",
    h2_links="Enlaces útiles", c_comp="{lg}: resultados y clasificación", c_club="{c}: resultados y calendario",
    c_tv="Programación TV de fútbol", c_radio="Radios de fútbol en directo", c_table="Clasificaciones", c_all="Todos los partidos de hoy",
    c_news="Noticias de fútbol", c_scores="Resultados en directo",
    h2_others="Otros partidos: {lg}", h2_faq="Preguntas frecuentes",
    q1="¿A qué hora juega {h} contra {a}?",
    a1="{h} – {a} está programado el {date} a las {time} (hora de París), es decir, {zones}.",
    q2="¿Dónde seguir {h} – {a} en directo?",
    a2="El marcador, los goles, las estadísticas y las alineaciones se siguen en directo en FootLive Pro. La programación TV indica los canales que emiten los partidos importantes y la pestaña Radio reúne radios deportivas en directo para escuchar la narración.",
    q3="¿En qué competición se juega {h} – {a}?",
    a3="Este partido cuenta para: {lg}.", a3_venue=" El estadio es {v}{p}.",
    seo_m_h2="Sigue {h} – {a} en FootLive Pro",
    seo_m=[
        ("", "FootLive Pro muestra el marcador en directo de {h} – {a} ({lg}), la hora del partido en tu país, estadísticas, alineaciones y goles. El marcador de esta página se actualiza solo durante el partido."),
        ("¿Cómo recibir una alerta en cada gol?", "Activa el botón «Goles» en la parte superior de la página: las alertas de gol (sonido, vibración y notificación con el goleador) funcionan mientras FootLive Pro está abierto. Tu ajuste se recuerda en todas las páginas del sitio."),
        ("¿Cómo saber la hora del partido en mi país?", "La tabla de arriba convierte la hora de inicio para París, Londres, Casablanca, Argel, Dakar y Montreal. Para otras zonas horarias, parte de la hora de París."),
        ("¿Se puede escuchar {h} – {a} por la radio?", "Sí: la pestaña Radio reúne radios deportivas en directo. Pon una y vuelve aquí a seguir el marcador, el audio continúa. La programación TV indica los canales que emiten los partidos importantes."),
    ],
    h_t="Partidos de fútbol hoy ({d} de {mo}): horarios y resultados | FootLive Pro",
    h_desc="Todos los partidos de fútbol del {date}: hora, marcador en directo, competición. {n} partidos con su página propia.",
    h_desc_up="Todos los partidos de fútbol del {date}: hora, marcador en directo, competición. {n} partidos con su página propia y los {u} próximos partidos.",
    h_h1="Partidos de fútbol hoy: {date}",
    h_intro="Hora (París), marcador y estado de cada partido. Toca un partido para ver su página: hora en tu país, seguimiento en directo, radios y programación TV.",
    h_empty="Hoy no hay ningún partido de las principales competiciones.",
    h_oth_h2="Más partidos de hoy", h_oth_p="Otras competiciones y ligas de todo el mundo.",
    f_all="Todos", f_live="En directo", f_post="Finalizados", f_pre="Próximos", f_fav="★ Favoritos", f_none="Ningún partido en esta selección.", d_yes="Ayer", d_today="Hoy", d_tom="Mañana", fav_h="★ Mis equipos", fav_t="Seguir a este equipo", f_aria="Filtrar partidos", d_aria="Elegir el día",
    h_up_h2="Próximos partidos", h_up_p="Hora, competición y página propia de cada partido de los próximos días (hora de París).",
    seo_h_h2="Partidos de fútbol de hoy: programa, horarios y resultados en directo",
    seo_h=[
        ("", "Esta página reúne todos los partidos de fútbol del día de las grandes competiciones: Liga de Campeones, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, copas nacionales y campeonatos de todo el mundo. Cada partido tiene su página: hora en tu país, marcador en directo, radios y programación TV."),
        ("¿A qué hora son los partidos de hoy?", "Las horas mostradas son las de París. Abre la página de un partido para verla convertida para Londres, Casablanca, Argel, Dakar y Montreal."),
        ("¿Cómo seguir un partido en directo?", "Toca un partido y luego «Seguir el partido en directo»: estadísticas, alineaciones y goles aparecen en tiempo real. El botón «Goles» de la parte superior activa las alertas de gol."),
        ("¿Dónde ver y escuchar los partidos?", "La programación TV indica los canales que emiten los partidos importantes y la pestaña Radio reúne radios deportivas en directo para escuchar la narración."),
    ],
    noscript="Activa JavaScript para recibir las alertas de gol.",
)

# ───────────────────────── ITALIANO ─────────────────────────
T["it"] = dict(
    dir="ltr",
    days=["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"],
    months=["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
    datefmt="{wd} {d}{ord} {mo} {y}", first_ord="º",
    tzname="ora di Parigi", at="alle",
    home="Home", mj="Partite di oggi", mj_short="Partite", nav_aria="Navigazione del sito", brand_aria="FootLive Pro: home",
    s_pre="in programma", s_in="in diretta", s_post="finita", s_off="rinviata",
    goal="Gol", goal_on="Notifiche dei gol attivate", goal_off="Notifiche dei gol disattivate",
    goal_on_t="Disattiva le notifiche dei gol", goal_off_t="Attiva le notifiche dei gol",
    lang_aria="Lingua: Italiano", more="Altro", more_aria="Altre sezioni",
    short=dict(scores="Risultati", table="Classifica", tv="Guida TV", radio="Radio"),
    legal=[("mentions-legales.html", "Note legali"), ("confidentialite.html", "Privacy"), ("contact.html", "Contatti"), ("a-propos.html", "Chi siamo")],
    footer_lang_aria="Lingua", footer_legal_aria="Informazioni legali", footer_copy="FootLive Pro © 2026",
    zones=["Parigi / Bruxelles", "Londra", "Casablanca", "Algeri / Tunisi", "Dakar / Abidjan", "Montréal"], zone_fmt="{t} a {c}",
    m_t1="{h} – {a}: orario, risultato e dove vedere la partita | FootLive Pro",
    m_t2="{h} – {a}: orario e risultato in diretta | FootLive Pro",
    m_t3="Risultato {h} – {a}: punteggio finale {score} | FootLive Pro",
    m_d3="Risultato finale: {h} {score} {a} ({lg}), {date}. Orario nel tuo paese, radio e programma TV.",
    m_desc="{h} – {a} ({lg}) {date} alle {time} (ora di Parigi). Risultato in diretta, orario nel tuo paese, radio e programma TV.",
    m_h1="{h} – {a}: orario, risultato e diretta",
    m_sub="{lg} · {date} alle {time} (ora di Parigi)",
    hero_aria="Risultato della partita",
    cta1="▶ Segui la partita in diretta (statistiche, formazioni, gol)", cta2="📻 Ascolta una radio di calcio",
    venue="Stadio: {v}.",
    h2_time="Orario di {h} – {a} nel tuo paese", th_city="Città", th_ko="Calcio d'inizio",
    time_note="Gli orari sono quelli comunicati dall'organizzatore e possono cambiare.",
    h2_where="Dove vedere {h} – {a}?",
    p_where="Trova le partite importanti, l'orario e il canale che le trasmette nel <a href=\"{tv}\">programma TV del calcio</a>. Per ascoltare la telecronaca senza immagini, apri le <a href=\"{radio}\">radio di calcio in diretta</a>: l'audio continua mentre segui il risultato.",
    h2_links="Link utili", c_comp="{lg}: risultati e classifica", c_club="{c}: risultati e calendario",
    c_tv="Programma TV del calcio", c_radio="Radio di calcio in diretta", c_table="Classifiche", c_all="Tutte le partite di oggi",
    c_news="Notizie di calcio", c_scores="Risultati in diretta",
    h2_others="Altre partite: {lg}", h2_faq="Domande frequenti",
    q1="A che ora gioca {h} contro {a}?",
    a1="{h} – {a} è in programma {date} alle {time} (ora di Parigi), cioè {zones}.",
    q2="Dove seguire {h} – {a} in diretta?",
    a2="Risultato, gol, statistiche e formazioni si seguono in diretta su FootLive Pro. La guida TV indica i canali che trasmettono le partite importanti e la scheda Radio raccoglie radio sportive in diretta per ascoltare la telecronaca.",
    q3="In quale competizione si gioca {h} – {a}?",
    a3="Questa partita vale per: {lg}.", a3_venue=" Lo stadio è {v}{p}.",
    seo_m_h2="Segui {h} – {a} su FootLive Pro",
    seo_m=[
        ("", "FootLive Pro mostra il risultato in diretta di {h} – {a} ({lg}), l'orario d'inizio nel tuo paese, statistiche, formazioni e gol. Il punteggio di questa pagina si aggiorna da solo durante la partita."),
        ("Come ricevere un avviso a ogni gol?", "Attiva il pulsante «Gol» in alto nella pagina: gli avvisi di gol (suono, vibrazione e notifica con il marcatore) funzionano mentre FootLive Pro è aperto. La scelta viene ricordata in tutte le pagine del sito."),
        ("Come sapere l'orario della partita nel mio paese?", "La tabella qui sopra converte il calcio d'inizio per Parigi, Londra, Casablanca, Algeri, Dakar e Montréal. Per gli altri fusi orari, parti dall'ora di Parigi."),
        ("Si può ascoltare {h} – {a} alla radio?", "Sì: la scheda Radio raccoglie radio sportive in diretta. Avviane una e torna qui a seguire il risultato, l'audio continua. La guida TV indica i canali che trasmettono le partite importanti."),
    ],
    h_t="Partite di calcio oggi ({d} {mo}): orari e risultati | FootLive Pro",
    h_desc="Tutte le partite di calcio di {date}: orario, risultato in diretta, competizione. {n} partite con la loro pagina dedicata.",
    h_desc_up="Tutte le partite di calcio di {date}: orario, risultato in diretta, competizione. {n} partite con la loro pagina dedicata e le {u} prossime partite.",
    h_h1="Partite di calcio oggi: {date}",
    h_intro="Orario (Parigi), risultato e stato di ogni partita. Tocca una partita per la sua pagina: orario nel tuo paese, diretta, radio e programma TV.",
    h_empty="Oggi non è in programma nessuna partita delle principali competizioni.",
    h_oth_h2="Altre partite di oggi", h_oth_p="Altre competizioni e campionati da tutto il mondo.",
    f_all="Tutte", f_live="In diretta", f_post="Finite", f_pre="In programma", f_fav="★ Preferite", f_none="Nessuna partita in questa selezione.", d_yes="Ieri", d_today="Oggi", d_tom="Domani", fav_h="★ Le mie squadre", fav_t="Segui questa squadra", f_aria="Filtra le partite", d_aria="Scegli il giorno",
    h_up_h2="Prossime partite", h_up_p="Orario, competizione e pagina dedicata di ogni partita dei prossimi giorni (ora di Parigi).",
    seo_h_h2="Partite di calcio di oggi: programma, orari e risultati in diretta",
    seo_h=[
        ("", "Questa pagina raccoglie tutte le partite di calcio del giorno delle grandi competizioni: Champions League, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, coppe nazionali e campionati di tutto il mondo. Ogni partita ha la sua pagina: orario nel tuo paese, risultato in diretta, radio e programma TV."),
        ("A che ora sono le partite di oggi?", "Gli orari mostrati sono quelli di Parigi. Apri la pagina di una partita per vederli convertiti per Londra, Casablanca, Algeri, Dakar e Montréal."),
        ("Come seguire una partita in diretta?", "Tocca una partita e poi «Segui la partita in diretta»: statistiche, formazioni e gol compaiono in tempo reale. Il pulsante «Gol» in alto attiva gli avvisi di gol."),
        ("Dove vedere e ascoltare le partite?", "La guida TV indica i canali che trasmettono le partite importanti e la scheda Radio raccoglie radio sportive in diretta per ascoltare la telecronaca."),
    ],
    noscript="Attiva JavaScript per ricevere gli avvisi di gol.",
)

# ───────────────────────── NEDERLANDS ─────────────────────────
T["nl"] = dict(
    dir="ltr",
    days=["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"],
    months=["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"],
    datefmt="{wd} {d} {mo} {y}", first_ord="",
    tzname="Parijse tijd", at="om",
    home="Home", mj="Wedstrijden vandaag", mj_short="Wedstrijden", nav_aria="Sitenavigatie", brand_aria="FootLive Pro: home",
    s_pre="gepland", s_in="live", s_post="afgelopen", s_off="uitgesteld",
    goal="Goals", goal_on="Doelpuntmeldingen aan", goal_off="Doelpuntmeldingen uit",
    goal_on_t="Doelpuntmeldingen uitzetten", goal_off_t="Doelpuntmeldingen aanzetten",
    lang_aria="Taal: Nederlands", more="Meer", more_aria="Meer secties",
    short=dict(scores="Uitslagen", table="Standen", tv="TV-gids", radio="Radio"),
    legal=[("mentions-legales.html", "Juridische informatie"), ("confidentialite.html", "Privacy"), ("contact.html", "Contact"), ("a-propos.html", "Over ons")],
    footer_lang_aria="Taal", footer_legal_aria="Juridische informatie", footer_copy="FootLive Pro © 2026",
    zones=["Parijs / Brussel", "Londen", "Casablanca", "Algiers / Tunis", "Dakar / Abidjan", "Montreal"], zone_fmt="{t} in {c}",
    m_t1="{h} – {a}: aanvangstijd, live score en waar kijken | FootLive Pro",
    m_t2="{h} – {a}: tijd en live score | FootLive Pro",
    m_t3="Uitslag {h} – {a}: eindstand {score} | FootLive Pro",
    m_d3="Eindstand: {h} {score} {a} ({lg}), {date}. Aanvangstijd in jouw land, radio en tv-programma.",
    m_desc="{h} – {a} ({lg}) op {date} om {time} (Parijse tijd). Live score, aanvangstijd in jouw land, radio en tv-gids.",
    m_h1="{h} – {a}: aanvangstijd, score en live volgen",
    m_sub="{lg} · {date} om {time} (Parijse tijd)",
    hero_aria="Wedstrijdscore",
    cta1="▶ Volg de wedstrijd live (statistieken, opstellingen, goals)", cta2="📻 Luister naar voetbalradio",
    venue="Locatie: {v}.",
    h2_time="Aanvangstijd {h} – {a} in jouw land", th_city="Stad", th_ko="Aftrap",
    time_note="De tijden zijn die van de organisator en kunnen wijzigen.",
    h2_where="Waar kijk je naar {h} – {a}?",
    p_where="Vind de belangrijke wedstrijden, de tijd en de zender in de <a href=\"{tv}\">voetbal-tv-gids</a>. Wil je het commentaar zonder beeld volgen? Open de <a href=\"{radio}\">live voetbalradio</a>: het geluid blijft doorspelen terwijl je de score volgt.",
    h2_links="Handige links", c_comp="{lg}: uitslagen en stand", c_club="{c}: resultaten en programma",
    c_tv="Voetbal-tv-gids", c_radio="Live voetbalradio", c_table="Standen", c_all="Alle wedstrijden van vandaag",
    c_news="Voetbalnieuws", c_scores="Live scores",
    h2_others="Andere wedstrijden: {lg}", h2_faq="Veelgestelde vragen",
    q1="Hoe laat speelt {h} tegen {a}?",
    a1="{h} – {a} staat gepland op {date} om {time} (Parijse tijd), dat is {zones}.",
    q2="Waar volg ik {h} – {a} live?",
    a2="Score, goals, statistieken en opstellingen volg je live op FootLive Pro. De tv-gids toont de zenders die de belangrijke wedstrijden uitzenden en het tabblad Radio bundelt live sportradio's voor het commentaar.",
    q3="In welke competitie wordt {h} – {a} gespeeld?",
    a3="Deze wedstrijd telt mee voor: {lg}.", a3_venue=" Het stadion is {v}{p}.",
    seo_m_h2="Volg {h} – {a} op FootLive Pro",
    seo_m=[
        ("", "FootLive Pro toont de live score van {h} – {a} ({lg}), de aanvangstijd in jouw land, statistieken, opstellingen en goals. De score op deze pagina wordt tijdens de wedstrijd automatisch bijgewerkt."),
        ("Hoe krijg ik een melding bij elk doelpunt?", "Zet de knop “Goals” bovenaan de pagina aan: doelpuntmeldingen (geluid, trillen en een melding met de doelpuntenmaker) werken zolang FootLive Pro geopend is. Je keuze wordt onthouden op alle pagina's van de site."),
        ("Hoe weet ik hoe laat de wedstrijd in mijn land is?", "De tabel hierboven rekent de aftrap om voor Parijs, Londen, Casablanca, Algiers, Dakar en Montreal. Voor andere tijdzones ga je uit van de Parijse tijd."),
        ("Kan ik {h} – {a} op de radio volgen?", "Ja: het tabblad Radio bundelt live sportradio's. Start er een en kom terug om de score hier te volgen, het geluid blijft doorspelen. De tv-gids toont de zenders die de belangrijke wedstrijden uitzenden."),
    ],
    h_t="Voetbalwedstrijden vandaag ({d} {mo}): tijden en uitslagen | FootLive Pro",
    h_desc="Alle voetbalwedstrijden van {date}: aanvangstijd, live score, competitie. {n} wedstrijden met een eigen pagina.",
    h_desc_up="Alle voetbalwedstrijden van {date}: aanvangstijd, live score, competitie. {n} wedstrijden met een eigen pagina en de {u} komende wedstrijden.",
    h_h1="Voetbalwedstrijden vandaag: {date}",
    h_intro="Tijd (Parijs), score en status van elke wedstrijd. Tik op een wedstrijd voor de eigen pagina: tijd in jouw land, live volgen, radio en tv-gids.",
    h_empty="Vandaag staat er geen wedstrijd van de grote competities op het programma.",
    h_oth_h2="Meer wedstrijden vandaag", h_oth_p="Andere competities en toernooien uit de hele wereld.",
    f_all="Alle", f_live="Live", f_post="Afgelopen", f_pre="Gepland", f_fav="★ Favorieten", f_none="Geen wedstrijden in deze selectie.", d_yes="Gisteren", d_today="Vandaag", d_tom="Morgen", fav_h="★ Mijn teams", fav_t="Dit team volgen", f_aria="Wedstrijden filteren", d_aria="Kies de dag",
    h_up_h2="Komende wedstrijden", h_up_p="Tijd, competitie en eigen pagina van elke wedstrijd van de komende dagen (Parijse tijd).",
    seo_h_h2="Voetbalwedstrijden van vandaag: programma, tijden en live scores",
    seo_h=[
        ("", "Deze pagina bundelt alle voetbalwedstrijden van vandaag uit de grote competities: Champions League, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, nationale bekers en competities wereldwijd. Elke wedstrijd heeft een eigen pagina: tijd in jouw land, live score, radio en tv-gids."),
        ("Hoe laat zijn de wedstrijden van vandaag?", "De getoonde tijden zijn Parijse tijd. Open de pagina van een wedstrijd om de tijd omgerekend te zien voor Londen, Casablanca, Algiers, Dakar en Montreal."),
        ("Hoe volg ik een wedstrijd live?", "Tik op een wedstrijd en daarna op “Volg de wedstrijd live”: statistieken, opstellingen en goals verschijnen in real time. De knop “Goals” bovenaan zet doelpuntmeldingen aan."),
        ("Waar kijk en luister ik naar de wedstrijden?", "De tv-gids toont de zenders die de belangrijke wedstrijden uitzenden en het tabblad Radio bundelt live sportradio's voor het commentaar."),
    ],
    noscript="Zet JavaScript aan om doelpuntmeldingen te ontvangen.",
)

# ───────────────────────── DEUTSCH ─────────────────────────
T["de"] = dict(
    dir="ltr",
    days=["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
    months=["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
    datefmt="{wd}, {d}. {mo} {y}", first_ord="",
    tzname="Pariser Zeit", at="um",
    home="Startseite", mj="Heutige Spiele", mj_short="Spiele", nav_aria="Seitennavigation", brand_aria="FootLive Pro: Startseite",
    s_pre="geplant", s_in="live", s_post="beendet", s_off="verschoben",
    goal="Tore", goal_on="Torbenachrichtigungen an", goal_off="Torbenachrichtigungen aus",
    goal_on_t="Torbenachrichtigungen ausschalten", goal_off_t="Torbenachrichtigungen einschalten",
    lang_aria="Sprache: Deutsch", more="Mehr", more_aria="Mehr Bereiche",
    short=dict(scores="Ergebnisse", table="Tabellen", tv="TV-Guide", radio="Radio"),
    legal=[("mentions-legales.html", "Impressum"), ("confidentialite.html", "Datenschutz"), ("contact.html", "Kontakt"), ("a-propos.html", "Über uns")],
    footer_lang_aria="Sprache", footer_legal_aria="Rechtliche Hinweise", footer_copy="FootLive Pro © 2026",
    zones=["Paris / Brüssel", "London", "Casablanca", "Algier / Tunis", "Dakar / Abidjan", "Montreal"], zone_fmt="{t} in {c}",
    m_t1="{h} – {a}: Anstoßzeit, Live-Ergebnis und wo man das Spiel sieht | FootLive Pro",
    m_t2="{h} – {a}: Uhrzeit und Live-Ergebnis | FootLive Pro",
    m_t3="Ergebnis {h} – {a}: Endstand {score} | FootLive Pro",
    m_d3="Endergebnis: {h} {score} {a} ({lg}), {date}. Anstoßzeit in deinem Land, Radio und TV-Programm.",
    m_desc="{h} – {a} ({lg}) am {date} um {time} Uhr (Pariser Zeit). Live-Ergebnis, Anstoßzeit in deinem Land, Radio und TV-Programm.",
    m_h1="{h} – {a}: Anstoßzeit, Ergebnis und Liveticker",
    m_sub="{lg} · {date} um {time} Uhr (Pariser Zeit)",
    hero_aria="Spielstand",
    cta1="▶ Spiel live verfolgen (Statistiken, Aufstellungen, Tore)", cta2="📻 Fußballradio hören",
    venue="Ort: {v}.",
    h2_time="Anstoßzeit {h} – {a} in deinem Land", th_city="Stadt", th_ko="Anstoß",
    time_note="Die Zeiten stammen vom Veranstalter und können sich ändern.",
    h2_where="Wo sieht man {h} – {a}?",
    p_where="Die wichtigen Spiele, die Uhrzeit und den übertragenden Sender findest du im <a href=\"{tv}\">Fußball-TV-Programm</a>. Wer die Kommentation ohne Bild hören möchte, öffnet das <a href=\"{radio}\">Fußball-Live-Radio</a>: Die Wiedergabe läuft weiter, während du den Spielstand verfolgst.",
    h2_links="Nützliche Links", c_comp="{lg}: Ergebnisse und Tabelle", c_club="{c}: Ergebnisse und Spielplan",
    c_tv="Fußball-TV-Programm", c_radio="Fußball-Live-Radio", c_table="Tabellen", c_all="Alle Spiele von heute",
    c_news="Fußball-News", c_scores="Live-Ergebnisse",
    h2_others="Weitere Spiele: {lg}", h2_faq="Häufige Fragen",
    q1="Wann spielt {h} gegen {a}?",
    a1="{h} – {a} ist für {date} um {time} Uhr (Pariser Zeit) angesetzt, also {zones}.",
    q2="Wo kann ich {h} – {a} live verfolgen?",
    a2="Ergebnis, Tore, Statistiken und Aufstellungen verfolgst du live auf FootLive Pro. Das TV-Programm zeigt die Sender, die wichtige Spiele übertragen, und der Tab Radio bündelt Live-Sportradios für die Kommentation.",
    q3="In welchem Wettbewerb wird {h} – {a} gespielt?",
    a3="Dieses Spiel zählt für: {lg}.", a3_venue=" Das Stadion ist {v}{p}.",
    seo_m_h2="{h} – {a} auf FootLive Pro verfolgen",
    seo_m=[
        ("", "FootLive Pro zeigt das Live-Ergebnis von {h} – {a} ({lg}), die Anstoßzeit in deinem Land, Statistiken, Aufstellungen und Tore. Der Spielstand auf dieser Seite aktualisiert sich während des Spiels automatisch."),
        ("Wie erhalte ich bei jedem Tor eine Benachrichtigung?", "Schalte oben auf der Seite die Schaltfläche „Tore“ ein: Torbenachrichtigungen (Ton, Vibration und eine Meldung mit dem Torschützen) funktionieren, solange FootLive Pro geöffnet ist. Deine Einstellung gilt für alle Seiten."),
        ("Wie erfahre ich die Anstoßzeit in meinem Land?", "Die Tabelle oben rechnet den Anstoß für Paris, London, Casablanca, Algier, Dakar und Montreal um. Für andere Zeitzonen gehst du von der Pariser Zeit aus."),
        ("Kann ich {h} – {a} im Radio hören?", "Ja: Der Tab Radio bündelt Live-Sportradios. Starte eines und verfolge hier weiter den Spielstand, der Ton läuft weiter. Das TV-Programm zeigt die Sender, die wichtige Spiele übertragen."),
    ],
    h_t="Fußballspiele heute ({d}. {mo}): Uhrzeiten und Ergebnisse | FootLive Pro",
    h_desc="Alle Fußballspiele am {date}: Anstoßzeit, Live-Ergebnis, Wettbewerb. {n} Spiele mit eigener Seite.",
    h_desc_up="Alle Fußballspiele am {date}: Anstoßzeit, Live-Ergebnis, Wettbewerb. {n} Spiele mit eigener Seite und die nächsten {u} Spiele.",
    h_h1="Fußballspiele heute: {date}",
    h_intro="Uhrzeit (Paris), Ergebnis und Status jedes Spiels. Tippe auf ein Spiel für seine Seite: Uhrzeit in deinem Land, Liveticker, Radio und TV-Programm.",
    h_empty="Heute ist kein Spiel der wichtigsten Wettbewerbe angesetzt.",
    h_oth_h2="Weitere Spiele heute", h_oth_p="Weitere Wettbewerbe und Ligen aus der ganzen Welt.",
    f_all="Alle", f_live="Live", f_post="Beendet", f_pre="Geplant", f_fav="★ Favoriten", f_none="Keine Spiele in dieser Auswahl.", d_yes="Gestern", d_today="Heute", d_tom="Morgen", fav_h="★ Meine Teams", fav_t="Diesem Team folgen", f_aria="Spiele filtern", d_aria="Tag wählen",
    h_up_h2="Nächste Spiele", h_up_p="Uhrzeit, Wettbewerb und eigene Seite jedes Spiels der kommenden Tage (Pariser Zeit).",
    seo_h_h2="Fußballspiele heute: Spielplan, Uhrzeiten und Live-Ergebnisse",
    seo_h=[
        ("", "Diese Seite bündelt alle heutigen Fußballspiele der großen Wettbewerbe: Champions League, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, nationale Pokale und Ligen weltweit. Jedes Spiel hat eine eigene Seite: Uhrzeit in deinem Land, Live-Ergebnis, Radio und TV-Programm."),
        ("Wann sind die Spiele von heute?", "Die angezeigten Uhrzeiten sind Pariser Zeit. Öffne die Seite eines Spiels, um sie für London, Casablanca, Algier, Dakar und Montreal umgerechnet zu sehen."),
        ("Wie verfolge ich ein Spiel live?", "Tippe auf ein Spiel und dann auf „Spiel live verfolgen“: Statistiken, Aufstellungen und Tore erscheinen in Echtzeit. Die Schaltfläche „Tore“ oben aktiviert die Torbenachrichtigungen."),
        ("Wo kann ich die Spiele sehen und hören?", "Das TV-Programm zeigt die Sender, die wichtige Spiele übertragen, und der Tab Radio bündelt Live-Sportradios für die Kommentation."),
    ],
    noscript="Aktiviere JavaScript, um Torbenachrichtigungen zu erhalten.",
)

# ───────────────────────── العربية ─────────────────────────
T["ar"] = dict(
    dir="rtl",
    days=["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"],
    months=["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
    datefmt="{wd} {d} {mo} {y}", first_ord="",
    tzname="بتوقيت باريس", at="الساعة",
    home="الرئيسية", mj="مباريات اليوم", mj_short="المباريات", nav_aria="التنقل في الموقع", brand_aria="FootLive Pro: الرئيسية",
    s_pre="قادمة", s_in="مباشر", s_post="انتهت", s_off="مؤجلة",
    goal="الأهداف", goal_on="إشعارات الأهداف مفعّلة", goal_off="إشعارات الأهداف متوقفة",
    goal_on_t="إيقاف إشعارات الأهداف", goal_off_t="تفعيل إشعارات الأهداف",
    lang_aria="اللغة: العربية", more="المزيد", more_aria="المزيد من الأقسام",
    short=dict(scores="النتائج", table="الترتيب", tv="التلفاز", radio="الراديو"),
    legal=[("mentions-legales.html", "إشعار قانوني"), ("confidentialite.html", "الخصوصية"), ("contact.html", "اتصل بنا"), ("a-propos.html", "من نحن")],
    footer_lang_aria="اللغة", footer_legal_aria="معلومات قانونية", footer_copy="FootLive Pro © 2026",
    zones=["باريس / بروكسل", "لندن", "الدار البيضاء", "الجزائر / تونس", "داكار / أبيدجان", "مونتريال"], zone_fmt="{t} في {c}",
    m_t1="{h} – {a}: الموعد والنتيجة المباشرة وأين تشاهد المباراة | FootLive Pro",
    m_t2="{h} – {a}: الموعد والنتيجة المباشرة | FootLive Pro",
    m_t3="نتيجة {h} – {a}: النتيجة النهائية {score} | FootLive Pro",
    m_d3="النتيجة النهائية: {h} {score} {a} ({lg})، {date}. موعد المباراة في بلدك والراديو وبرنامج التلفزيون.",
    m_desc="{h} – {a} ({lg}) يوم {date} {at} {time} ({tz}). النتيجة المباشرة وموعد المباراة في بلدك والراديو وبرنامج التلفزيون.",
    m_h1="{h} – {a}: الموعد والنتيجة والمتابعة المباشرة",
    m_sub="{lg} · {date} {at} {time} ({tz})",
    hero_aria="نتيجة المباراة",
    cta1="▶ تابع المباراة مباشرة (إحصائيات، تشكيلات، أهداف)", cta2="📻 استمع إلى راديو كرة القدم",
    venue="الملعب: {v}.",
    h2_time="موعد مباراة {h} – {a} حسب بلدك", th_city="المدينة", th_ko="صافرة البداية",
    time_note="المواعيد هي التي أعلنها المنظّم وقد تتغير.",
    h2_where="أين تشاهد مباراة {h} – {a}؟",
    p_where="ستجد المباريات المهمة وموعدها والقناة الناقلة لها في <a href=\"{tv}\">برنامج التلفزيون لكرة القدم</a>. وللاستماع إلى التعليق دون صورة، افتح <a href=\"{radio}\">راديو كرة القدم المباشر</a>: يستمر التشغيل أثناء متابعتك للنتيجة.",
    h2_links="روابط مفيدة", c_comp="{lg}: النتائج والترتيب", c_club="{c}: النتائج والمباريات",
    c_tv="برنامج التلفزيون لكرة القدم", c_radio="راديو كرة القدم المباشر", c_table="الترتيب", c_all="كل مباريات اليوم",
    c_news="أخبار كرة القدم", c_scores="النتائج المباشرة",
    h2_others="مباريات أخرى: {lg}", h2_faq="الأسئلة الشائعة",
    q1="متى تلعب {h} ضد {a}؟",
    a1="تقام مباراة {h} – {a} يوم {date} {at} {time} ({tz})، أي {zones}.",
    q2="أين أتابع مباراة {h} – {a} مباشرة؟",
    a2="يمكنك متابعة النتيجة والأهداف والإحصائيات والتشكيلة مباشرة على FootLive Pro. يعرض برنامج التلفزيون القنوات الناقلة للمباريات المهمة، ويجمع قسم الراديو إذاعات رياضية مباشرة للاستماع إلى التعليق.",
    q3="في أي مسابقة تُلعب مباراة {h} – {a}؟",
    a3="هذه المباراة ضمن: {lg}.", a3_venue=" الملعب هو {v}{p}.",
    seo_m_h2="تابع {h} – {a} على FootLive Pro",
    seo_m=[
        ("", "يعرض FootLive Pro النتيجة المباشرة لمباراة {h} – {a} ({lg}) وموعد انطلاقها في بلدك والإحصائيات والتشكيلات والأهداف. وتتحدّث النتيجة في هذه الصفحة تلقائيًا أثناء المباراة."),
        ("كيف أتلقى تنبيهًا عند كل هدف؟", "فعّل زر «الأهداف» في أعلى الصفحة: تعمل تنبيهات الأهداف (صوت واهتزاز وإشعار باسم المسجّل) ما دام FootLive Pro مفتوحًا. ويُحفظ اختيارك في جميع صفحات الموقع."),
        ("كيف أعرف موعد المباراة في بلدي؟", "يحوّل الجدول أعلاه موعد البداية إلى توقيت باريس ولندن والدار البيضاء والجزائر وداكار ومونتريال. وللمناطق الزمنية الأخرى انطلق من توقيت باريس."),
        ("هل يمكن الاستماع إلى {h} – {a} عبر الراديو؟", "نعم: يجمع قسم الراديو إذاعات رياضية مباشرة. شغّل إحداها ثم عد لمتابعة النتيجة هنا، فالصوت يستمر. ويعرض برنامج التلفزيون القنوات الناقلة للمباريات المهمة."),
    ],
    h_t="مباريات كرة القدم اليوم ({d} {mo}): المواعيد والنتائج | FootLive Pro",
    h_desc="جميع مباريات كرة القدم ليوم {date}: الموعد والنتيجة المباشرة والمسابقة. {n} مباراة لكل منها صفحتها الخاصة.",
    h_desc_up="جميع مباريات كرة القدم ليوم {date}: الموعد والنتيجة المباشرة والمسابقة. {n} مباراة لكل منها صفحتها الخاصة و{u} مباراة قادمة.",
    h_h1="مباريات كرة القدم اليوم: {date}",
    h_intro="موعد (بتوقيت باريس) ونتيجة وحالة كل مباراة. المس مباراة لفتح صفحتها: الموعد في بلدك والمتابعة المباشرة والراديو وبرنامج التلفزيون.",
    h_empty="لا توجد اليوم أي مباراة من المسابقات الكبرى.",
    h_oth_h2="مباريات أخرى اليوم", h_oth_p="مسابقات ودوريات أخرى من حول العالم.",
    f_all="الكل", f_live="مباشر", f_post="انتهت", f_pre="قادمة", f_fav="★ المفضلة", f_none="لا توجد مباريات في هذا الاختيار.", d_yes="أمس", d_today="اليوم", d_tom="غدًا", fav_h="★ فرقي", fav_t="تابع هذا الفريق", f_aria="تصفية المباريات", d_aria="اختر اليوم",
    h_up_h2="المباريات القادمة", h_up_p="الموعد والمسابقة والصفحة الخاصة بكل مباراة في الأيام المقبلة (بتوقيت باريس).",
    seo_h_h2="مباريات كرة القدم اليوم: البرنامج والمواعيد والنتائج المباشرة",
    seo_h=[
        ("", "تجمع هذه الصفحة كل مباريات كرة القدم لهذا اليوم من المسابقات الكبرى: دوري أبطال أوروبا والدوري الإنجليزي الممتاز والدوري الإسباني والدوري الإيطالي والدوري الألماني والدوري الفرنسي والكؤوس المحلية وبطولات العالم. لكل مباراة صفحتها: الموعد في بلدك والنتيجة المباشرة والراديو وبرنامج التلفزيون."),
        ("متى تُقام مباريات اليوم؟", "المواعيد المعروضة بتوقيت باريس. افتح صفحة المباراة لتراها محوّلة إلى توقيت لندن والدار البيضاء والجزائر وداكار ومونتريال."),
        ("كيف أتابع مباراة مباشرة؟", "المس مباراة ثم «تابع المباراة مباشرة»: تظهر الإحصائيات والتشكيلات والأهداف لحظة بلحظة. ويفعّل زر «الأهداف» في أعلى الصفحة تنبيهات الأهداف."),
        ("أين أشاهد المباريات وأستمع إليها؟", "يعرض برنامج التلفزيون القنوات الناقلة للمباريات المهمة، ويجمع قسم الراديو إذاعات رياضية مباشرة للاستماع إلى التعليق."),
    ],
    noscript="فعّل جافاسكريبت لتلقي تنبيهات الأهداف.",
)

for _l in LANG_ORDER:
    T[_l]["lg"] = _LG.get(_l, {})
    T[_l]["code"] = _l

# Pays (nom anglais du stade, tel que fourni par ESPN) -> fr, es, it, nl, de, ar. Sert aux blocs « Football · pays » (compétition sans nom connu).
_C = """Egypt|Égypte|Egipto|Egitto|Egypte|Ägypten|مصر
Saudi Arabia|Arabie saoudite|Arabia Saudita|Arabia Saudita|Saoedi-Arabië|Saudi-Arabien|السعودية
United Arab Emirates|Émirats arabes unis|Emiratos Árabes Unidos|Emirati Arabi Uniti|Verenigde Arabische Emiraten|Vereinigte Arabische Emirate|الإمارات
UAE|Émirats arabes unis|Emiratos Árabes Unidos|Emirati Arabi Uniti|Verenigde Arabische Emiraten|Vereinigte Arabische Emirate|الإمارات
Qatar|Qatar|Catar|Qatar|Qatar|Katar|قطر
Morocco|Maroc|Marruecos|Marocco|Marokko|Marokko|المغرب
Algeria|Algérie|Argelia|Algeria|Algerije|Algerien|الجزائر
Tunisia|Tunisie|Túnez|Tunisia|Tunesië|Tunesien|تونس
Libya|Libye|Libia|Libia|Libië|Libyen|ليبيا
Jordan|Jordanie|Jordania|Giordania|Jordanië|Jordanien|الأردن
Iraq|Irak|Irak|Iraq|Irak|Irak|العراق
Iran|Iran|Irán|Iran|Iran|Iran|إيران
Kuwait|Koweït|Kuwait|Kuwait|Koeweit|Kuwait|الكويت
Oman|Oman|Omán|Oman|Oman|Oman|عُمان
Bahrain|Bahreïn|Baréin|Bahrein|Bahrein|Bahrain|البحرين
Lebanon|Liban|Líbano|Libano|Libanon|Libanon|لبنان
Syria|Syrie|Siria|Siria|Syrië|Syrien|سوريا
Turkey|Turquie|Turquía|Turchia|Turkije|Türkei|تركيا
Türkiye|Turquie|Turquía|Turchia|Turkije|Türkei|تركيا
South Africa|Afrique du Sud|Sudáfrica|Sudafrica|Zuid-Afrika|Südafrika|جنوب أفريقيا
Nigeria|Nigeria|Nigeria|Nigeria|Nigeria|Nigeria|نيجيريا
Ghana|Ghana|Ghana|Ghana|Ghana|Ghana|غانا
Senegal|Sénégal|Senegal|Senegal|Senegal|Senegal|السنغال
Ivory Coast|Côte d’Ivoire|Costa de Marfil|Costa d’Avorio|Ivoorkust|Elfenbeinküste|ساحل العاج
Cameroon|Cameroun|Camerún|Camerun|Kameroen|Kamerun|الكاميرون
Kenya|Kenya|Kenia|Kenya|Kenia|Kenia|كينيا
Brazil|Brésil|Brasil|Brasile|Brazilië|Brasilien|البرازيل
Argentina|Argentine|Argentina|Argentina|Argentinië|Argentinien|الأرجنتين
Chile|Chili|Chile|Cile|Chili|Chile|تشيلي
Colombia|Colombie|Colombia|Colombia|Colombia|Kolumbien|كولومبيا
Uruguay|Uruguay|Uruguay|Uruguay|Uruguay|Uruguay|الأوروغواي
Paraguay|Paraguay|Paraguay|Paraguay|Paraguay|Paraguay|باراغواي
Peru|Pérou|Perú|Perù|Peru|Peru|بيرو
Ecuador|Équateur|Ecuador|Ecuador|Ecuador|Ecuador|الإكوادور
Venezuela|Venezuela|Venezuela|Venezuela|Venezuela|Venezuela|فنزويلا
Mexico|Mexique|México|Messico|Mexico|Mexiko|المكسيك
USA|États-Unis|Estados Unidos|Stati Uniti|Verenigde Staten|USA|الولايات المتحدة
United States|États-Unis|Estados Unidos|Stati Uniti|Verenigde Staten|USA|الولايات المتحدة
Canada|Canada|Canadá|Canada|Canada|Kanada|كندا
Costa Rica|Costa Rica|Costa Rica|Costa Rica|Costa Rica|Costa Rica|كوستاريكا
Japan|Japon|Japón|Giappone|Japan|Japan|اليابان
South Korea|Corée du Sud|Corea del Sur|Corea del Sud|Zuid-Korea|Südkorea|كوريا الجنوبية
China|Chine|China|Cina|China|China|الصين
Australia|Australie|Australia|Australia|Australië|Australien|أستراليا
India|Inde|India|India|India|Indien|الهند
Thailand|Thaïlande|Tailandia|Thailandia|Thailand|Thailand|تايلاند
Indonesia|Indonésie|Indonesia|Indonesia|Indonesië|Indonesien|إندونيسيا
Uzbekistan|Ouzbékistan|Uzbekistán|Uzbekistan|Oezbekistan|Usbekistan|أوزبكستان
England|Angleterre|Inglaterra|Inghilterra|Engeland|England|إنجلترا
Scotland|Écosse|Escocia|Scozia|Schotland|Schottland|اسكتلندا
Wales|Pays de Galles|Gales|Galles|Wales|Wales|ويلز
Spain|Espagne|España|Spagna|Spanje|Spanien|إسبانيا
Italy|Italie|Italia|Italia|Italië|Italien|إيطاليا
Germany|Allemagne|Alemania|Germania|Duitsland|Deutschland|ألمانيا
France|France|Francia|Francia|Frankrijk|Frankreich|فرنسا
Portugal|Portugal|Portugal|Portogallo|Portugal|Portugal|البرتغال
Netherlands|Pays-Bas|Países Bajos|Paesi Bassi|Nederland|Niederlande|هولندا
Belgium|Belgique|Bélgica|Belgio|België|Belgien|بلجيكا
Switzerland|Suisse|Suiza|Svizzera|Zwitserland|Schweiz|سويسرا
Austria|Autriche|Austria|Austria|Oostenrijk|Österreich|النمسا
Greece|Grèce|Grecia|Grecia|Griekenland|Griechenland|اليونان
Poland|Pologne|Polonia|Polonia|Polen|Polen|بولندا
Czech Republic|Tchéquie|Chequia|Cechia|Tsjechië|Tschechien|التشيك
Czechia|Tchéquie|Chequia|Cechia|Tsjechië|Tschechien|التشيك
Denmark|Danemark|Dinamarca|Danimarca|Denemarken|Dänemark|الدنمارك
Sweden|Suède|Suecia|Svezia|Zweden|Schweden|السويد
Norway|Norvège|Noruega|Norvegia|Noorwegen|Norwegen|النرويج
Finland|Finlande|Finlandia|Finlandia|Finland|Finnland|فنلندا
Russia|Russie|Rusia|Russia|Rusland|Russland|روسيا
Ukraine|Ukraine|Ucrania|Ucraina|Oekraïne|Ukraine|أوكرانيا
Romania|Roumanie|Rumanía|Romania|Roemenië|Rumänien|رومانيا
Bulgaria|Bulgarie|Bulgaria|Bulgaria|Bulgarije|Bulgarien|بلغاريا
Serbia|Serbie|Serbia|Serbia|Servië|Serbien|صربيا
Croatia|Croatie|Croacia|Croazia|Kroatië|Kroatien|كرواتيا
Hungary|Hongrie|Hungría|Ungheria|Hongarije|Ungarn|المجر
Cyprus|Chypre|Chipre|Cipro|Cyprus|Zypern|قبرص
Ireland|Irlande|Irlanda|Irlanda|Ierland|Irland|أيرلندا
Northern Ireland|Irlande du Nord|Irlanda del Norte|Irlanda del Nord|Noord-Ierland|Nordirland|أيرلندا الشمالية"""
_CIDX = {"fr": 1, "es": 2, "it": 3, "nl": 4, "de": 5, "ar": 6}
COUNTRY = {}
for _row in _C.split("\n"):
    _p = _row.split("|")
    COUNTRY[_p[0]] = _p
_FB = {"fr": "Football", "en": "Football", "es": "Fútbol", "it": "Calcio", "nl": "Voetbal", "de": "Fußball", "ar": "كرة القدم"}


def country_lg(lg, lang):
    """« Football · Egypt » -> « Football · Égypte » (« Fútbol · Egipto », « كرة القدم · مصر »…). Pays inconnu : nom d'origine."""
    if not lg.startswith("Football · "):
        return lg
    c = lg[len("Football · "):]
    row = COUNTRY.get(c)
    name = c if (lang == "en" or not row) else row[_CIDX[lang]]
    return f"{_FB.get(lang, 'Football')} · {name}"

