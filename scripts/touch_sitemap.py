#!/usr/bin/env python3
"""Met à jour <lastmod> (date du jour, Paris) dans les sitemaps, uniquement pour les pages dont le contenu est
régénéré automatiquement (celles qui contiennent le repère APERCU-START). Les autres dates ne sont pas touchées."""
import glob, os, re
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.footlivepro.com/"
today = datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y-%m-%d")
URL = re.compile(r"(<url>\s*<loc>(.*?)</loc>\s*<lastmod>)([^<]*)(</lastmod>)", re.S)


def live(loc):
    rel = loc.replace(SITE, "")
    rel = rel + "index.html" if rel == "" or rel.endswith("/") else rel
    p = os.path.join(ROOT, rel)
    try:
        return "<!--APERCU-START-->" in open(p, encoding="utf-8").read()
    except OSError:
        return False


n = 0
for sm in ("sitemap.xml", "sitemap-langues-accueil.xml", "sitemap-langues-competitions.xml"):
    p = os.path.join(ROOT, sm)
    if not os.path.exists(p):
        continue
    s = open(p, encoding="utf-8").read()
    s2 = URL.sub(lambda m: m.group(1) + (today if live(m.group(2)) else m.group(3)) + m.group(4), s)
    if s2 != s:
        open(p, "w", encoding="utf-8").write(s2); n += 1
print(f"sitemaps mis à jour : {n} ({today})")
