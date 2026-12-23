"""Echo gap: does a surge leave traces outside the platform where it happened?

Real public interest tends to spill over: people look the person up, other platforms talk about it.
Amplification bought on one platform does not have to. A surge with no echo is a *reason to look*,
never proof of manipulation. Someone who also fakes the echo defeats this test (measured in experiments/echo_experiment.py).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

ECHO_Z = 2.0


def echo_z(attention: pd.DataFrame, window: int = 30) -> pd.DataFrame:
    """attention: figure_id, date, source, value (daily counts). Robust z against the previous `window` days."""
    out = []
    for _, g in attention.sort_values("date").groupby(["figure_id", "source"]):
        g = g.copy()
        lx = np.log1p(g["value"].astype(float))
        prev = lx.shift(1).rolling(window, min_periods=window)
        med = prev.median()
        mad = prev.apply(lambda w: np.median(np.abs(w - np.median(w))), raw=True)
        g["z"] = 0.6745 * (lx - med) / mad.replace(0, np.nan)
        out.append(g)
    return pd.concat(out, ignore_index=True)


def add_echo(flags: pd.DataFrame, attention: pd.DataFrame, days: int = 1, min_sources: int = 2) -> pd.DataFrame:
    """Median across sources of the best z on the post's day or the next `days`.

    `echo_gap` is None (unknown) when fewer than `min_sources` sources have enough history.
    """
    z = echo_z(attention)
    out = flags.copy()
    day = pd.to_datetime(out["created_at"]).dt.normalize()
    vals, ns = [], []
    for fid, d in zip(out["figure_id"], day):
        w = z[(z.figure_id == fid) & (z.date >= d) & (z.date <= d + pd.Timedelta(days=days))]
        best = w.groupby("source")["z"].max().dropna()
        ns.append(len(best))
        vals.append(float(best.median()) if len(best) >= min_sources else np.nan)
    out["echo"], out["echo_sources"] = vals, ns
    gaps = [None if np.isnan(v) else bool(s and v < ECHO_Z) for v, s in zip(vals, out["signal"])]
    out["echo_gap"] = pd.Series(gaps, index=out.index, dtype=object)
    return out
