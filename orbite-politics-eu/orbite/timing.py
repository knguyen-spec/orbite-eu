"""When could a promise reach people? A planning aid, not a forecast.

Default waits come from ONE real case (the 2025-26 pension suspension), so they are a starting point to adjust.
"""
from __future__ import annotations

import datetime as dt

from .data import ladder

STAGES = {"law": ("bill", "vote", "decree", "live"), "decree": ("decree", "live")}
LABELS = {"bill": "Days to table a bill", "vote": "Days from bill to law", "decree": "Days to publish the decrees", "live": "Days from decree to real life"}


def defaults() -> dict[str, int]:
    d = {e["step"]: e["date"] for e in ladder()["case"]["events"]}
    return {"bill": 60, "vote": (d["voted"] - d["planned"]).days, "decree": (d["decreed"] - d["voted"]).days, "live": (d["live"] - d["decreed"]).days}


def path(start: dt.date, route: str, waits: dict[str, int]) -> list[tuple[str, dt.date]]:
    out, day = [], start
    for s in STAGES[route]:
        day += dt.timedelta(days=waits[s])
        out.append((s, day))
    return out
