import copy

import numpy as np
import pandas as pd

from orbite.echo import add_echo
from orbite.ledger import Ledger, verify_chain, verify_reveal


def _attention(jump):
    d = pd.date_range("2026-01-01", periods=60)
    r = np.random.default_rng(1)
    rows = []
    for s in ("wikipedia", "youtube", "bluesky"):
        v = 1000 * np.exp(0.1 * r.standard_normal(60))
        v[50] *= jump
        rows += [{"figure_id": "F0", "date": x, "source": s, "value": y} for x, y in zip(d, v)]
    return pd.DataFrame(rows)


def test_echo_separates_spillover_from_isolated_surge():
    f = pd.DataFrame({"figure_id": ["F0"], "created_at": [pd.Timestamp("2026-02-20 09:00")], "signal": [True]})
    assert add_echo(f, _attention(6)).echo_gap[0] is False
    assert add_echo(f, _attention(1)).echo_gap[0] is True


def test_echo_is_unknown_without_enough_sources():
    a = _attention(1)
    f = pd.DataFrame({"figure_id": ["F0"], "created_at": [pd.Timestamp("2026-02-20 09:00")], "signal": [True]})
    assert add_echo(f, a[a.source == "wikipedia"]).echo_gap[0] is None


def test_ledger_detects_tampering_and_verifies_reveals():
    L = Ledger()
    for i in range(3):
        L.seal({"post": f"P{i}", "z": 4.2, "method": "0.4"})
    head = L.head()
    assert verify_chain(L.public, head) and verify_reveal(L.public[1], L.reveal(1))
    bad = copy.deepcopy(L.public)
    bad[1]["at"] = "2020-01-01T00:00:00+00:00"
    assert not verify_chain(bad, head)
    assert not verify_chain(L.public[:2], head)          # dropping a bad call is visible
    r = L.reveal(1); r["alert"]["z"] = 9
    assert not verify_reveal(L.public[1], r)


def test_track_record_keeps_unreviewed_visible():
    L = Ledger()
    for i in range(12):
        L.seal({"post": i})
    for i in range(10):
        L.review(i, "confirmed" if i < 7 else "organic")
    t = L.track_record()
    assert t["precision"] == 0.7 and t["unreviewed"] == 2 and t["low"] < 0.45
