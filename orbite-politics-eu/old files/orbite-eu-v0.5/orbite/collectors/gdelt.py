"""Press volume and tone from GDELT, an open index of world news. Free, no key, about one call every 5 seconds.

Tone is GDELT's automatic score of press articles (below 0 = more negative words). It measures how the PRESS
writes, not what the public feels, and it is weak on irony. Compare a topic with its own past, never two topics.
"""

from __future__ import annotations

import time

import pandas as pd

from . import DEFAULT_TIMEOUT, make_session

URL = "https://api.gdeltproject.org/api/v2/doc/doc"
PAUSE = 6


def timeline(query: str, mode: str = "timelinetone", days: int = 90, session=None) -> pd.DataFrame:
    """mode: 'timelinetone' (average tone) or 'timelinevol' (share of French coverage, %)."""
    s = session or make_session()
    r = s.get(URL, params={"query": f"{query} sourcecountry:FR", "mode": mode, "format": "json", "timespan": f"{days}d"}, timeout=DEFAULT_TIMEOUT)
    r.raise_for_status()
    try:
        series = r.json().get("timeline", [])
    except ValueError as e:         # GDELT answers errors in plain text with status 200
        raise RuntimeError(f"GDELT: {r.text[:120]}") from e
    rows = [{"date": pd.Timestamp(p["date"]).tz_localize(None).normalize(), "value": float(p["value"])} for x in series[:1] for p in x["data"]]
    d = pd.DataFrame(rows, columns=["date", "value"])
    return d.groupby("date", as_index=False)["value"].mean()


def press(topics: list[dict], days: int = 90, session=None, pause: float = PAUSE) -> pd.DataFrame:
    out = []
    for t in topics:
        for mode, col in (("timelinetone", "tone"), ("timelinevol", "volume")):
            out.append(timeline(t["press"], mode, days, session).assign(topic=t["name"], measure=col))
            time.sleep(pause)
    return pd.concat(out, ignore_index=True)
