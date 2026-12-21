#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FootLive Pro : écrit l'aperçu STATIQUE des matchs du jour (HTML visible par Google sans JavaScript) en bas de
l'accueil des 6 autres langues (en, es, it, nl, de, ar), comme update-apercu.mjs le fait pour le français.

Source : matchs-du-jour.json (écrit par update-apercu.mjs). Les liens pointent vers les pages de match traduites
(/<langue>/matchs/<equipes>-<id>.html), qui existent pour les matchs de la liste « matches » du JSON.
Le bloc est placé entre <!--APERCU-START--> et <!--APERCU-END--> ; au chargement, le JavaScript de la page le remplace
par la version en direct (heures locales, scores). Relançable sans danger : à lancer à la racine du dépôt.
Usage : python3 scripts/apercu_langues.py"""
import html, json, os, re, sys
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from match_i18n import T  # noqa: E402
from generate_match_pages import lg_name, page_name  # noqa: E402

PARIS = ZoneInfo("Europe/Paris")
esc = lambda s: html.escape(str(s if s is not None else ""), quote=True)
TXT = {
 "en": dict(aria="Today’s football matches preview", h2="Football matches today: ", upd="Preview updated at {t} (Paris time). Live scores update in the app above.",
            more="… and {n} more matches in the app above.", all="All today’s matches: kick-off times, scores and dedicated pages", none="No match from the main competitions is scheduled today."),
 "es": dict(aria="Resumen de los partidos de fútbol de hoy", h2="Partidos de fútbol de hoy: ", upd="Resumen actualizado a las {t} (hora de París). Los resultados en directo se actualizan en la aplicación de arriba.",
            more="… y {n} partidos más en la aplicación de arriba.", all="Todos los partidos de hoy: horarios, resultados y páginas dedicadas", none="Hoy no hay partidos de las principales competiciones."),
 "it": dict(aria="Anteprima delle partite di calcio di oggi", h2="Partite di calcio di oggi: ", upd="Anteprima aggiornata alle {t} (ora di Parigi). I risultati in diretta si aggiornano nell’app qui sopra.",
            more="… e altre {n} partite nell’app qui sopra.", all="Tutte le partite di oggi: orari, risultati e pagine dedicate", none="Oggi non ci sono partite delle principali competizioni."),
 "nl": dict(aria="Overzicht van de voetbalwedstrijden van vandaag", h2="Voetbalwedstrijden van vandaag: ", upd="Overzicht bijgewerkt om {t} (Parijse tijd). Live uitslagen worden bijgewerkt in de app hierboven.",
            more="… en nog {n} wedstrijden in de app hierboven.", all="Alle wedstrijden van vandaag: tijden, uitslagen en aparte pagina’s", none="Vandaag staan er geen wedstrijden van de belangrijkste competities op het programma."),
 "de": dict(aria="Übersicht der heutigen Fußballspiele", h2="Fußballspiele heute: ", upd="Übersicht aktualisiert um {t} Uhr (Pariser Zeit). Live-Ergebnisse aktualisieren sich in der App oben.",
            more="… und {n} weitere Spiele in der App oben.", all="Alle Spiele von heute: Anstoßzeiten, Ergebnisse und eigene Seiten", none="Heute stehen keine Spiele der wichtigsten Wettbewerbe an."),
 "ar": dict(aria="ملخص مباريات كرة القدم اليوم", h2="مباريات كرة القدم اليوم: ", upd="حُدّث الملخص عند {t} (بتوقيت باريس). تتحدث النتائج المباشرة في التطبيق أعلاه.",
            more="… و{n} مباريات أخرى في التطبيق أعلاه.", all="كل مباريات اليوم: المواعيد والنتائج وصفحات مخصصة", none="لا توجد اليوم مباريات من أهم البطولات."),
}


def tl(u, px):
    if not u or not str(u).startswith("https://"):
        return ""
    src = "https://a.espncdn.com/combiner/i?img=" + u[len("https://a.espncdn.com"):] + f"&w={px*3}&h={px*3}" if u.startswith("https://a.espncdn.com/i/") else u
    return (f'<img src="{esc(src)}" alt="" width="{px}" height="{px}" loading="lazy" decoding="async" referrerpolicy="no-referrer" '
            'style="vertical-align:-3px;margin-inline-end:5px;object-fit:contain" onerror="this.remove()">')


def section(lang, d):
    t, x = T[lang], TXT[lang]
    gen = datetime.fromisoformat(d["generated"].replace("Z", "+00:00")).astimezone(PARIS)
    day = datetime.fromisoformat(d["date"] + "T12:00:00")
    longd = t["datefmt"].format(wd=t["days"][day.weekday()], d=day.day, ord=t["first_ord"] if day.day == 1 else "", mo=t["months"][day.month - 1], y=day.year)
    st = {"pre": t["s_pre"], "in": t["s_in"], "post": t["s_post"], "off": t["s_off"]}
    groups = {}
    for m in d["matches"]:
        groups.setdefault(m["lg"], []).append(m)
    body = ""
    for lg, ms in groups.items():
        body += "<h3>" + tl((next((m for m in ms if m.get("ll")), {})).get("ll"), 18) + esc(lg_name(lg, t)) + "</h3><ul>"
        for m in ms:
            start = datetime.fromisoformat(m["start"].replace("Z", "+00:00")).astimezone(PARIS)
            score = " – " if m["state"] in ("pre", "off") or m.get("h") is None or m.get("a") is None else f' {m["h"]}–{m["a"]} '
            label = st.get(m["state"], st["pre"]) if m["state"] != "in" else st["in"] + (", " + m["label"] if m.get("label") else "")
            body += (f'<li><time datetime="{esc(m["start"])}">{start:%H:%M}</time> — <a href="/{lang}/matchs/{page_name(m)}.html">'
                     f'{tl(m.get("hl"), 16)}{esc(m["home"])}{score}{tl(m.get("al"), 16)}{esc(m["away"])}</a> <small>({esc(label)})</small></li>')
        body += "</ul>"
    if not d["matches"]:
        body = f'<p>{esc(x["none"])}</p>'
    if d.get("extra", 0) > 0:
        body += f'<p>{esc(x["more"].replace("{n}", str(d["extra"])))}</p>'
    return ('<!--APERCU-START--><section id="apercu-matchs" aria-label="' + esc(x["aria"]) + '"><h2>' + esc(x["h2"] + longd) + "</h2>"
            '<p class="ap-upd">' + esc(x["upd"].replace("{t}", f"{gen:%H:%M}")) + "</p>" + body +
            f'<p><a href="/{lang}/matchs-du-jour.html">{esc(x["all"])}</a></p></section><!--APERCU-END-->')


def main():
    d = json.load(open("matchs-du-jour.json", encoding="utf8"))
    re_marks = re.compile(r"<!--APERCU-START-->[\s\S]*?<!--APERCU-END-->")
    re_empty = re.compile(r'<section id="apercu-matchs"[^>]*></section>')
    for lang in TXT:
        f = f"{lang}/index.html"
        h = open(f, encoding="utf8").read()
        sec = section(lang, d)
        # emplacement manquant : on le recrée après la note de la page
        if not re_marks.search(h) and not re_empty.search(h):
            h = h.replace('<p class="note" id="static-note"></p>', '<p class="note" id="static-note"></p>\n        <!--APERCU-START--><!--APERCU-END-->', 1)
        # le script de la page reconstruit l'aperçu en français : on le réserve aux pages françaises
        js = 'var sec = document.getElementById("apercu-matchs"); if (!sec) return true;'
        guard = ' if (document.documentElement.lang !== "fr") return true;'
        if guard not in h:
            h = h.replace(js, js + guard)
        css = '<style>#apercu-matchs::after{content:"▼"}#apercu-matchs.open::after{content:"▲"}</style>'
        sec = sec.replace('</section>', css + '</section>')
        if re_marks.search(h):
            new = re_marks.sub(lambda _: sec, h)
        elif re_empty.search(h):
            new = re_empty.sub(lambda _: sec, h, count=1)
        else:
            # pas d'emplacement d'aperçu dans cette page (retiré volontairement) : on passe, sans faire échouer tout le travail
            print(f"{f} : pas d'emplacement d'aperçu, page ignorée")
            continue
        if new != h:
            open(f, "w", encoding="utf8").write(new)
            print(f, ": aperçu mis à jour")


if __name__ == "__main__":
    main()
