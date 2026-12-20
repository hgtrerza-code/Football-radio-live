#!/bin/sh
# Régénère les pages d'onglets (radio, classements, actus, foot féminin, programme TV, sélections, langues)
# à partir de index.html : remet d'abord les scripts dans les pages, lance les générateurs, puis les ressort.
set -e
cd "$(dirname "$0")/.."
python3 scripts/internalize_js.py
[ -f make_tab_pages.py ] && python3 make_tab_pages.py
[ -f make_lang_tab_pages.py ] && python3 make_lang_tab_pages.py
[ -f make_selections_page.py ] && python3 make_selections_page.py
[ -f scripts/make_legal_pages.py ] && python3 scripts/make_legal_pages.py
python3 scripts/externalize_js.py
python3 scripts/externalize_css.py
