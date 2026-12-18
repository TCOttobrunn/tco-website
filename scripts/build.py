#!/usr/bin/env python3
"""Baut die statische TCO-Website nach ./public.

Quellen:
  data/verein.yaml   Stammdaten (Vorstand, Beiträge, Kontakt, Impressum)
  data/termine.yaml  Termine (+ optional iCal-Export der Vereinslogistik)
  content/news/*.md  News mit "sichtbar_bis" – danach automatisch im Archiv

Regel: Nichts Abgelaufenes erscheint. Vergangene Termine und abgelaufene News
werden beim (täglichen) Bau ausgeblendet. Spielbetrieb kommt live von der BTV-Vereinsseite (Link).
"""
import datetime as dt
import os
import re
import shutil
import sys
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public"
TODAY = dt.date.fromisoformat(os.environ["TCO_HEUTE"]) if os.environ.get("TCO_HEUTE") else dt.date.today()

WOCHENTAG = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
MONAT = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]


def d(x):
    return x if isinstance(x, dt.date) else dt.date.fromisoformat(str(x))


def datum_kurz(x):
    x = d(x)
    return f"{WOCHENTAG[x.weekday()]}, {x.day:02d}.{x.month:02d}."


def datum_jahr(x):
    x = d(x)
    return f"{WOCHENTAG[x.weekday()]}, {x.day:02d}.{x.month:02d}.{x.year}"


def datum_lang(x):
    x = d(x)
    return f"{x.day}. {MONAT[x.month-1]} {x.year}"


def load_yaml(p):
    return yaml.safe_load((ROOT / p).read_text(encoding="utf-8")) or {}


def load_news():
    items = []
    for f in sorted((ROOT / "content" / "news").glob("*.md"), reverse=True):
        raw = f.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        meta, body = (yaml.safe_load(m.group(1)), m.group(2)) if m else ({}, raw)
        meta["html"] = markdown.markdown(body)
        meta["slug"] = f.stem
        meta["datum"] = d(meta.get("datum", f.stem[:10]))
        bis = meta.get("sichtbar_bis")
        meta["aktuell"] = (d(bis) >= TODAY) if bis else (TODAY - meta["datum"]).days <= 60
        items.append(meta)
    return items


def load_ical(url):
    """Termine aus einem iCal-Export (z. B. Vereinslogistik). Fehler -> leer."""
    if not url:
        return []
    try:
        import requests
        txt = requests.get(url, timeout=30).text
    except Exception as e:
        print(f"iCal nicht erreichbar: {e}", file=sys.stderr)
        return []
    txt = re.sub(r"\r?\n[ \t]", "", txt)
    out = []
    for ev in txt.split("BEGIN:VEVENT")[1:]:
        def field(k):
            m = re.search(rf"^{k}[^:]*:(.*)$", ev, re.M)
            return m.group(1).strip().replace("\\,", ",").replace("\\n", " ") if m else ""
        start = field("DTSTART")[:8]
        if not start:
            continue
        von = dt.date(int(start[:4]), int(start[4:6]), int(start[6:8]))
        ende = field("DTEND")[:8]
        bis = dt.date(int(ende[:4]), int(ende[4:6]), int(ende[6:8])) if ende else von
        out.append({"titel": field("SUMMARY"), "von": von, "bis": bis,
                    "ort": field("LOCATION"), "text": field("DESCRIPTION")[:240],
                    "link": field("URL")})
    return out


def main():
    verein = load_yaml("data/verein.yaml")
    tdata = load_yaml("data/termine.yaml")
    termine = []
    for t in (tdata.get("termine") or []) + load_ical(tdata.get("ical_url")):
        t["von"] = d(t["von"])
        t["bis"] = d(t.get("bis") or t["von"])
        if t.get("anmeldung") == "vereinslogistik":
            t["link"] = "vereinslogistik.html"
        if t["bis"] >= TODAY and (not t.get("platzhalter") or t["von"] <= TODAY):
            termine.append(t)
    echte = sorted((t for t in termine if not t.get("platzhalter")), key=lambda t: t["von"])
    platz = sorted((t for t in termine if t.get("platzhalter")), key=lambda t: t["von"])
    # immer nur ein Termin: der nächste echte, sonst der passende Platzhalter
    termine = (echte or platz)[:1]

    spiele = []
    for sp in (load_yaml("data/spielplan.yaml").get("spiele") or []):
        sp["datum"] = d(sp["datum"])
        if sp["datum"] >= TODAY:
            spiele.append(sp)
    spiele.sort(key=lambda x: (x["datum"], x["zeit"]))

    news = load_news()
    aktuell = [n for n in news if n["aktuell"]]

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape())
    env.filters["kurz"] = datum_kurz
    env.filters["lang"] = datum_lang
    env.filters["jahr"] = datum_jahr
    ctx = dict(v=verein, termine=termine, spiele=spiele,
               news=aktuell, archiv=[n for n in news if not n["aktuell"]], heute=TODAY,
               jahr=TODAY.year)

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    seiten = {
        "index.html": ("index.html", "Start"),
        "verein.html": ("verein.html", "Verein"),
        "mannschaften.html": ("mannschaften.html", "Mannschaften"),
        "spielplan.html": ("spielplan.html", "Spielplan"),
        "termine.html": ("termine.html", "Veranstaltungen"),
        "mitglied-werden.html": ("mitglied.html", "Mitglied werden"),
        "news.html": ("news.html", "News"),
        "kontakt.html": ("kontakt.html", "Kontakt"),
        "vereinslogistik.html": ("vereinslogistik.html", "Vereinslogistik"),
        "impressum.html": ("impressum.html", "Impressum"),
        "datenschutz.html": ("datenschutz.html", "Datenschutz"),
    }
    for out, (tpl, titel) in seiten.items():
        html = env.get_template(tpl).render(**ctx, seite=out, titel=titel)
        (OUT / out).write_text(html, encoding="utf-8")
    print(f"Gebaut für {TODAY}: {len(termine)} Termine, {len(aktuell)} News -> {OUT}")


if __name__ == "__main__":
    main()
