"""Fingerprint each promise as recorded, so a later change of wording is visible to anyone.

    python -m orbite.seal     # add today's fingerprints to data/seals.json

The chain shows that nothing was changed or removed since sealing. The DATE is only as good as the outside
witness: push to a public repository and send the last fingerprint to someone who does not work on Orbite.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json

from .data import ROOT, promises

FILE = ROOT / "data" / "seals.json"


def _h(*p: str) -> str:
    return hashlib.sha256("\x1f".join(p).encode()).hexdigest()


def record(c: dict, d: dict) -> str:
    keep = {k: c[k] for k in ("name", "party", "promise", "source", *d["questions"])}
    return json.dumps({"theme": d["theme"], **keep}, sort_keys=True, ensure_ascii=False)


def verify(chain: list[dict]) -> bool:
    prev = ""
    for e in chain:
        if e["prev"] != prev or e["link"] != _h(prev, e["on"], e["name"], e["print"]):
            return False
        prev = e["link"]
    return True


def add(chain: list[dict], d: dict, on: str) -> list[dict]:
    """Seal new or changed records only."""
    chain, last = list(chain), {e["name"]: e["print"] for e in chain}
    for c in d["candidates"]:
        p = _h(record(c, d))
        if last.get(c["name"]) != p:
            prev = chain[-1]["link"] if chain else ""
            chain.append({"on": on, "name": c["name"], "print": p, "prev": prev, "link": _h(prev, on, c["name"], p)})
    return chain


def status(chain: list[dict], d: dict) -> list[dict]:
    out = []
    for c in d["candidates"]:
        mine = [e for e in chain if e["name"] == c["name"]]
        same = bool(mine) and mine[-1]["print"] == _h(record(c, d))
        out.append({"name": c["name"], "sealed_on": mine[-1]["on"] if mine else None, "unchanged": same, "versions": len(mine)})
    return out


def load() -> list[dict]:
    return json.loads(FILE.read_text()) if FILE.exists() else []


if __name__ == "__main__":
    old = load()
    if not verify(old):
        raise SystemExit("The existing chain is broken: restore data/seals.json before sealing.")
    new = add(old, promises(), dt.date.today().isoformat())
    FILE.write_text(json.dumps(new, indent=1, ensure_ascii=False))
    print(f"{len(new) - len(old)} sealed. Last fingerprint: {new[-1]['link']}")
