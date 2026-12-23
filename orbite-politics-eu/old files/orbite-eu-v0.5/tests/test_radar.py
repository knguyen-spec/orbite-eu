import datetime as dt

import numpy as np
import pandas as pd
import pytest
import yaml

from orbite import radar, trends
from orbite.collectors import gdelt

ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]
REAL = pd.read_csv(ROOT / "data/real/wikipedia_fr_2026-09-01_2026-12-22.csv", parse_dates=["date"])


def test_forecast_never_sees_the_future():
    cut = REAL[REAL.date <= "2026-11-30"]
    a, b = trends.backtest(REAL), trends.backtest(cut)
    m = a.merge(b, on=["date", "topic"])
    assert len(m) == len(b) and np.allclose(m.fade_x, m.fade_y) and np.allclose(m.weight_x, m.weight_y)


def test_real_backtest_beats_no_change():
    s = trends.score(trends.backtest(REAL)).set_index("forecast")
    assert s.loc["fade", "mean_log_error"] < s.loc["same", "mean_log_error"] and s.loc["fade", "direction_right"] > 0.6


def test_calendar_entries_have_a_source_and_sort():
    cal = yaml.safe_load((ROOT / "config/topics.yaml").read_text())["calendar"]
    assert all(e["source"].startswith("https://") for e in cal)
    e = radar.upcoming(cal, dt.date(2026, 12, 23), 90)
    assert [x["in_days"] for x in e] == sorted(x["in_days"] for x in e) and e[0]["in_days"] == 12


class R:
    text = "Your query was too short"

    def __init__(self, j):
        self.j = j

    def raise_for_status(self):
        pass

    def json(self):
        if self.j is None:
            raise ValueError
        return self.j


class S:
    def __init__(self, j):
        self.j = j

    def get(self, *a, **k):
        return R(self.j)


def test_gdelt_parses_and_reports_plain_text_errors():
    j = {"timeline": [{"series": "Average Tone", "data": [{"date": "20261201T000000Z", "value": -1.5}, {"date": "20261202T000000Z", "value": -2}]}]}
    d = gdelt.timeline("x", session=S(j))
    assert d.value.tolist() == [-1.5, -2.0] and d.date[0] == pd.Timestamp("2026-12-01")
    with pytest.raises(RuntimeError):
        gdelt.timeline("x", session=S(None))


def test_tone_shift_compares_a_topic_with_itself():
    r = np.random.default_rng(0)
    v = np.r_[r.normal(-1, 0.3, 50), r.normal(-4, 0.3, 7)]
    p = pd.DataFrame({"date": pd.date_range("2026-10-01", periods=57), "value": v, "topic": "a", "measure": "tone"})
    assert radar.tone_shift(p).loc[0, "shift"] < -2
