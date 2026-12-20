#!/usr/bin/env python3
"""Déplace les gros blocs <style> (plus de 5 Ko) des pages vers /css/<empreinte>.css.
Même principe que externalize_js.py : le bloc reste au même endroit (ordre de cascade identique),
le nom du fichier est l'empreinte du contenu (cache sûr), idempotent, anciens fichiers inutilisés supprimés.
Usage : python3 scripts/externalize_css.py [dossier]"""
import glob, hashlib, os, re, sys

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN = 5000
INLINE = re.compile(r"<style>(.*?)</style>", re.S)
REF = re.compile(r'<link rel="stylesheet" href="/css/([0-9a-f]{12})\.css">')


def pages():
    out = glob.glob(os.path.join(ROOT, "*.html"))
    for d in sorted(glob.glob(os.path.join(ROOT, "??"))):
        out += glob.glob(os.path.join(d, "*.html"))
    return sorted(out)


def main():
    os.makedirs(os.path.join(ROOT, "css"), exist_ok=True)
    n_pages = n_new = 0
    used = set()
    for p in pages():
        s = open(p, encoding="utf-8").read()

        def sub(m):
            nonlocal n_new
            code = m.group(1)
            if len(code) < MIN:
                return m.group(0)
            h = hashlib.sha1(code.encode("utf-8")).hexdigest()[:12]
            f = os.path.join(ROOT, "css", h + ".css")
            if not os.path.exists(f):
                open(f, "w", encoding="utf-8", newline="").write(code)
                n_new += 1
            return f'<link rel="stylesheet" href="/css/{h}.css">'

        t = INLINE.sub(sub, s)
        if t != s:
            open(p, "w", encoding="utf-8", newline="").write(t)
            n_pages += 1
        used.update(REF.findall(t))
    removed = 0
    for f in glob.glob(os.path.join(ROOT, "css", "*.css")):
        if os.path.basename(f)[:-4] not in used:
            os.remove(f)
            removed += 1
    print(f"Pages modifiées : {n_pages} | nouveaux fichiers css : {n_new} | anciens supprimés : {removed}")


if __name__ == "__main__":
    main()
