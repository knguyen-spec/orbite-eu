"""Personal track record: seal your call first, see Orbite's reading second, score both later.

Brier score = mean squared gap between the stated chance and what happened. 0 is perfect; always
saying 50% scores 0.25.
"""

from __future__ import annotations


def brier(calls: list[dict]) -> float | None:
    """calls: {'p': 0-1, 'bought': True/False/None}. None = not settled yet, left out of the score."""
    done = [c for c in calls if c["bought"] is not None]
    return sum((c["p"] - c["bought"]) ** 2 for c in done) / len(done) if done else None


def receipt(entry: dict, revealed: dict, head: str) -> dict:
    return {"orbite_receipt": 1, "entry": entry, "revealed": revealed, "chain_head": head}


def check_receipt(r: dict) -> tuple[bool, str]:
    from .ledger import _h, verify_reveal
    try:
        e = r["entry"]
        if e["link"] != _h(str(e["n"]), e["prev"], e["at"], e["commit"]):
            return False, "The date or position was changed after sealing."
        if not verify_reveal(e, r["revealed"]):
            return False, "The call was changed after sealing."
    except (KeyError, TypeError, AttributeError):
        return False, "This is not a complete Orbite receipt."
    return True, "The call matches its seal."
