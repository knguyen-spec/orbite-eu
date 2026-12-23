![Orbite](assets/logo.svg)

# Orbite Politics EU
### Making political promises measurable — from words to action.

**Orbite is a political-accountability and intelligence platform.** It connects public commitments to the institutional steps required to make them real, helping citizens understand what political representatives promise and helping organisations assess what policy developments may mean.

> **Mission** — Keep democracy alive by showing every citizen, clearly and fairly, how a political promise becomes action.
>
> **Vision** — A world where political decisions are transparent, public commitments can be independently evaluated, and democratic accountability is supported by accessible, reliable evidence.

**Our principle: no document, no step.** Every status must be supported by a dated, traceable source.

## The problem

Political information is scattered across programmes, parliamentary records, legislation, public statements and media. It is difficult to distinguish a political announcement from a measure that has been voted, adopted or implemented. For citizens, this creates information overload. For organisations exposed to political and regulatory change, it creates analytical and operational risk.

## What Orbite does

Orbite structures the journey from political promise to public action:

**Said → Planned → Voted → Decreed → In force**

For each measure, the platform aims to show:
- the institutional route required for implementation;
- the relevant bill, amendment, vote, decree or official record;
- the status, date and source behind each step;
- the remaining obstacles, dependencies and uncertainties.

Orbite does not tell people how to vote, rank politicians with a single score or present forecasts as facts. It makes the evidence and gaps visible.

## Who it serves

| Audience | Value | Model |
|---|---|---|
| **Risk teams** — banks, insurers and asset managers | Evidence-led monitoring of policy routes, timing, budget exposure and relevant changes | Primary paid subscription |
| **Research organisations** | Structured, dated datasets and collaborative research | Data licence and research partnerships |
| **Newsrooms** | Verified timelines, alerts, charts and questions for public scrutiny | Media subscription and partnerships |
| **Citizens** | Clear, accessible information about political commitments and their progress | Free, in every market |

**Commercial focus:** start with French country-risk use cases and institutional buyers. “Global” initially means serving clients internationally—not claiming comprehensive global political coverage.

## What makes Orbite different

1. **A traceable promise-to-action history.** Each step is tied to a source and date; unsupported progress is not assumed.
2. **A consistent, explainable method.** The same rules apply across political positions, with visible uncertainty and corrections.
3. **A growing longitudinal dataset.** The dated history, local institutional mappings and reviewed methodology can become more defensible over time.
4. **Independence by design.** Parties, candidates and campaigns are never customers. Public facts are available to everyone at the same time; clients pay for tools, analysis and time saved—not privileged facts.

## Business model and safeguards

The initial revenue engine is B2B subscriptions for risk teams, followed by research licences and newsroom products. The citizen-facing service remains free.

Orbite will not sell reader data, use political advertising or accept money from parties, candidates or campaigns. Citizen-interest reporting is based on aggregated information, with privacy safeguards; it is not represented as a representative opinion poll. Privacy and legal controls must be independently reviewed before public launch.

## Five-year path: validate before scaling

These are **targets to test, not forecasts**. The project has not yet secured paying customers. Each expansion depends on passing the previous stage's commercial and quality gates.

| Year | Focus | Annual sales target | Gate |
|---|---|---:|---|
| **2027** | France: prove the model | **€58K** | 3 paying risk teams; 1 renewal or longer-term contract |
| **2028** | Italy and Poland | **€163K** | Comparable quality to France; 1 paying client in each market |
| **2029** | Selective EMEA and North America | **€348K** | Repeatable country launch and credible paying demand |
| **2030** | Operational scalability | **€663K** | 12 consecutive months with more cash in than out |
| **2031** | Product and customer diversification | **€1.17M** | Each new product demonstrates paying demand within 12 months |

France is the must-win market. The UK and Canada are potential first English-speaking expansions; US entry should initially focus on selling European intelligence to US clients rather than competing directly in US legislative tracking. Any Middle East or African pilot requires reliable public records, free elections and a careful local-risk assessment.

## Where the product stands

The current project includes a working prototype and demo, a structured dataset of 193 measures from eight 2027 programmes, a rule-based route reader, theme classification, source retrieval experiments and a Citizen Concerns prototype.

**Important limitations:** Citizen Concerns currently uses simulated readers; the predictive model is not yet built; speech-to-text and regional analysis are not yet implemented; source retrieval needs improvement. Model and prototype results are experimental, not proof of production readiness. Legal-route classifications require expert review before being relied on operationally.

## First priorities

1. Validate the French risk-team problem through structured customer interviews and a paid pilot.
2. Connect authoritative legislative and legal sources, beginning with Légifrance and parliamentary open data.
3. Have the methodology and privacy design reviewed by independent legal and research experts.
4. Improve source retrieval and measure accuracy against a documented test set.
5. Expand only when customer renewal, data quality and unit economics justify it.

## Try the prototype

Open **[`demo.html`](demo.html)** in a browser.

To run the Streamlit app:

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Run the test suite:

```bash
python -m pytest tests
```

**Positioning:** Orbite is not another political news feed. It is an evidence-led system for following public commitments through the institutions that turn them into action.
