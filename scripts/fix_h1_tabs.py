#!/usr/bin/env python3
"""Donne à chaque page d'onglet (radio, classements, programme TV, actus, foot féminin) un H1 propre à son sujet.
Avant : le texte du H1 (partie sr-only) était celui de l'accueil sur toutes ces pages.
Sûr et idempotent : ne touche une page que si son H1 est encore identique à celui de l'accueil de la même langue."""
import html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["", "en", "es", "it", "nl", "de", "ar"]
TABS = ["radio", "classements", "programme-tv", "actualites", "football-feminin"]
RX = re.compile(r'(<h1[^>]*>.*?<span class="sr-only">)(.*?)(</span></h1>)', re.S)


def read(p):
    return open(p, encoding="utf-8").read()


def main():
    n = 0
    for l in LANGS:
        home = os.path.join(ROOT, l, "index.html")
        if not os.path.exists(home):
            continue
        mh = RX.search(read(home))
        if not mh:
            continue
        home_txt = mh.group(2)
        for tab in TABS:
            p = os.path.join(ROOT, l, tab + ".html")
            if not os.path.exists(p):
                continue
            s = read(p)
            m, t = RX.search(s), re.search(r"<title>(.*?)</title>", s, re.S)
            if not m or not t or m.group(2) != home_txt:
                continue
            subject = re.sub(r"\s*\|\s*FootLive Pro\s*$", "", html.unescape(t.group(1)).strip())
            new = " – " + html.escape(subject, quote=False)
            s2 = s[:m.start(2)] + new + s[m.end(2):]
            open(p, "w", encoding="utf-8").write(s2)
            n += 1
    print(f"H1 corrigés : {n}")


if __name__ == "__main__":
    main()
