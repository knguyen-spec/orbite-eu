import copy
import datetime as dt

import pytest

from orbite import check, data, seal, timing


def test_data_is_valid_and_treats_everyone_the_same():
    d = data.promises()
    assert len(d["candidates"]) == 9 and all(set(d["questions"]) <= set(c) for c in d["candidates"])
    assert all(sum(r[a] for a in data.ANSWERS) == 9 for r in data.by_question(d))


def test_ladder_gap():
    e = {x["step"]: x["date"] for x in data.ladder()["case"]["events"]}
    assert (e["decreed"] - e["voted"]).days == 129


@pytest.mark.parametrize("text,answered", [
    ("We will raise the minimum wage.", set()),
    ("Nous rendrons la France plus juste.", set()),
    ("Retirement at 62 by 1 January 2028, through a law.", {"measure", "date", "route"}),
    ("Le SMIC sera porté à 1 700 euros nets par décret dans les 100 premiers jours.", {"measure", "date", "route", "money"}),
    ("We will act in 2028.", {"date"}),
    ("First, we repeal the 2023 reform; it costs €9bn, funded by savings.", {"measure", "date", "money", "step"}),
])
def test_check(text, answered):
    got = {q for q, v in check.check(text).items() if v}
    assert got == answered


def test_seal_shows_changes_and_tampering():
    d = data.promises()
    c = seal.add([], d, "2026-12-23")
    assert seal.verify(c) and all(s["unchanged"] for s in seal.status(c, d)) and seal.add(c, d, "2026-12-24") == c
    e = copy.deepcopy(d)
    e["candidates"][0]["promise"] += " maybe"
    assert [s["unchanged"] for s in seal.status(c, e)].count(False) == 1 and len(seal.add(c, e, "2026-12-24")) == 10
    bad = copy.deepcopy(c)
    bad[2]["on"] = "2020-01-01"
    assert not seal.verify(bad) and not seal.verify(c[1:])


def test_committed_seals_match_the_data():
    c = seal.load()
    assert seal.verify(c) and all(s["unchanged"] for s in seal.status(c, data.promises()))


def test_timing_uses_the_real_case():
    w = timing.defaults()
    assert (w["vote"], w["decree"], w["live"]) == (68, 129, 116)
    assert timing.path(dt.date(2027, 5, 14), "decree", w)[-1][1] == dt.date(2027, 5, 14) + dt.timedelta(days=245)


def test_every_measure_has_a_known_route():
    m = data.measures()
    assert len(m) == 193 and {r["route"] for r in m} == set(data.ROUTES)
    assert all(r["low"] <= r["central"] <= r["high"] for r in m)


def test_routes_read_from_the_obstacle():
    from scripts.import_measures import route
    assert route("x", "x", "Un décret suffit.") == "decree"
    assert route("x", "x", "Par la loi de finances ; publique, que.") == "law"
    assert route("x", "x", "Chemin : article 89, puis référendum.") == "constitution"
    assert route("x", "x", "Capacités à bâtir.") == "not stated"


def test_search_finds_and_refuses():
    from orbite import themes
    assert themes.search("Annuler la dette BCE", 1)[0][0] == next(m["n"] for m in data.measures() if m["measure"] == "Annuler la dette BCE")
    assert themes.search("Mon ordinateur ne démarre plus") == []


def test_model_card_matches_the_models():
    import json
    from orbite import themes
    assert json.loads((data.DATA / "model_card.json").read_text(encoding="utf-8")) == themes.evaluate()
