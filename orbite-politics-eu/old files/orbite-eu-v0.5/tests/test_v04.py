import numpy as np

from orbite import rag
from orbite.agent import investigate, make_case
from orbite.calls import brier, check_receipt, receipt
from orbite.cnn import SurgeCNN
from orbite.ledger import Ledger
from orbite.surges import batch


def test_cnn_beats_chance_on_fresh_simulated_surges():
    X, y, _ = batch(777, 600)
    p = SurgeCNN().score(X)
    assert p[y == 1].mean() > 0.7 and p[y == 0].mean() < 0.3 and ((0 <= p) & (p <= 1)).all()


def test_cnn_ignores_account_size():
    X, _, _ = batch(5, 50)
    net = SurgeCNN()
    assert np.median(np.abs(net.score(X * 50.0) - net.score(X * 5.0))) < 0.05      # hours with zero counts still leak a little size


def test_agent_is_bounded_and_repeatable():
    net = SurgeCNN()
    for i in range(40):
        c = make_case(3, i)
        a, b = investigate(c, net, budget=6), investigate(c, net, budget=6)
        assert a.minutes <= 6 and a.steps == b.steps and a.outcome in {"leans bought", "leans genuine", "unclear"}


def test_ask_cites_or_refuses():
    ix = rag.Index(rag.load())
    a = rag.ask("When is the second round?", ix)
    assert a["status"] == "answer" and a["cards"][0]["source"].startswith("http") and a["sentences"][0].endswith("[C3]")
    assert rag.ask("Who will win the election?", ix)["status"] == "no source"


def test_receipt_catches_edits():
    L = Ledger()
    L.seal({"post": "P1", "chance_bought": 0.7})
    r = receipt(L.public[0], L.reveal(0), L.head())
    assert check_receipt(r)[0]
    r["revealed"]["alert"] = {"post": "P1", "chance_bought": 0.1}
    assert not check_receipt(r)[0] and not check_receipt({})[0] and not check_receipt([])[0]


def test_brier_skips_open_calls():
    assert brier([{"p": 1.0, "bought": True}, {"p": 0.5, "bought": False}, {"p": 0.1, "bought": None}]) == 0.125
    assert brier([]) is None
