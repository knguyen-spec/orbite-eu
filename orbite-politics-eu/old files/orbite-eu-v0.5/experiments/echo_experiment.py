"""Can Orbite tell a real news surge from a bought one? Simulation only, all figures fictional.

Each simulated figure gets 5 organic surges and 3 amplified ones, of the same size. Organic surges
spill over to each outside source with probability 0.85; amplified ones spill over only as much as the
attacker fakes (`spoof`: 0 = no fake echo, 1 = as strong as a real one). These are assumptions, not
measurements: the result shows how the test behaves IF real interest spills over this way.

Run from the repo root:  python experiments/echo_experiment.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from orbite.detect import engagement_flags  # noqa: E402
from orbite.echo import add_echo  # noqa: E402

DAYS, FIGS, N_ORG, N_AMP = 150, 12, 5, 3
SOURCES = ("source_a", "source_b", "source_c")
T0 = pd.Timestamp("2026-01-01")


def simulate(seed: int, spoof: float):
    r = np.random.default_rng(seed)
    posts, att = [], []
    for i in range(FIGS):
        base = r.choice([400, 900, 1800, 4200, 9000])
        a = np.zeros((DAYS, 3))
        for k in range(3):
            e = 0.0
            for d in range(DAYS):
                e = 0.6 * e + 0.25 * r.standard_t(5)
                a[d, k] = e
        day = np.repeat(np.arange(DAYS), r.poisson(1.4, DAYS))
        le = np.log(base) + 0.35 * r.standard_t(4, len(day)) / np.sqrt(2)   # heavier tails than synthetic.py
        kind = np.full(len(day), "none", dtype=object)
        late = np.nonzero((day > 60) & (day < DAYS - 1))[0]
        for j, ix in enumerate(r.choice(late, N_ORG + N_AMP, replace=False)):
            boost = np.log(r.uniform(5, 9))
            le[ix] += boost
            kind[ix] = "organic" if j < N_ORG else "amplified"
            share = r.uniform(0.3, 0.9, 3)
            spill = boost * share * ((r.random(3) < 0.85) if j < N_ORG else spoof)
            a[day[ix]:day[ix] + 3] += spill
        posts.append(pd.DataFrame({"figure_id": f"F{i:02d}", "kind": kind, "engagement": np.exp(le),
                                   "created_at": T0 + pd.to_timedelta(day * 24 * 60 + np.arange(len(day)) % 600, unit="m")}))
        for k, s in enumerate(SOURCES):
            att.append(pd.DataFrame({"figure_id": f"F{i:02d}", "source": s, "value": 1000 * np.exp(a[:, k]),
                                     "date": T0 + pd.to_timedelta(np.arange(DAYS), unit="D")}))
    return pd.concat(posts, ignore_index=True), pd.concat(att, ignore_index=True)


def run(seeds, spoof):
    c = np.zeros(5, int)
    for s in seeds:
        p, a = simulate(s, spoof)
        f = engagement_flags(p)
        c[4] += (p.kind == "amplified").sum()
        f = add_echo(f[f.signal], a)
        amp, gap = f.kind == "amplified", f.echo_gap == True  # noqa: E712
        c[:4] += [len(f), amp.sum(), gap.sum(), (gap & amp).sum()]
    n, tp, ne, tpe, k = c
    return {"spoof": spoof, "v0.3 precision": tp / n, "v0.3 recall": tp / k, "echo precision": tpe / ne, "echo recall": tpe / k, "bought surges": k}


if __name__ == "__main__":
    print(pd.DataFrame([run(range(5001, 5101), s) for s in (0.0, 0.3, 0.6, 1.0)]).round(2).to_string(index=False))
