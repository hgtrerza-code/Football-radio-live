#!/usr/bin/env python3
import os
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(".")
LANG_DIRS = ["", "ar", "en", "es", "de", "it", "nl"]

MOIS_FR = [
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre"
]
JOURS_FR = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]

H1_BY_LANG = {
    "": "Scores de football en direct, résultats et programme TV",
    "ar": "نتائج مباريات كرة القدم مباشر اليوم وجدول البث التلفزيوني",
    "en": "Live Football Scores, Results & TV Schedule Today",
    "es": "Resultados de fútbol en vivo, marcadores y programación TV",
    "de": "Fußball Live-Ergebnisse, Spielstände und TV-Programm",
    "it": "Risultati calcio in diretta, punteggi e programma TV",
    "nl": "Live voetbaluitslagen, standen en tv-programma vandaag",
}


def clean_corrupt_files() -> int:
    removed = 0
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts:
            continue
        if "matchs" in path.parts and path.stat().st_size < 500:
            path.unlink()
            removed += 1
    return removed


def patch_index_file(index_path: Path, lang_code: str, date_fr: str, day_num: int) -> bool:
    if not index_path.exists():
        return False

    html = index_path.read_text(encoding="utf-8", errors="ignore")
    original = html

    # 1. Convertir les anciens H1 de marque en <span>
    html = re.sub(
        r"<h1([^>]*)>(.*?Foot[Ll]ive\s*Pro.*?)</h1>",
        r"<span\1>\2</span>",
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )

    # 2. Ajouter un H1 SEO unique si absent
    if not re.search(r"<h1\b", html, flags=re.IGNORECASE):
        h1_text = H1_BY_LANG.get(lang_code, H1_BY_LANG[""])
        h1_block = (
            f'<section class="hero-seo-banner" style="padding:12px 16px 4px;max-width:1200px;margin:0 auto;">'
            f'<h1 id="main-seo-title" style="font-size:1.35rem;font-weight:700;margin:0 0 4px;">{h1_text}</h1>'
            f'</section>\n'
        )
        if re.search(r"<main\b[^>]*>", html, flags=re.IGNORECASE):
            html = re.sub(r"(<main\b[^>]*>)", rf"\1\n{h1_block}", html, count=1, flags=re.IGNORECASE)
        elif re.search(r"</header>", html, flags=re.IGNORECASE):
            html = re.sub(r"(</header>)", rf"\1\n{h1_block}", html, count=1, flags=re.IGNORECASE)

    # 3. Supprimer le texte brut "Erreur" isolé dans le HTML
    html = re.sub(r">\s*Erreur\s*<", "><", html)

    # 4. Synchroniser la date statique FR pour Googlebot
    if lang_code == "":
        html = re.sub(
            r"(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)\s+\d{1,2}\s+[a-zéûîôà]+\s+20\d{2}",
            date_fr,
            html,
            flags=re.IGNORECASE,
        )
        html = re.sub(r"AUJ\.\s*\d{1,2}", f"AUJ. {day_num}", html, flags=re.IGNORECASE)

    # 5. Injecter <script src="/fix-home.js" defer></script>
    script_tag = '<script src="/fix-home.js" defer></script>'
    if "fix-home.js" not in html and "</body>" in html:
        html = html.replace("</body>", f"  {script_tag}\n</body>")

    if html != original:
        index_path.write_text(html, encoding="utf-8")
        return True
    return False


def main():
    now = datetime.now()
    date_fr = f"{JOURS_FR[now.weekday()]} {now.day} {MOIS_FR[now.month - 1]} {now.year}"

    removed = clean_corrupt_files()
    updated = 0
    for lang in LANG_DIRS:
        target = ROOT / lang / "index.html" if lang else ROOT / "index.html"
        if patch_index_file(target, lang, date_fr, now.day):
            updated += 1

    print(f"Fichiers corrompus supprimés : {removed} | Pages index mises à jour : {updated}")


if __name__ == "__main__":
    main()
