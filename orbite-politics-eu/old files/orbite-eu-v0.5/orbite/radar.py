"""Radar: which topics to expect next. Three clues, always shown separately and never blended into one score.

1. Scheduled: a dated event is coming.
2. Moving: attention this week is well above the topic's usual week.
3. Gap: many people say an issue matters, but it draws little attention.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd


def upcoming(calendar: list[dict], today: dt.date, days: int = 90) -> list[dict]:
    ev = [e | {"in_days": (e["date"] - today).days} for e in calendar]
    return sorted((e for e in ev if 0 <= e["in_days"] <= days), key=lambda e: e["in_days"])


def moving(outlook: pd.DataFrame, up: float = 1.5, down: float = 0.67) -> pd.DataFrame:
    d = outlook.copy()
    d["vs_usual"] = d["last_7d"] / d["usual_7d"].clip(lower=1)
    d["state"] = np.select([d.vs_usual >= up, d.vs_usual <= down], ["rising", "fading"], "usual")
    return d


def tone_shift(press: pd.DataFrame, recent: int = 7) -> pd.DataFrame:
    """Each topic's recent press tone against its own earlier days, in robust standard units."""
    rows = []
    for topic, g in press[press.measure == "tone"].sort_values("date").groupby("topic"):
        v = g["value"].to_numpy()
        if len(v) < recent + 21:
            continue
        old, new = v[:-recent], v[-recent:]
        mad = np.median(np.abs(old - np.median(old)))
        rows.append({"topic": topic, "tone_now": float(new.mean()), "tone_before": float(np.median(old)),
                     "shift": float(0.6745 * (np.median(new) - np.median(old)) / mad) if mad else 0.0})
    return pd.DataFrame(rows, columns=["topic", "tone_now", "tone_before", "shift"])
