#!/usr/bin/env python3
"""Crea index.html, la pagina con le sole sezioni CORNER.

Prende site/page.html (struttura, menu, script) e site/page.css, mette data e tema
e lascia il segnaposto <!-- CORNER-SECTION -->, che corner_multi.py riempie.
"""
import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
THEME_OPTIONS = '<option value="notte">Notte verde</option><option value="chiaro">Chiaro</option><option value="oceano">Oceano</option><option value="bordeaux">Bordeaux</option><option value="tramonto">Tramonto</option><option value="viola">Viola</option><option value="cielo">Cielo</option><option value="carta">Carta</option><option value="foresta">Foresta</option><option value="stadio">Stadio</option>'


def main():
    now = datetime.datetime.now(ZoneInfo("Europe/Rome")).strftime("%d/%m/%Y %H:%M")
    page = (ROOT / "site" / "page.html").read_text(encoding="utf-8")
    css = (ROOT / "site" / "page.css").read_text(encoding="utf-8")
    page = page.replace("__CSS__", css).replace("__THEMEOPTS__", THEME_OPTIONS).replace("__NOW__", now)
    for left in ("__CSS__", "__THEMEOPTS__", "__NOW__"):
        if left in page:
            raise SystemExit(f"Segnaposto rimasto nella pagina: {left}")
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"index.html creato ({len(page)} byte)", flush=True)


if __name__ == "__main__":
    main()
