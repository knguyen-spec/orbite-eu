"""Orbite desk: three surges to look at, your call first, then the evidence.

Everything on this page is simulated, with fictional people. Monitoring holds the v0.3 views.
"""

from __future__ import annotations

import json
import os
import secrets as pysecrets
import sys
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from orbite import METHOD_VERSION, rag  # noqa: E402
from orbite.agent import investigate, make_case, probability  # noqa: E402
from orbite.calls import brier, check_receipt, receipt  # noqa: E402
from orbite.cnn import SurgeCNN  # noqa: E402
from orbite.ledger import Ledger  # noqa: E402
from orbite.surges import CHANNELS, HOURS  # noqa: E402

st.set_page_config(page_title="Orbite desk", page_icon="🪐", layout="wide")
INK, IA, BLUE, AMBER, OK = "#121833", "#6B3FD6", "#3F57D9", "#8F5308", "#11795A"
MARK = {1: "▲ leans bought", -1: "▼ leans genuine", 0: "● says little"}

try:        # Streamlit secrets → environment, so orbite.llm finds the optional Mistral key
    if "MISTRAL_API_KEY" in st.secrets:
        os.environ.setdefault("MISTRAL_API_KEY", st.secrets["MISTRAL_API_KEY"])
except Exception:
    pass


@st.cache_resource
def tools():
    return SurgeCNN(), rag.Index(rag.load())


@st.cache_data
def card(name: str) -> dict:
    return json.loads((ROOT / "orbite" / name).read_text())


net, index = tools()
S = st.session_state
S.setdefault("seed", pysecrets.randbelow(100_000))
S.setdefault("ledger", Ledger())
S.setdefault("calls", {})
S.setdefault("day", 0)


def case(i: int):
    return make_case(S.seed, S.day * 3 + i)


def pct(p: float) -> str:
    return f"{100 * p:.0f}%"


def curve(c, shade=None) -> go.Figure:
    f = go.Figure()
    h = list(range(HOURS))
    if shade is not None and shade.max() > 0.02:
        for t in h:
            if shade[t] > 0.5 * shade.max():
                f.add_vrect(x0=t - 0.5, x1=t + 0.5, fillcolor=AMBER, opacity=0.16, line_width=0)
    f.add_scatter(x=h, y=c.x[0], mode="lines", line=dict(color=INK, width=3), name="This post")
    for k, col in zip((1, 2, 3), (BLUE, "#C2185B", OK)):
        f.add_scatter(x=h, y=c.x[k], mode="lines", line=dict(color=col, width=1.5), name=CHANNELS[k].capitalize(), yaxis="y2")
    f.update_layout(height=330, margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Hours since posting", yaxis=dict(title="Engagement per hour", rangemode="tozero"),
                    yaxis2=dict(title="Attention elsewhere", overlaying="y", side="right", showgrid=False, rangemode="tozero"), legend=dict(orientation="h", y=-0.25))
    return f


st.markdown("## 🪐 Is this surge real?")
st.caption(f"Training mode: simulated surges, fictional people · method {METHOD_VERSION}")
today, askt, record, check, learn = st.tabs(["Today", "Ask Orbite", "My record", "Check a receipt", "How it works"])

# ---------- Today ----------
with today:
    cs = [case(i) for i in range(3)]
    left, right = st.columns([1, 2.4], gap="large")
    with left:
        st.markdown(f"**Set {S.day + 1}: three surges**")
        i = st.radio("Surge", range(3), label_visibility="collapsed", key=f"pick{S.day}",
                     format_func=lambda k: f"{cs[k].name} on {cs[k].topic}")
        done = sum(c.id in S.calls for c in cs)
        st.progress(done / 3, f"{done} of 3 called")
        if done == 3 and st.button("Next three", type="primary"):
            S.day += 1
            st.rerun()
    c = cs[i]
    with right:
        st.markdown(f"#### {c.name} on {c.topic}")
        rec = S.calls.get(c.id)
        st.plotly_chart(curve(c, net.explain(c.x) if rec else None), width="stretch", key=f"fig{c.id}{bool(rec)}")
        if rec is None:
            st.markdown("**Your call first.** Orbite shows its reading after you seal yours.")
            p = st.slider("Chance this attention was bought", 0, 100, 50, 5, format="%d%%", key=f"s{c.id}")
            if st.button("Seal my call", type="primary", key=f"b{c.id}"):
                t = investigate(c, net)
                n = len(S.ledger.public)
                S.ledger.seal({"case": c.id, "chance_bought": p / 100, "orbite_chance": probability(t), "method": METHOD_VERSION, "simulated": True})
                S.calls[c.id] = {"n": n, "p": p / 100, "orbite": probability(t), "bought": c.truth != "organic", "name": c.name, "topic": c.topic,
                                 "outcome": t.outcome, "steps": t.steps, "minutes": t.minutes, "truth": c.truth}
                st.rerun()
        else:
            a, b, d = st.columns(3)
            a.metric("You said", pct(rec["p"]))
            b.metric("Orbite leans", rec["outcome"].removeprefix("leans ").capitalize())
            d.metric("What it was", "Bought" if rec["bought"] else "Genuine")
            if rec["bought"]:
                st.caption({"burst": "The simulator delivered it in one short burst.", "steps": "The simulator delivered it in several timed batches.",
                            "trickle": "The simulator spread it out evenly to look natural.", "mimic": "The simulator copied a natural curve. This is the hardest kind to catch."}[rec["truth"]])
            st.markdown(f"**What the investigator checked** · {rec['minutes']} of 10 minutes used")
            for s in rec["steps"]:
                st.markdown(f"- **{s['check']}** · {MARK[s['direction']]}  \n  {s['finding']}")
            st.caption("Amber hours pushed the model's score up most. A reading is a reason to look, not proof.")
            r = receipt(S.ledger.public[rec["n"]], S.ledger.reveal(rec["n"]), S.ledger.head())
            st.download_button("Download receipt", json.dumps(r, indent=1, ensure_ascii=False), file_name=f"orbite_receipt_{c.id}.json", mime="application/json")

# ---------- Ask ----------
with askt:
    st.markdown("Ask about the rules, the method or the data, in English or French. **If Orbite has no source, it says so.**")
    q = st.text_input("Question", placeholder="Does VIGINUM cover manipulation inside France?")
    if q:
        a = rag.ask(q, index)
        if a["status"] == "no source":
            st.warning("No source for that in Orbite's library, so no answer. Orbite never predicts results or rates candidates.")
        else:
            for s in a["sentences"]:
                st.markdown(s)
            for h in a["cards"]:
                st.caption(f"[{h['id']}] {h['title']} · {h['source']}")
    with st.expander(f"What's in the library ({len(index.cards)} cards)"):
        for h in index.cards:
            st.markdown(f"- **{h['title']}** · {h['source']}")

# ---------- Record ----------
with record:
    calls = list(S.calls.values())
    if not calls:
        st.info("Seal your first call in Today. Your record builds from there.")
    else:
        you, orb = brier(calls), brier([{"p": x["orbite"], "bought": x["bought"]} for x in calls])
        a, b, d = st.columns(3)
        a.metric("Calls sealed", len(calls))
        b.metric("Your score", f"{you:.2f}", help="Brier score. 0 is perfect; always saying 50% gives 0.25.")
        d.metric("Orbite's score", f"{orb:.2f}")
        st.caption("Lower is better. Always answering 50% scores 0.25." + (" Under 30 calls, luck decides most of this." if len(calls) < 30 else ""))
        st.dataframe([{"Surge": f"{x['name']} on {x['topic']}", "You said": pct(x["p"]), "Orbite": x["outcome"], "It was": "bought" if x["bought"] else "genuine"}
                      for x in calls], hide_index=True, width="stretch")
        st.caption("The record lasts for this session only. Accounts and storage are not built yet.")

# ---------- Receipt ----------
with check:
    st.markdown("Got an Orbite receipt with an article? Check that the call was not changed after it was sealed.")
    up = st.file_uploader("Receipt (.json)", type="json")
    if up is not None:
        try:
            r = json.loads(up.getvalue().decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            r = None
        ok, why = check_receipt(r)
        (st.success if ok else st.error)(why)
        if ok:
            st.json(r["revealed"]["alert"])
            st.caption(f"Written time: {r['entry']['at']}. This time is only proven if that day's chain head was lodged with someone outside Orbite. In this demo it was not.")

# ---------- How it works ----------
with learn:
    m, g = card("model_card.json"), card("agent_card.json")
    st.warning("Every score here comes from simulated surges. None of it shows how Orbite performs on real accounts.")
    st.markdown("#### Does deep learning earn its place?")
    names = {"burst": "Burst", "steps": "Timed batches", "trickle": "Trickle", "mimic": "Copies natural curve"}
    st.dataframe([{"Model": r["model"], "Ranking quality (AUC)": round(r["auc"], 2), "Precision": pct(r["precision"]), "Bought surges caught": pct(r["recall"]),
                   "…of the hardest kind": pct(r["recall_mimic"])} for r in m["standard"]], hide_index=True, width="stretch")
    st.markdown("#### Attacks the model has never seen")
    st.dataframe([{"Attack left out of training": names[r["attack"]], **{k: pct(r[k]) for k in ("Logistic regression", "Gradient boosting", "CNN")}} for r in m["unseen"]],
                 hide_index=True, width="stretch")
    st.caption("Share caught. An attacker who copies natural behaviour gets past a model that never trained on it.")
    st.markdown("#### How many alerts would be right?")
    base = st.slider("If this share of surges is really bought", 1, 50, 5, format="%d%%") / 100
    r = next(x for x in m["standard"] if x["model"] == "CNN")
    st.markdown(f"The network alone would be right **{pct(base * r['recall'] / (base * r['recall'] + (1 - base) * r['false_alarm']))}** of the time. "
                "That is why a second check and a person come before any alert.")
    st.markdown("#### The investigator")
    st.markdown(f"With 40% bought surges, it left **{pct(g['0.4']['unclear']['share'])}** of cases unclear for a person and used {g['0.4']['minutes']:.1f} of 10 minutes on average. "
                f"With 5% bought, it left **{pct(g['0.05']['unclear']['share'])}** unclear.")
