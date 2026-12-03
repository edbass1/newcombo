#!/usr/bin/env python3
"""Genera CORNER 6-8, 9-11 e 12-14 dagli stessi CSV.

La fascia 9-11 resta quella di corner.py. Le altre due usano lo stesso
calcolo: cambia solo quali totali di corner contano come uscita.
"""
import os
from pathlib import Path
import corner as c
import corner_adamchoi as adam

BANDS = (
    ("corner-6-8", "CORNER 6-8", 6, 8, "_6_8"),
    ("corner", "CORNER 9-11", 9, 11, ""),
    ("corner-12-14", "CORNER 12-14", 12, 14, "_12_14"),
)
TEXT_STEMS = (
    ("ritardi", "corner_ritardi"),
    ("sotto", "corner_sottofrequenze"),
    ("saltati", "corner_saltati"),
    ("freq", "corner_frequenza"),
    ("repeat", "corner_ripetizioni"),
    ("prossime", "corner_prossime"),
)
NAV = (
    '<a class="ssm" href="#corner-6-8">CORNER 6-8</a>'
    '<a class="ssm" href="#corner">CORNER 9-11</a>'
    '<a class="ssm" href="#corner-12-14">CORNER 12-14</a>'
)


def with_band(source, low, high):
    """Copia gli storici e marca l'uscita sulla fascia richiesta."""
    tagged = {}
    for div, seasons in source.items():
        tagged[div] = {}
        for season, matches in seasons.items():
            tagged[div][season] = [
                {**match, "hit": low <= match["total"] <= high}
                for match in matches
            ]
    return tagged


def adapt(text, low, high, event):
    """Sostituisce solo le frasi della fascia 9-11. I numeri delle squadre restano."""
    if (low, high) == (9, 11):
        return text
    span = f"{low}-{high}"
    phrase = f"{low}, {low + 1} o {high}"
    return (
        text.replace("9, 10 o 11", phrase)
        .replace("9-11", span)
        .replace("CORNER 9-11 |", event + " |")
    )


def adapt_markup(section, section_id, low, high, event):
    """Identificatori propri per il pulsante di copia, così le tre sezioni non si mescolano."""
    section = adapt(section, low, high, event)
    if section_id == "corner":
        return section
    suffix = section_id[len("corner"):]
    return (
        section.replace('id="copy-corner-bar"', f'id="copy-corner-bar{suffix}"')
        .replace('id="copy-corner-today"', f'id="copy-corner-today{suffix}"')
        .replace('id="copy-corner-days"', f'id="copy-corner-days{suffix}"')
        .replace("getElementById('copy-corner-days')", f"getElementById('copy-corner-days{suffix}')")
        .replace("#copy-corner-today", f"#copy-corner-today{suffix}")
        .replace('href="#corner"', f'href="#{section_id}"')
        .replace("getElementById('corner')", f"getElementById('{section_id}')")
    )


def write_texts(texts, suffix):
    for key, stem in TEXT_STEMS:
        path = Path(f"{stem}{suffix}.txt")
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(texts[key], encoding="utf-8")
        os.replace(tmp, path)


def install(page, block):
    start, end = "<!-- CORNER-SECTION -->", "<!-- /CORNER-SECTION -->"
    if start in page and end in page:
        page = page[:page.index(start)] + block + page[page.index(end) + len(end):]
    else:
        needle = '<button id="totop"'
        if needle not in page:
            raise SystemExit("Pagina senza punto di inserimento per CORNER.")
        page = page.replace(needle, block + "\n" + needle, 1)
    old_nav = '<a class="ssm" href="#corner">CORNER</a>'
    if old_nav in page:
        page = page.replace(old_nav, NAV, 1)
    elif '<a class="ssm" href="#corner-6-8">' not in page:
        if '<a class="ssm" href="#corner">CORNER 9-11</a>' in page:
            page = page.replace(
                '<a class="ssm" href="#corner">CORNER 9-11</a>',
                NAV,
                1,
            )
        else:
            page = page.replace(
                '<a class="ssm" href="#saltati">Saltati</a>',
                '<a class="ssm" href="#saltati">Saltati</a>' + NAV,
                1,
            )
    extra = "".join(
        f'<a href="{stem}{suffix}.txt">{stem}{suffix}.txt</a>'
        for suffix in ("_6_8", "_12_14")
        for _key, stem in TEXT_STEMS
    )
    if "corner_ritardi_6_8.txt" not in page:
        marker = '<a href="corner_saltati.txt">corner_saltati.txt</a>'
        if marker in page:
            page = page.replace(marker, marker + extra, 1)
    apply_new = "function apply(){['corner-6-8','corner','corner-12-14'].forEach"
    for apply_old in (
        "function apply(){['prossime','corner'].forEach",
        "function apply(){['prossime','corner','corner-12-14'].forEach",
        "function apply(){['prossime','corner-6-8','corner','corner-12-14'].forEach",
        "function apply(){['corner','corner-12-14'].forEach",
    ):
        if apply_old in page:
            page = page.replace(apply_old, apply_new, 1)
            break
    return page


def selfcheck():
    sample = {"I1": {"2627": [{"total": 7, "hit": False}, {"total": 10, "hit": True}, {"total": 13, "hit": False}]}}
    low = with_band(sample, 6, 8)
    high = with_band(sample, 12, 14)
    assert [row["hit"] for row in low["I1"]["2627"]] == [True, False, False]
    assert [row["hit"] for row in high["I1"]["2627"]] == [False, False, True]
    assert sample["I1"]["2627"][0]["hit"] is False
    # Regressione Chelsea: una vecchia gara 12-14 non deve prevalere
    # sull'ultima trasferta con 2+2 corner (totale 4).
    ordered = [
        {"when": c.datetime(2026, 11, 1, tzinfo=c.timezone.utc), "home": "X", "away": "Chelsea", "total": 13},
        {"when": c.datetime(2026, 11, 8, tzinfo=c.timezone.utc), "home": "Y", "away": "Chelsea", "total": 4},
    ]
    for low, high in ((6, 8), (9, 11), (12, 14)):
        tagged = with_band({"I1": {"2627": ordered}}, low, high)
        seq = tagged["I1"]["2627"]
        delay, last, _full = c.repeat_state(seq)
        assert last is False
    html = adapt_markup(
        'pari a 9, 10 o 11. uscite 9-11. corner 9-11. non è ancora 9-11. '
        'id="copy-corner-today" href="#corner" getElementById(\'corner\') CORNER 9-11 |',
        "corner-6-8", 6, 8, "CORNER 6-8",
    )
    assert "9-11" not in html and "9, 10 o 11" not in html
    assert 'id="copy-corner-today-6-8"' in html and "getElementById('corner-6-8')" in html
    assert "CORNER 6-8 |" in html
    band12 = adapt_markup(
        "Uscita 9-11; ultima partita verificata come uscita 9-11; "
        "Uscite di corner 9-11; corner totali 9, 10 o 11. CORNER 9-11 |",
        "corner-12-14", 12, 14, "CORNER 12-14",
    )
    assert "9-11" not in band12 and "9, 10 o 11" not in band12
    assert "12-14" in band12 and "12, 13 o 14" in band12
    same = adapt_markup("CORNER 9-11 | id=\"copy-corner-today\"", "corner", 9, 11, "CORNER 9-11")
    assert same == "CORNER 9-11 | id=\"copy-corner-today\""


def _with_extra(source, fixtures):
    """Aggiunge i campionati gratuiti AdamChoi e segnala quelli con gare future."""
    leagues = list(c.LEAGUES)
    try:
        extra = adam.load()
    except Exception as exc:
        print(f"adamchoi: errore imprevisto, continuo senza ({exc}).", flush=True)
        return source, fixtures, leagues, None
    known = {div for _country, _league, div in leagues}
    added = 0
    for country, league, div in extra.get("leagues") or []:
        seasons = (extra.get("history") or {}).get(div)
        if div in known or not seasons:
            continue
        leagues.append((country, league, div))
        source[div] = seasons
        added += 1
    fixtures = list(fixtures) + list(extra.get("fixtures") or [])
    # Football-Data non espone un calendario stagionale completo: questi codici
    # restano inclusi per prudenza. Per gli extra AdamChoi usiamo nextMatch/feed
    # dell'intera stagione, non il solo orizzonte di cinque giorni mostrato in pagina.
    active_divs = known | set(extra.get("active_leagues") or [])
    print(f"Campionati corner extra: {added}; extra con gare future: "
          f"{len(set(extra.get('active_leagues') or []) - known)}.", flush=True)
    return source, fixtures, leagues, active_divs


def main():
    selfcheck()
    c.selftest()
    adam.selftest()
    print("Scarico una sola volta gli storici corner...", flush=True)
    source = c.load_history()
    fixtures = c.load_fixtures()
    source, fixtures, leagues, active_divs = _with_extra(source, fixtures)
    print("Prossime partite: fixtures.csv di Football-Data + calendario gratuito di AdamChoi.", flush=True)
    teams = c.current_teams(source, leagues)
    fixtures, fx_stats = c.merge_fixtures(teams, [("football-data + adamchoi", fixtures)])
    c.report_fixtures(fx_stats)
    stamp = c.datetime.now(c.ROME).strftime("%d/%m/%Y %H:%M")
    saved = c.EVENT
    saved_global_delay = c.GLOBAL_DELAY_MIN
    saved_repeat_delay = c.REPEAT_ALERT_MIN
    blocks = ["<!-- CORNER-SECTION -->"]
    try:
        for section_id, event, low, high, suffix in BANDS:
            c.EVENT = event
            # La nuova selezione per campionato e il minimo 5 valgono SOLO per CORNER 6-8.
            # Le altre fasce mantengono le soglie e la top 20 globale precedenti.
            c.PER_LEAGUE_TOP2 = (low, high) == (6, 8)
            if (low, high) == (6, 8):
                c.GLOBAL_DELAY_MIN = 5
                c.REPEAT_ALERT_MIN = 5
            elif (low, high) == (9, 11):
                c.GLOBAL_DELAY_MIN = saved_global_delay
                c.REPEAT_ALERT_MIN = saved_repeat_delay
            elif (low, high) == (12, 14):
                c.GLOBAL_DELAY_MIN = 13
                c.REPEAT_ALERT_MIN = 13
            # Solo le classifiche globali 9-11 e 12-14 escludono gli extra
            # senza alcuna partita futura nella stagione corrente. La 6-8 resta invariata.
            ranking_divs = active_divs if (low, high) in ((9, 11), (12, 14)) else None
            model = c.build(
                with_band(source, low, high), fixtures, leagues=leagues,
                active_divs=ranking_divs,
            )
            if not model["leagues"]:
                raise SystemExit(f"Nessun campionato con dati corner per {event}.")
            texts = {key: adapt(value, low, high, event) for key, value in c.render_texts(model, stamp).items()}
            section = adapt_markup(c.render_html(model, stamp), section_id, low, high, event)
            if (low, high) != (9, 11) and ("9-11" in section or "9, 10 o 11" in section):
                raise SystemExit(f"Nella sezione {event} è rimasta la fascia 9-11.")
            if event + " |" not in section:
                raise SystemExit(f"Manca l'intestazione di copia per {event}.")
            write_texts(texts, suffix)
            blocks.append(f'<h2 id="{section_id}">{event}</h2>')
            blocks.append(section)
            print(
                f"{event}: {len(model['leagues'])} campionati, "
                f"{len(c._upcoming_cards(model))} schede prossime.",
                flush=True,
            )
            c._check_prossime(model)
    finally:
        c.EVENT = saved
        c.GLOBAL_DELAY_MIN = saved_global_delay
        c.REPEAT_ALERT_MIN = saved_repeat_delay
    blocks.append("<!-- /CORNER-SECTION -->")
    path = Path("index.html")
    if not path.exists():
        raise SystemExit("Manca index.html: va generata prima con build_page.py.")
    page = install(path.read_text(encoding="utf-8"), "\n".join(blocks))
    tmp = path.with_suffix(".html.tmp")
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, path)
    print("Sezioni CORNER 6-8, 9-11 e 12-14 aggiornate.", flush=True)

if __name__ == "__main__":
    main()
