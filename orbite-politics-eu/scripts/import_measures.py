"""Turn the open 'Promesses 2027' dataset into the two small tables Orbite uses.

    git clone --depth 1 https://github.com/standujar/Promesses-2027
    python scripts/import_measures.py Promesses-2027/public/data/promesses-2027.json

Data: Promesses 2027 (p2027.org), CC BY 4.0. We keep the measure, its theme, the stated legal obstacle and the
dataset's own cost range. The route is read from the obstacle text by the rules below.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEME = {"retraites": "Pensions and welfare", "social": "Pensions and welfare", "fiscalite": "Economy and budget", "depense": "Economy and budget",
         "travail": "Economy and budget", "economie": "Economy and budget", "energie": "Energy and environment", "environnement": "Energy and environment",
         "europe": "Europe and world", "rayonnement": "Europe and world", "institutions": "Rights and institutions", "libertes": "Rights and institutions",
         "immigration": "Immigration", "securite": "Security", "sante": "Health", "ecole": "Education", "logement": "Housing"}
# Hardest route first: a measure that needs a treaty change is not "just a law".
ROUTES = [("treaty or EU", r"trait[ée]s? europ|[àa] l.unanimit|directive europ|modifi\w+ d.une directive|ren[ée]goci|d[ée]nonciation|sortir de l.euro|r[èe]glement europ[ée]en [àa]|accord des (?:27|[ÉE]tats)"),
          ("constitution", r"article 89|r[ée]vis\w+ (?:de )?la constitution|article 11\b|r[ée]vision constitutionnelle"),
          ("law", r"\blois?\b|l[ée]gislat|\bPLF|ordonnance|modification du code|modifier le code|droit des [ée]trangers"),
          ("decree", r"d[ée]cret|arr[êe]t[ée]")]


# Corrections after reading every measure the rules marked as anything but "law" (23 Dec 2026).
REVIEWED = {("glucksmann", "Préférence européenne"): "treaty or EU", ("glucksmann", "Plus d'aide à l'Ukraine"): "treaty or EU",
            ("le-pen", "Moins payer à l'UE"): "treaty or EU", ("zemmour", "Moins payer à l'UE"): "treaty or EU",
            ("le-pen", "Réforme de l'octroi de mer"): "treaty or EU", ("attal", "États-Unis d'Europe"): "treaty or EU",
            ("lisnard", "Règle d'or sur le fonctionnement"): "law", ("le-pen", "Fin des subventions aux renouvelables"): "not stated",
            ("zemmour", "Fin du soutien aux renouvelables"): "not stated"}


def route(candidate: str, measure: str, obstacle: str) -> str:
    fixed = REVIEWED.get((candidate, measure.replace("\u2019", "'")))
    return fixed or next((n for n, rx in ROUTES if re.search(rx, obstacle, re.I)), "not stated")


def main(path: str) -> None:
    d = json.load(open(path, encoding="utf-8"))
    rows, texts, pairs = [], [], []
    for c in sorted(d["candidates"], key=lambda c: c["name"].split()[-1]):
        for m in c["measures"]:
            k = m["claude"] or {}
            rows.append({"candidate": c["name"], "party": c["party"], "theme": THEME[m["theme"]], "measure": m["title"], "route": route(c["id"], m["title"], m["obstacle"]),
                         "low": k.get("low"), "central": k.get("central"), "high": k.get("high"), "obstacle": m["obstacle"]})
            texts.append({"candidate": c["id"], "theme": THEME[m["theme"]], "text": m["title"] + ". " + m["proposal"]})
            if m.get("quiz_concret"):
                pairs.append({"query": m["quiz_concret"], "row": len(texts) - 1})
    for cid, blocks in d["life"].items():
        texts += [{"candidate": cid, "theme": THEME[b["theme"]], "text": p["text"]} for b in blocks for p in b["proposals"]]
    for name, data in (("measures.csv", rows), ("texts.csv", texts), ("rewordings.csv", pairs)):
        with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, data[0].keys())
            w.writeheader()
            w.writerows(data)
    print(len(rows), "measures,", len(texts), "texts,", len(pairs), "rewordings, as of", d["asof"])


if __name__ == "__main__":
    main(sys.argv[1])
