"""Sealed ledger: prove an alert was written before the story broke, without publishing it.

1. `seal` appends an alert. Only a salted hash is public; the alert itself stays private.
2. `head` is the hash of the whole chain. Publish it daily somewhere Orbite cannot rewrite
   (a trusted timestamp service, a partner newsroom's inbox). Without that step the chain proves nothing,
   because the owner could rebuild it.
3. `reveal` returns the alert and salt so anyone can check it against the public hash.
4. `track_record` scores every sealed alert, including the unreviewed ones, so misses cannot be hidden.
"""

from __future__ import annotations

import hashlib
import json
import math
import secrets
from datetime import datetime, timezone


def _h(*parts: str) -> str:
    return hashlib.sha256("\x1f".join(parts).encode()).hexdigest()


def _canon(alert: dict) -> str:
    return json.dumps(alert, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


class Ledger:
    def __init__(self) -> None:
        self.public: list[dict] = []    # safe to publish
        self.private: list[dict] = []   # keep secret until reveal

    def seal(self, alert: dict, at: str | None = None) -> str:
        salt = secrets.token_hex(16)
        prev = self.head()
        commit = _h(salt, _canon(alert))
        at = at or datetime.now(timezone.utc).isoformat(timespec="seconds")
        n = len(self.public)
        self.public.append({"n": n, "at": at, "commit": commit, "prev": prev, "link": _h(str(n), prev, at, commit)})
        self.private.append({"alert": alert, "salt": salt, "verdict": None})
        return commit

    def head(self) -> str:
        return self.public[-1]["link"] if self.public else "0" * 64

    def reveal(self, n: int) -> dict:
        return {"alert": self.private[n]["alert"], "salt": self.private[n]["salt"]}

    def review(self, n: int, verdict: str) -> None:
        if verdict not in {"confirmed", "organic", "unclear"}:
            raise ValueError(verdict)
        self.private[n]["verdict"] = verdict

    def track_record(self) -> dict:
        v = [p["verdict"] for p in self.private]
        k, n = v.count("confirmed"), v.count("confirmed") + v.count("organic")
        lo, hi = wilson(k, n)
        return {"sealed": len(v), "unreviewed": v.count(None), "unclear": v.count("unclear"),
                "confirmed": k, "organic": n - k, "precision": k / n if n else None, "low": lo, "high": hi}


def verify_chain(public: list[dict], head: str) -> bool:
    prev = "0" * 64
    for i, e in enumerate(public):
        if e["n"] != i or e["prev"] != prev or e["link"] != _h(str(i), prev, e["at"], e["commit"]):
            return False
        prev = e["link"]
    return prev == head


def verify_reveal(entry: dict, revealed: dict) -> bool:
    return entry["commit"] == _h(revealed["salt"], _canon(revealed["alert"]))


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float | None, float | None]:
    if n == 0:
        return None, None
    p, d = k / n, 1 + z * z / n
    c, w = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - w) / d, (c + w) / d
