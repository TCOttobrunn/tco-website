# Website TC Ottobrunn e.V.

Statische Website, die sich selbst aktuell hält. Kein CMS, keine Datenbank, keine Cookies. Design und Menü folgen der bisherigen Seite; übernommen wurden nur Menüpunkte, deren Inhalte aktuell bleiben.

## Was automatisch passiert (täglich 6 Uhr)

1. `scripts/build.py` baut die Seite nach `public/`. Vergangene Termine und abgelaufene News (`sichtbar_bis`) fallen heraus.
2. Montags meldet `scripts/check_stale.py`, was veraltet sein könnte (Stammdaten älter als 12 Monate, keine Termine, lange keine News, Saisonwechsel im April/Oktober).

## Woher die Inhalte kommen

| Bereich | Quelle |
| --- | --- |
| Spielbetrieb (Teams, Spiele, Tabellen) | BTV-Vereinsseite, verlinkt. Die BTV-Widgets lassen sich außerhalb von btv.de nicht einbetten (geprüft 07.12.2026), nuLiga leitet auf btv.de um. |
| Termine und Anmeldungen | Vereinslogistik (vid=100), auf der Unterseite eingebettet (Einbetten geprüft 07.12.2026) |
| Training und Camps | Tennishoch4, verlinkt |
| Vorstand, Beiträge, Kontakt, Plätze, Partner | `data/verein.yaml` |
| Hervorgehobene Termine | `data/termine.yaml` (oder `ical_url`) |
| News | `content/news/JJJJ-MM-TT-titel.md` mit `sichtbar_bis` |
| Satzung, Mitgliedsantrag | `static/docs/` |

Am einfachsten: Text an Claude im Projekt „TCO – Vorstandsarbeit“ schicken, Claude ändert die Datei, Giso gibt frei.

## Lokal bauen

    pip install -r requirements.txt
    python scripts/build.py

## Noch offen

- Logo und Fotos sind Ausschnitte aus einem Screenshot (`static/img`). Originaldateien in guter Auflösung einsetzen.
- Hosting und Domain: Domain tc-ottobrunn.net (GitHub Pages, DNS bei Domain Factory), Mail info@tc-ottobrunn.net, kasse@ leitet weiter.
- E-Mail-Adressen der Ansprechpartner nur mit deren Zustimmung eintragen.
- Impressum und Datenschutz vor dem Livegang vom Vorstand prüfen lassen.
