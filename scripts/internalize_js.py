#!/usr/bin/env python3
"""Opération inverse de externalize_js.py : remet les scripts /js/<empreinte>.js directement dans les pages.
À lancer AVANT make_tab_pages.py, make_lang_tab_pages.py ou make_selections_page.py (ils modifient le texte du script
dans index.html). Utiliser plutôt scripts/regen_onglets.sh qui enchaîne tout.
Usage : python3 scripts/internalize_js.py [dossier]"""
import glob, os, re, sys

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = re.compile(r'<script src="/js/([0-9a-f]{12})\.js"></script>')
CSS = re.compile(r'<link rel="stylesheet" href="/css/([0-9a-f]{12})\.css">')


def main():
    files = glob.glob(os.path.join(ROOT, "*.html"))
    for d in sorted(glob.glob(os.path.join(ROOT, "??"))):
        files += glob.glob(os.path.join(d, "*.html"))
    n = 0
    for p in sorted(files):
        s = open(p, encoding="utf-8").read()

        def sub(m):
            f = os.path.join(ROOT, "js", m.group(1) + ".js")
            return "<script>" + open(f, encoding="utf-8", newline="").read() + "</script>" if os.path.exists(f) else m.group(0)

        def subcss(m):
            f = os.path.join(ROOT, "css", m.group(1) + ".css")
            return "<style>" + open(f, encoding="utf-8", newline="").read() + "</style>" if os.path.exists(f) else m.group(0)

        t = CSS.sub(subcss, REF.sub(sub, s))
        if t != s:
            open(p, "w", encoding="utf-8", newline="").write(t); n += 1
    print(f"Pages remises en ligne : {n}")


if __name__ == "__main__":
    main()
