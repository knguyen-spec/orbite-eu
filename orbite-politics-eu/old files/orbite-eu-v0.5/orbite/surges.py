"""Simulated surges: the first 48 hours of a post, hour by hour, with three outside sources.

Channels: 0 = engagement on the platform; 1-3 = attention elsewhere (e.g. Wikipedia, news, another network).

Attack families follow what honeypot studies of like farms describe: most deliver in a short burst,
some spread likes out to look natural (arXiv:1506.00506, arXiv:1707.00190). `steps` and `mimic` are our own.
Curve shapes, sizes and noise are OUR assumptions. Scores on this data say nothing about real accounts.
"""

from __future__ import annotations

import numpy as np

HOURS = 48
CHANNELS = ("platform", "wikipedia", "news", "other network")
ATTACKS = ("burst", "steps", "trickle", "mimic")


def _bump(t, start, rise, decay):
    x = np.clip(t - start, 0, None)
    y = (1 - np.exp(-x / rise)) * np.exp(-x / decay)
    return y / max(y.sum(), 1e-9)


def _organic(r, t):
    y = _bump(t, 0, r.uniform(0.5, 4), r.uniform(5, 16))
    if r.random() < 0.35:   # picked up later by a broadcaster
        y = 0.6 * y + 0.4 * _bump(t, r.uniform(8, 30), r.uniform(0.3, 2), r.uniform(3, 9))
    return y


def _bought(r, t, kind):
    if kind == "burst":                       # delivered in about 1-4 hours
        return _bump(t, r.uniform(0, 20), 0.2, r.uniform(0.6, 2))
    if kind == "steps":                       # several timed deliveries
        return sum(_bump(t, s, 0.2, r.uniform(0.5, 1.5)) for s in r.uniform(0, 40, r.integers(3, 6)))
    if kind == "trickle":                     # flat, steady delivery
        w = r.integers(18, 40)
        s = r.integers(0, HOURS - w)
        return ((t >= s) & (t < s + w)) * r.uniform(0.7, 1.3, HOURS)
    return _organic(r, t)                     # mimic: copies a natural curve


def surge(r: np.random.Generator, kind: str, spoof: float = 0.0, mix: float | None = None) -> np.ndarray:
    """One surge as a (4, 48) array of counts. `spoof` = strength of the fake outside echo (0-1)."""
    t = np.arange(HOURS)
    size = r.uniform(5, 9)
    natural = _bump(t, 0, r.uniform(0.5, 4), r.uniform(5, 16))
    if kind == "organic":
        curve = natural + (size - 1) * _organic(r, t)
    else:
        b = _bought(r, t, kind)
        share = r.uniform(0.6, 1.0) if mix is None else mix      # some bought surges also attract real people
        curve = natural + (size - 1) * (share * b / b.sum() + (1 - share) * _organic(r, t))
    day = 1 + 0.5 * np.sin(2 * np.pi * (t + r.uniform(0, 24)) / 24)
    x = np.empty((4, HOURS))
    x[0] = r.poisson(np.clip(r.uniform(400, 4000) * curve * day, 0, None) * r.gamma(8, 1 / 8, HOURS))
    for c in range(1, 4):
        base = r.uniform(20, 200) * day
        if kind == "organic":
            strength = r.uniform(0.4, 2.5) * (r.random() < 0.8)
        else:
            strength = spoof * r.uniform(0.4, 2.5) + (r.uniform(0.3, 1.2) if r.random() < 0.15 else 0)
        lag = r.integers(0, 8)
        echo = np.concatenate([np.zeros(lag), curve[:HOURS - lag]]) * HOURS / curve.sum()
        x[c] = r.poisson(base * (1 + strength * echo) * r.gamma(8, 1 / 8, HOURS))
    return x


def batch(seed: int, n: int, attacks=ATTACKS, spoof=(0.0, 0.6), organic: float = 0.6):
    """n surges. Returns X (n, 4, 48), y (1 = bought), kind."""
    r = np.random.default_rng(seed)
    kinds = np.where(r.random(n) < organic, "organic", r.choice(attacks, n))
    X = np.stack([surge(r, k, r.uniform(*spoof)) for k in kinds])
    return X, (kinds != "organic").astype(int), kinds


def features(X: np.ndarray) -> np.ndarray:
    """Hand-made features any analyst can read: the simple model to beat."""
    p = X[:, 0] / X[:, 0].sum(1, keepdims=True)
    t = np.arange(HOURS)
    mean = (p * t).sum(1)
    cum = p.cumsum(1)
    lead = np.log1p(X)
    out = [p.max(1), np.sort(p, 1)[:, -3:].sum(1), p.argmax(1), mean, np.sqrt((p * (t - mean[:, None]) ** 2).sum(1)),
           (cum < 0.5).sum(1), (cum < 0.9).sum(1), np.abs(np.diff(p, axis=1)).sum(1), -(p * np.log(p + 1e-9)).sum(1)]
    for c in range(1, 4):
        z = lead[:, c] - np.median(lead[:, c], 1, keepdims=True)
        a = lead[:, 0] - lead[:, 0].mean(1, keepdims=True)
        out += [z.max(1), lead[:, c].std(1), (a * (lead[:, c] - lead[:, c].mean(1, keepdims=True))).mean(1) / (a.std(1) * lead[:, c].std(1) + 1e-9)]
    return np.stack(out, 1)


def scale(X: np.ndarray) -> np.ndarray:
    """Network input: log counts, centred per channel, so account size matters little."""
    L = np.log1p(X)
    return (L - L.mean(2, keepdims=True)).astype(np.float32)
