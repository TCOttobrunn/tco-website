#!/usr/bin/env python3
"""Wöchentlicher Wächter: findet Inhalte, die veralten könnten, und schreibt
einen kurzen Bericht (für ein GitHub-Issue bzw. eine Mail an den Vorstand).
Exit-Code 1, wenn etwas zu tun ist."""
import datetime as dt
import re
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
heute = dt.date.today()
punkte = []

v = yaml.safe_load((ROOT / "data/verein.yaml").read_text(encoding="utf-8"))
if (heute - dt.date.fromisoformat(str(v["stand"]))).days > 365:
    punkte.append("Stammdaten (Vorstand, Beiträge, Kontakt) seit über einem Jahr nicht geprüft: data/verein.yaml")

t = yaml.safe_load((ROOT / "data/termine.yaml").read_text(encoding="utf-8")) or {}
kommend = [x for x in (t.get("termine") or []) if dt.date.fromisoformat(str(x.get("bis") or x["von"])) >= heute]
if not kommend and not t.get("ical_url"):
    punkte.append("Keine kommenden Termine eingetragen und kein Kalender verbunden.")

m = heute.month
if m in (4, 10) and heute.day <= 7:
    punkte.append(f"Saisonwechsel: Mannschaftszahl und Saison in data/verein.yaml prüfen (aktuell: {v['mannschaften']['anzahl']} Teams, {v['mannschaften']['saison']}).")

news = sorted((ROOT / "content/news").glob("*.md"))
if not news or (heute - dt.date.fromisoformat(news[-1].stem[:10])).days > 60:
    punkte.append("Seit über 60 Tagen keine News – vielleicht etwas aus dem Vereinsleben?")

if punkte:
    print("Wächter-Bericht TCO-Website\n\n" + "\n".join(f"- {p}" for p in punkte))
    raise SystemExit(1)
print("Alles aktuell.")
