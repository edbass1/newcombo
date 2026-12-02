# Ritardi Combo — nuova versione

Copia autonoma del progetto originale `edbass1/ritardi-combo`, con le nuove funzioni aggiuntive in sviluppo. Il repository originale resta separato e invariato.

La pagina pubblica è cifrata. GitHub Actions genera i dati, li cifra con la password del secret `NEWCOMBO_PASS` e pubblica solo la maschera di login (`actions/upload-pages-artifact` e `actions/deploy-pages`). `index.html` e i file `.txt` non vanno committati.

Prima del primo deploy servono due impostazioni nel repository:

1. Secret `NEWCOMBO_PASS` in Settings → Secrets and variables → Actions.
2. Settings → Pages → Source = GitHub Actions.

## Cosa c'è nella pagina

Le sezioni **CORNER 6-8**, **CORNER 9-11** e **CORNER 12-14**. La sezione combo doppia chance (gol, ripetizioni, frequenza campionati) e FotMob sono stati tolti.

- `build_page.py` crea `index.html` da `site/page.html` e `site/page.css`.
- `corner_multi.py` calcola i corner e riempie la pagina. Fonti: football-data.co.uk e i campionati gratuiti di AdamChoi.
- Le targhette OGGI e DOMANI (giorno di Madrid, stesso fuso di Roma) arrivano da `fixtures.csv` di football-data e dal calendario gratuito di AdamChoi.
- `publish_page.py` cifra la pagina e scrive `docs/`.
