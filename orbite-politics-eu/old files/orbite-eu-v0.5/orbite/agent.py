"""Investigator: a bounded agent that picks the next check, reads the result and decides whether to go on.

It stops when two checks agree and none disagrees, or when its time budget is spent. It never
gives a verdict: the outcome is "leans bought", "leans genuine" or "unclear", with the evidence both ways.
No LLM decides anything here, so the same case always gives the same trail.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .cnn import SurgeCNN
from .surges import ATTACKS, HOURS, surge

LOW, HIGH = 0.2, 0.8
FIRST = ["Claire", "Julien", "Nadia", "Hugo", "Léa", "Marc", "Sofia", "Paul", "Inès", "Yanis"]
LAST = ["Morel", "Faure", "Benali", "Lambert", "Roux", "Garnier", "Diallo", "Perrin", "Lefort", "Haddad"]
TOPICS = ["pensions", "the budget", "energy prices", "schools", "public safety", "hospitals", "farming", "housing"]


@dataclass
class Case:
    id: str
    name: str
    topic: str
    x: np.ndarray            # (4, 48) counts
    copied: float            # share of sampled comments that are word-for-word copies
    burst: int               # most accounts reposting within one minute
    follower_jump: float     # follower change on the day, in %
    truth: str               # simulation only: "organic" or an attack family


@dataclass
class Trail:
    steps: list[dict] = field(default_factory=list)
    outcome: str = "unclear"
    minutes: int = 0


def make_case(seed: int, i: int, bought: float = 0.4) -> Case:
    r = np.random.default_rng([seed, i])
    kind = str(r.choice(ATTACKS)) if r.random() < bought else "organic"
    fake = kind != "organic"
    return Case(id=f"S{seed}-{i:02d}", name=f"{r.choice(FIRST)} {r.choice(LAST)}", topic=str(r.choice(TOPICS)),
                x=surge(r, kind, r.uniform(0, 0.6)),
                copied=float(np.clip(r.beta(3, 6) if fake and r.random() < 0.6 else r.beta(1.5, 18), 0, 1)),
                burst=int(r.integers(5, 14) if fake and r.random() < 0.55 else r.poisson(1.8)),
                follower_jump=float(r.uniform(4, 15) if fake and r.random() < 0.35 else abs(r.normal(0.8, 1.1))), truth=kind)


# Each check returns (direction, sentence): +1 leans bought, -1 leans genuine, 0 says nothing.
def check_shape(c: Case, net: SurgeCNN):
    p = float(net.score(c.x[None])[0])
    d = 1 if p >= HIGH else -1 if p <= LOW else 0
    say = {1: "looks like the bought surges it was trained on", -1: "looks like the genuine surges it was trained on", 0: "could be either"}[d]
    return d, f"The 48-hour curve and its echo elsewhere {say} (model score {p:.2f})."


def check_comments(c: Case, _):
    d = 1 if c.copied >= 0.25 else -1 if c.copied <= 0.05 else 0
    return d, f"{c.copied:.0%} of sampled comments are word-for-word copies."


def check_reposts(c: Case, _):
    d = 1 if c.burst >= 5 else 0        # no burst proves nothing: many bought surges have none
    return d, f"At most {c.burst} account{'s' if c.burst != 1 else ''} reposted within the same minute."


def check_followers(c: Case, _):
    d = 1 if c.follower_jump >= 5 else 0
    return d, f"Followers rose {c.follower_jump:.1f}% that day."


CHECKS = [("Surge shape and echo", check_shape, 1), ("Copied comments", check_comments, 3),
          ("Repost timing", check_reposts, 4), ("Follower jump", check_followers, 2)]      # last value: minutes, assumed


def investigate(c: Case, net: SurgeCNN, budget: int = 10) -> Trail:
    t, todo, score = Trail(), list(CHECKS), []
    while todo:
        lean = sum(score)
        # Leaning genuine: ask a check that could overturn it. Otherwise: cheapest informative check first.
        order = {"Surge shape and echo": 0, "Copied comments": 1, "Repost timing": 2, "Follower jump": 3}
        if lean > 0 or (score and lean == 0):
            order = {"Surge shape and echo": 0, "Repost timing": 1, "Copied comments": 2, "Follower jump": 3}
        todo.sort(key=lambda k: order[k[0]])
        name, fn, cost = todo.pop(0)
        if t.minutes + cost > budget:
            break
        d, text = fn(c, net)
        t.minutes += cost
        score.append(d)
        t.steps.append({"check": name, "direction": d, "finding": text, "minutes": cost})
        plus, minus = score.count(1), score.count(-1)
        if plus >= 2 and minus == 0:
            t.outcome = "leans bought"
            break
        if minus >= 2 and plus == 0:
            t.outcome = "leans genuine"
            break
    if t.outcome == "unclear" and score and score[0] == -1 and 1 not in score:
        t.outcome = "leans genuine"       # natural shape, and nothing found by the checks that could overturn it
    return t


def probability(t: Trail) -> float:
    """What Orbite seals for each outcome. Set by experiments/evaluate_agent.py, on simulation."""
    return {"leans bought": 0.95, "leans genuine": 0.05, "unclear": 0.5}[t.outcome]


__all__ = ["Case", "Trail", "make_case", "investigate", "probability", "HOURS"]
