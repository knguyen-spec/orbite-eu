"""Radar: French politics, what people look up now and what may come next. Real, aggregate data."""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from orbite import radar, store, trends  # noqa: E402

st.set_page_config(page_title="Orbite radar", page_icon="📡", layout="wide")
GREY, ACCENT = "#9AA3B5", "#3F57D9"
cfg = yaml.safe_load((ROOT / "config" / "topics.yaml").read_text(encoding="utf-8"))


@st.cache_data(ttl=3600)
def load():
    d = store.read("topic_views", "live")
    if d is not None and not d.empty:
        return d, "live"
    return pd.read_csv(ROOT / "data" / "real" / "wikipedia_fr_2026-09-01_2026-12-22.csv", parse_dates=["date"]), "saved"


views, origin = load()
last = views["date"].max().date()


@st.cache_data
def forecast(d: pd.DataFrame):
    return trends.score(trends.backtest(d)), radar.moving(trends.outlook(d))


score, out = forecast(views)
st.markdown("## 📡 What French politics will talk about next")
st.caption(f"Real French Wikipedia views, {views['date'].min():%d %b %Y} to {last:%d %b %Y}" + ("" if origin == "live" else " · saved copy, 4 people; run the daily collection for all topics"))

st.markdown("#### Coming up")
ev = radar.upcoming(cfg["calendar"], dt.date.today(), 120)
st.dataframe([{"Date": e["date"], "Days": e["in_days"], "Topic": e["topic"], "Why": e["why"], "Source": e["source"]} for e in ev], hide_index=True, width="stretch",
             column_config={"Source": st.column_config.LinkColumn(display_text="open"), "Date": st.column_config.DateColumn(format="D MMM YYYY")})

st.markdown("#### Attention now")
names = list(out["topic"])
pick = st.selectbox("Highlight", names, label_visibility="collapsed")
f = go.Figure()
for n in sorted(names, key=lambda x: x == pick):
    g = views[views.topic == n]
    f.add_scatter(x=g.date, y=g.views, mode="lines", name=n, line=dict(color=ACCENT if n == pick else GREY, width=2.5 if n == pick else 1), showlegend=False)
f.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Views per day", yaxis_rangemode="tozero")
st.plotly_chart(f, width="stretch")

st.markdown("#### Next 7 days")
st.dataframe([{"Topic": r.topic, "Last 7 days": f"{r.last_7d:,}", "Usual week": f"{r.usual_7d:,}", "Now": r.state, "Forecast": f"{r.next_7d:,}", "Likely range": f"{r.low:,} to {r.high:,}"}
              for r in out.itertuples()], hide_index=True, width="stretch")
d = score.set_index("forecast")
st.caption(f"On past weeks with a big change, the forecast got the direction right {d.loc['fade', 'direction_right']:.0%} of the time, "
           f"but it caught only {d.loc['fade', 'rises_caught']:.0%} of big rises: it is better at seeing attention fade than at seeing it start. "
           f"On size, it is only {1 - d.loc['fade', 'mean_log_error'] / d.loc['same', 'mean_log_error']:.0%} better than assuming nothing changes.")

st.markdown("#### What people say matters")
cc = cfg["concerns"]
st.dataframe([{"Issue": k, "Will weigh most in their vote": f"{v}%"} for k, v in cc["values"].items()], hide_index=True)
st.caption(f"Source: {cc['source']}. Wikipedia shows interest in people far more than in issues, so issues need press data and polls.")

st.markdown("#### Press tone by issue")
press = store.read("press", "live")
if press is None or press.empty:
    st.info("No press data yet. The daily collection fills this in from GDELT, an open news index.")
else:
    t = radar.tone_shift(press)
    st.dataframe([{"Issue": r.topic, "Tone, last 7 days": round(r.tone_now, 1), "Usual tone": round(r.tone_before, 1),
                   "Change": "more negative" if r.shift < -2 else "more positive" if r.shift > 2 else "no clear change"} for r in t.itertuples()], hide_index=True)
    st.caption("How the press writes, not what the public feels. Compare an issue with its own past only.")
