"""Next-week attention: how many views will a topic get in the next 7 days?

Three simple forecasts, compared on past weeks before any is trusted:
- same     : next week = last week
- usual    : next week = the topic's usual week (28-day median x 7)
- fade     : part-way between the two. Attention bursts fade, but not always fully.
The weight of `fade` is learned only from weeks that ended before the forecast date.

A forecast describes attention already in motion. It cannot foresee a surprise: that is what `calendar` is for.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

H, BASE = 7, 28


def features(v: np.ndarray, t: int) -> tuple[float, float]:
    """log weekly views (last week, usual week), using days before index t only."""
    return float(np.log(v[t - H:t].sum() + 1)), float(np.log(np.median(v[t - BASE:t]) * H + 1))


def _pairs(v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For each start day t: (last week - usual week, next week - usual week), in logs."""
    r = pd.Series(v)
    week = np.log(r.rolling(H).sum().to_numpy() + 1)            # week[t-1] = days t-7..t-1
    usual = np.log(r.rolling(BASE).median().to_numpy() * H + 1)
    t = np.arange(BASE, len(v) - H + 1)
    return week[t - 1] - usual[t - 1], week[t + H - 1] - usual[t - 1]


def fit_weights(series: list[np.ndarray]) -> np.ndarray:
    """w[t] = least-squares weight on last week, using only outcomes fully known before day t."""
    n = len(series[0])
    xy, xx = np.zeros(n + 1), np.zeros(n + 1)
    for v in series:
        x, y = _pairs(v)
        known = np.arange(BASE, n - H + 1) + H                  # the outcome starting at day s is known from day s+7
        np.add.at(xy, known, x * y)
        np.add.at(xx, known, x * x)
    xy, xx = xy.cumsum(), xx.cumsum()
    return np.where(xx > 0, np.clip(xy / np.where(xx > 0, xx, 1), 0, 1), 0.5)


def wide(df: pd.DataFrame) -> pd.DataFrame:
    return df.pivot(index="date", columns="topic", values="views").sort_index().fillna(0)


def backtest(df: pd.DataFrame, first: int = 49) -> pd.DataFrame:
    w = wide(df)
    S = [w[c].to_numpy(float) for c in w]
    W, out = fit_weights(S), []
    for t in range(first, len(w) - H + 1):
        k = float(W[t])
        for c, v in zip(w, S):
            a, b = features(v, t)
            y = np.log(v[t:t + H].sum() + 1)
            out.append({"date": w.index[t], "topic": c, "weight": k, "actual": y - a,
                        "same": 0.0, "usual": b - a, "fade": k * a + (1 - k) * b - a})
    return pd.DataFrame(out)


def score(bt: pd.DataFrame) -> pd.DataFrame:
    """Typical miss (median absolute error, as a multiplying factor) share of big changes (over 25%)
    called in the right direction, and share of big rises called as rises."""
    rows = []
    for m in ("same", "usual", "fade"):
        e = (bt[m] - bt["actual"]).abs()
        big = bt["actual"].abs() > np.log(1.25)
        rows.append({"forecast": m, "typical_miss": float(np.exp(e.median())), "mean_log_error": float(e.mean()),
                     "direction_right": float((np.sign(bt[m]) == np.sign(bt["actual"]))[big].mean()) if m != "same" else None,
                     "rises_caught": float((bt[m] > 0)[big & (bt["actual"] > 0)].mean()) if m != "same" else None})
    return pd.DataFrame(rows)


def outlook(df: pd.DataFrame) -> pd.DataFrame:
    """Forecast for the 7 days after the last date, with an 80% range from past misses."""
    w = wide(df)
    S = [w[c].to_numpy(float) for c in w]
    k, bt = float(fit_weights(S)[len(w)]), backtest(df)
    lo, hi = np.quantile(bt["actual"] - bt["fade"], [0.1, 0.9])
    rows = []
    for c, v in zip(w, S):
        a, b = features(v, len(v))
        f = k * a + (1 - k) * b
        rows.append({"topic": c, "last_7d": int(v[-H:].sum()), "previous_7d": int(v[-2 * H:-H].sum()), "usual_7d": int(np.exp(b)),
                     "next_7d": int(np.exp(f)), "low": int(np.exp(f + lo)), "high": int(np.exp(f + hi))})
    return pd.DataFrame(rows).sort_values("next_7d", ascending=False, ignore_index=True)
