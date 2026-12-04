#!/usr/bin/env python3
"""Déplace les gros scripts écrits dans les pages (plus de 20 Ko) vers /js/<empreinte>.js.

Pourquoi : chaque page pesait 450 à 530 Ko dont environ 350 Ko de JavaScript répété. Le navigateur garde maintenant
ce fichier en cache et les pages HTML sont environ 3 fois plus légères (meilleur LCP / Core Web Vitals).

Sûr :
- le script reste au même endroit, sans defer ni async : l'ordre d'exécution est strictement identique ;
- le nom du fichier est l'empreinte de son contenu : tout changement du script crée un nouveau nom,
  donc aucun visiteur ne garde une ancienne version en cache ;
- idempotent : peut être relancé autant de fois que nécessaire ;
- les anciens fichiers /js/ qui ne sont plus utilisés par aucune page sont supprimés.

Les petits scripts (< 20 Ko), les JSON-LD et les scripts avec src= ne sont pas touchés.
Usage : python3 scripts/externalize_js.py [dossier]   (par défaut : la racine du site)"""
import glob, hashlib, os, re, sys

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN = 20000
INLINE = re.compile(r"<script>(.*?)</script>", re.S)
REF = re.compile(r'<script src="/js/([0-9a-f]{12})\.js"></script>')


def pages():
    out = glob.glob(os.path.join(ROOT, "*.html"))
    for d in sorted(glob.glob(os.path.join(ROOT, "??"))):
        out += glob.glob(os.path.join(d, "*.html"))
    return sorted(out)


def main():
    os.makedirs(os.path.join(ROOT, "js"), exist_ok=True)
    n_pages = n_new = 0
    for p in pages():
        s = open(p, encoding="utf-8").read()

        def sub(m):
            nonlocal n_new
            code = m.group(1)
            if len(code) < MIN:
                return m.group(0)
            h = hashlib.sha1(code.encode("utf-8")).hexdigest()[:12]
            f = os.path.join(ROOT, "js", h + ".js")
            if not os.path.exists(f):
                with open(f, "w", encoding="utf-8", newline="") as fh:
                    fh.write(code)
                n_new += 1
            return '<script src="/js/%s.js"></script>' % h

        t = INLINE.sub(sub, s)
        if t != s:
            open(p, "w", encoding="utf-8", newline="").write(t)
            n_pages += 1
    # nettoyage : fichiers /js/ qu'aucune page n'utilise plus
    used = set()
    for p in pages():
        used |= set(REF.findall(open(p, encoding="utf-8").read()))
    removed = 0
    for f in glob.glob(os.path.join(ROOT, "js", "*.js")):
        if os.path.basename(f)[:-3] not in used:
            os.remove(f); removed += 1
    print(f"Pages modifiées : {n_pages} | nouveaux fichiers js : {n_new} | anciens supprimés : {removed}")


if __name__ == "__main__":
    main()
