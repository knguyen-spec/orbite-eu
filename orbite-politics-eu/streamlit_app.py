"""Orbite Politics EU, version Kelsy v1. Run with: streamlit run streamlit_app.py"""
import datetime as dt
import html

import plotly.graph_objects as go
import streamlit as st

from orbite import check, data, seal, themes, timing

st.set_page_config(page_title="Orbite Politics EU", page_icon="assets/logo.svg", layout="wide")
GREEN, RED, INK = "#1F5C4A", "#E4572E", "#14231E"
CELL = {"yes": ("#CFE3DA", "Yes"), "partly": ("#F6E7C8", "Partly"), "not stated": ("#F1F1F1", "Not stated")}
P, L, CHAIN = data.promises(), data.ladder(), seal.load()
Q = P["questions"]

st.image("assets/logo.svg", width=190)
st.markdown("### What could really happen after the vote")
st.caption("Orbite shows what each promise needs to become real, and how far it has gone. No document, no step. Version: Kelsy v1.")
st.markdown("**Our mission:** keep democracy alive by showing every citizen, clearly and fairly, how a political promise becomes action.")
routes, gap, board, test, when, wording = st.tabs(["What could pass?", "From vote to real life", "2027 promises", "Test a promise", "When could it be real?", "Has the wording changed?"])

with routes:
    M = data.measures()
    hard = sum(m["route"] in ("constitution", "treaty or EU") for m in M)
    dec = sum(m["route"] == "decree" for m in M)
    st.markdown(f"#### Only {dec} of {len(M)} measures are marked as possible by decree alone. {hard} need a new constitution text or Europe's agreement.")
    a, b, c = st.columns([2, 2, 3])
    who = a.multiselect("Candidate", sorted({m["candidate"] for m in M}, key=lambda n: n.split()[-1]), placeholder="All")
    way = b.multiselect("Route", list(data.ROUTES), format_func=data.ROUTES.get, placeholder="All")
    ask = c.text_input("Search in French", placeholder="retraite, logement, immigration…")
    T = themes.read("texts.csv")
    hits = {T[i]["text"]: n for n, (i, _) in enumerate(themes.search(ask, 40))} if ask.strip() else None
    show = [m for m in M if (not who or m["candidate"] in who) and (not way or m["route"] in way)]
    if hits is not None:
        rank = {i: hits[r["text"]] for i, r in enumerate(T[:len(M)]) if r["text"] in hits}
        show = sorted((m for m in show if m["n"] in rank), key=lambda m: rank[m["n"]])
    if show:
        st.dataframe([{"Candidate": m["candidate"], "Theme": m["theme"], "Measure (French)": m["measure"], "Route": data.ROUTES[m["route"]],
                       "Budget effect in 2030, € bn a year": f"{m['low']:+.1f} to {m['high']:+.1f}" if m["low"] or m["high"] else "no figure",
                       "What stands in the way (French)": m["obstacle"]} for m in show], hide_index=True, width="stretch", height=430)
    else:
        st.info("Nothing close enough was found. Try other words, or remove a filter.")
    st.caption("Measures, obstacles and cost ranges: Promesses 2027 (p2027.org), 22 December 2026, CC BY 4.0. Its cost ranges are its own estimates. "
               "A minus sign means a bigger deficit. Orbite reads the route from the obstacle text; a lawyer has not checked it.")

with gap:
    ev = L["case"]["events"]
    days = {e["step"]: e["date"] for e in ev}
    wait = (days["decreed"] - days["voted"]).days
    st.markdown(f"#### {L['case']['title']}")
    st.markdown(f"**The law was dated 30 December 2025. For the next {wait} days, the decrees that made it usable did not exist.** "
                "An MP reported that people close to retirement had no practical details, and could not tell how it fitted with their employer's obligations.")
    lab = {s["id"]: s["label"] for s in L["steps"]}
    y = [lab[e["step"]] for e in ev]
    f = go.Figure()
    f.add_scatter(x=[e["date"] for e in ev], y=y, mode="lines", line=dict(color=GREEN, width=4, shape="hv"), hoverinfo="skip")
    f.add_scatter(x=[days["voted"], days["decreed"]], y=[lab["voted"]] * 2, mode="lines", line=dict(color=RED, width=9), hoverinfo="skip")
    f.add_scatter(x=[e["date"] for e in ev], y=y, mode="markers+text", marker=dict(size=15, color=GREEN), text=[f"{e['date']:%d %b %Y}" for e in ev],
                  textposition="top center", customdata=[e["what"] for e in ev], hovertemplate="%{customdata}<extra></extra>")
    mid = days["voted"] + (days["decreed"] - days["voted"]) / 2
    f.add_annotation(x=mid, y=lab["voted"], text=f"<b>{wait} days: voted, not usable</b>", showarrow=False, yshift=-20, font=dict(color="#A83A17", size=14))
    f.update_layout(height=360, showlegend=False, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="white", font=dict(color=INK, size=14),
                    yaxis=dict(categoryorder="array", categoryarray=[s["label"] for s in L["steps"][1:]], range=[-0.5, 3.6]), xaxis=dict(gridcolor="#EEE", range=["2025-10-01", "2026-10-10"]))
    st.plotly_chart(f, width="stretch")
    for e in ev:
        st.markdown(f"- **{lab[e['step']]}**, {e['date']:%d %B %Y}: {e['what']} ([source]({e['source']}))")
    st.markdown("#### The five steps")
    st.dataframe([{"Step": s["label"], "Counts only with": s["proof"]} for s in L["steps"]], hide_index=True, width="stretch")

with board:
    st.markdown(f"#### {P['theme']}: the same five questions for every candidate")
    n = len(P["candidates"])
    for col, r in zip(st.columns(5), data.by_question(P)):
        col.metric(r["question"], f"{r['yes']} of {n}", help="Candidates with a full answer in the source")
    head = "".join(f"<th title='{html.escape(m['help'])}'>{html.escape(m['label'])}</th>" for m in Q.values())
    rows = ""
    for c in P["candidates"]:
        cells = ""
        for q in Q:
            a, note = c[q]
            bg, word = CELL[a]
            cells += f"<td style='background:{bg}'><b>{word}</b>{'<br>' + html.escape(note) if note else ''}</td>"
        rows += f"<tr><td><b>{html.escape(c['name'])}</b> ({html.escape(c['party'])})<br>{html.escape(c['promise'])}<br><a href='{html.escape(c['source'])}'>source</a></td>{cells}</tr>"
    st.markdown("<style>.k{border-collapse:collapse;font-size:.84rem;min-width:900px}.k th,.k td{border:1px solid #DDE5E1;padding:8px;vertical-align:top;text-align:left;color:#14231E}"
                f".k td:first-child{{min-width:210px}}</style><div style='overflow-x:auto'><table class='k'><tr><th>Candidate and promise</th>{head}</tr>{rows}</table></div>", unsafe_allow_html=True)
    st.caption(f"Alphabetical order. Read on {P['read_on']:%d %B %Y}, mostly from one secondary source; to be checked against each candidate's own text. "
               "The answers show how much detail was found, not whether a promise is good, and candidates are never ranked.")

with test:
    st.markdown("#### Paste a promise. See which questions it leaves open.")
    t = st.text_area("Promise, in English or French", "We will raise the minimum wage.", height=90)
    if t.strip():
        found = check.check(t)
        for col, (q, m) in zip(st.columns(5), Q.items()):
            col.markdown(f"**{m['label']}**")
            if found[q]:
                col.success(f"Found: {found[q][:40]}")
            else:
                col.warning("Open")
        ask = check.missing(t)
        if ask:
            st.markdown("**Questions to ask the candidate**")
            st.markdown("\n".join(f"- {a}" for a in ask))
        else:
            st.markdown("**All five questions have an answer in the wording.** Now check whether the answers are true.")
    st.caption("Simple word rules, no AI. They can miss unusual phrasing, and they do not judge the promise.")

with when:
    st.markdown("#### If work starts on day one, when does it reach people?")
    a, b = st.columns(2)
    start = a.date_input("Work starts", dt.date(2027, 5, 14), help="The president's current term ends on 13 May 2027 at the latest")
    route = b.radio("Route", ["law", "decree"], format_func={"law": "New law, then decrees", "decree": "Decree only"}.get, horizontal=True)
    d0, waits = timing.defaults(), {}
    for col, s in zip(st.columns(len(timing.STAGES[route])), timing.STAGES[route]):
        waits[s] = col.number_input(timing.LABELS[s], 0, 1500, d0[s], 5)
    steps = timing.path(start, route, waits)
    st.metric("Reaches people around", f"{steps[-1][1]:%B %Y}", f"{(steps[-1][1] - start).days} days after the start", delta_color="off")
    st.markdown(" → ".join(f"**{ {'bill': 'Bill', 'vote': 'Law', 'decree': 'Decrees', 'live': 'In force'}[k] }** {v:%d %b %Y}" for k, v in steps))
    st.caption("A planning aid, not a forecast. The waits come from one real case (pensions, 2025-26), except the 60 days to table a bill, which is our assumption. Change them. A law also needs a majority.")

with wording:
    ok = seal.verify(CHAIN)
    (st.success if ok else st.error)("The seal chain is intact." if ok else "The seal chain is broken: do not rely on it.")
    st.dataframe([{"Candidate": s["name"], "Sealed on": s["sealed_on"], "Wording": "same as sealed" if s["unchanged"] else "changed since sealing", "Versions": s["versions"]}
                  for s in seal.status(CHAIN, P)], hide_index=True, width="stretch")
    st.caption("Each record has a fingerprint. If one word changes, the fingerprint no longer matches. The date needs an outside witness, which this demo does not have yet.")
