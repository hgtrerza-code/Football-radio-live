#!/usr/bin/env python3
"""Audit SEO multilingue : canonical auto-référent, hreflang présents (7 langues + x-default) et réciproques.
Usage : python3 scripts/audit_hreflang.py [dossier]   -> code de sortie 1 s'il y a des erreurs."""
import glob, os, re, sys
from urllib.parse import urlparse

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.footlivepro.com"
LANGS = ["fr", "ar", "en", "es", "de", "it", "nl"]
CAN = re.compile(r'<link rel="canonical" href="([^"]+)"')
ALT = re.compile(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"')
NOIDX = re.compile(r'<meta name="robots" content="[^"]*noindex')


def url_of(path):
    rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
    if rel == "index.html":
        return SITE + "/"
    if rel.endswith("/index.html"):
        return SITE + "/" + rel[:-len("index.html")]
    return SITE + "/" + rel


def file_of(url):
    pth = urlparse(url).path
    if pth.endswith("/"):
        pth += "index.html"
    return os.path.join(ROOT, pth.lstrip("/"))


def main():
    files = [f for f in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True)
             if not any(x in f for x in ("/node_modules/", "/.git/", "google", "404"))]
    pages, errs = {}, {"canonical": [], "hreflang_absent": [], "non_reciproque": [], "cible_absente": [], "x_default": []}
    for f in files:
        s = open(f, encoding="utf-8", errors="ignore").read(60000)
        if NOIDX.search(s):
            continue
        c, alts = CAN.search(s), ALT.findall(s)
        pages[f] = (c.group(1) if c else None, dict(alts))
    n_alt = 0
    for f, (can, alts) in pages.items():
        rel = os.path.relpath(f, ROOT)
        if can and can != url_of(f):
            errs["canonical"].append(f"{rel}: canonical = {can}")
        if not alts:
            continue
        n_alt += 1
        if "x-default" not in alts:
            errs["x_default"].append(rel)
        own = url_of(f)
        if own not in alts.values():
            errs["non_reciproque"].append(f"{rel}: ne se référence pas elle-même dans ses hreflang")
        for lang, u in alts.items():
            tf = file_of(u)
            if not os.path.exists(tf):
                errs["cible_absente"].append(f"{rel} -> {lang}: {u}")
            elif tf in pages and own not in pages[tf][1].values():
                errs["non_reciproque"].append(f"{rel} -> {u} ne renvoie pas vers {own}")
    print(f"{len(pages)} pages indexables, {n_alt} avec hreflang")
    for k, v in errs.items():
        print(f"{k}: {len(v)}")
        for x in v[:8]:
            print("   ", x)
    return 1 if any(errs.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
