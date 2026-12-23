"""Load and check the data files. A wrong or unsourced line stops the app instead of reaching a reader."""
from __future__ import annotations

import csv
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ANSWERS = ("yes", "partly", "not stated")


def _read(name: str) -> dict:
    return yaml.safe_load((ROOT / "data" / name).read_text(encoding="utf-8"))


def promises() -> dict:
    d = _read("promises.yaml")
    names = [c["name"] for c in d["candidates"]]
    if names != sorted(names):
        raise ValueError("Candidates must stay in alphabetical order")
    for c in d["candidates"]:
        c.setdefault("source", d["main_source"])
        for q in d["questions"]:
            answer, note = c[q]
            if answer not in ANSWERS:
                raise ValueError(f"{c['name']}/{q}: answer must be one of {ANSWERS}")
            if answer != "not stated" and not note:
                raise ValueError(f"{c['name']}/{q}: '{answer}' needs a note saying what was found")
    return d


def ladder() -> dict:
    d = _read("ladder.yaml")
    order = [s["id"] for s in d["steps"]]
    ev = d["case"]["events"]
    if [order.index(e["step"]) for e in ev] != sorted(order.index(e["step"]) for e in ev) or [e["date"] for e in ev] != sorted(e["date"] for e in ev):
        raise ValueError("Ladder events must follow the order of the steps and of time")
    if not all(e["source"].startswith("https://") for e in ev):
        raise ValueError("Every ladder event needs a source")
    return d


def by_question(d: dict) -> list[dict]:
    """How many candidates answer each question. Reported per question, never as a ranking of people."""
    out = []
    for q, meta in d["questions"].items():
        a = [c[q][0] for c in d["candidates"]]
        out.append({"question": meta["label"], **{k: a.count(k) for k in ANSWERS}})
    return out


ROUTES = {"decree": "Decree alone", "law": "Vote in Parliament", "constitution": "Constitution change", "treaty or EU": "Europe must agree", "not stated": "Route not clear"}


def measures() -> list[dict]:
    """The 193 campaign measures with their legal route. `n` is the matching row in texts.csv."""
    with open(DATA / "measures.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for n, r in enumerate(rows):
        if r["route"] not in ROUTES:
            raise ValueError(f"unknown route in measures.csv row {n}: {r['route']}")
        r.update(n=n, low=float(r["low"]), central=float(r["central"]), high=float(r["high"]))
    return rows
