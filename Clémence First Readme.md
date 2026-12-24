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

---
---

# Comparative analysis: two visions of Orbite

Added 24 December 2026, for the group debrief.

This one-pager (Kelsy's version) and my own reflections describe, under the same name, two substantially different products. The divergence is not cosmetic: it sits at the data layer and the method, which is where a product's identity actually lives. This section lays the two side by side, with the strengths and weaknesses of each, so the group can choose deliberately rather than by default.

## The two projects in one line

Influence version (my reflections): read the social signal on X. Map who carries a political figure's message, measure the gap between replies and likes, detect unusual activity, and make collection viable through a low-cost collection agent. Forward-looking, in the spirit of the professor's 18 December steer toward emerging-theme detection.

Accountability version (this one-pager): read the institutional record. Trace each promise through its legal route, Said → Planned → Voted → Decreed → In force, anchored in official sources such as Légifrance and parliamentary open data, under the rule "no document, no step." Backward-looking: did the promise happen.

## Accountability version — strengths and weaknesses

| Strengths | Weaknesses |
|---|---|
| Free, authoritative sources (Légifrance, open data) remove the X data-cost problem that threatens the influence version | Enters an occupied category: legislative and regulatory tracking already has established vendors (Politico Pro, FiscalNote and EU equivalents) |
| "No document, no step" is a clean, defensible, legally safe principle | Backward-looking by nature, which contradicts the professor's steer toward anticipating emerging themes |
| Clear primary buyer (risk teams) with a credible willingness to pay | Differentiation is thin: a promise tracker is a known, explainable good, not a novel one |
| Lower ethical and legal risk: public facts, no naming of private individuals, independence by design | Drops Orbite's distinctive assets (influence networks, reply/like gap, VIGINUM integrity angle) |
| Concrete traction claimed: 193 measures, route reader, theme classification | Longitudinal dataset as a moat is slow to build and easy for a funded incumbent to match |

## Influence version — strengths and weaknesses

| Strengths | Weaknesses |
|---|---|
| Genuinely differentiated: influence-circle mapping and the reply/like gap are not served by existing players in combination | X API cost is the central viability threat (MVP under €30 vs a naive collection near $130) |
| A real technical moat: the collection-economy agent (z-score vs each author's baseline, 48h wait, budget discipline) | Social-media data on individuals carries higher ethical and legal exposure, needing constant guardrails |
| Forward-looking and aligned with the professor: emerging-theme detection via thematic influence networks | The offer is still rough for an investor: too many promises (agent, unusual activity, long-term network, statement analysis) in one breath |
| A strong integrity narrative (2024 Romanian election, VIGINUM) that gives a reason to exist | Dependence on a single platform (X) whose API terms and pricing can change unilaterally |
| Method grounded in the academic state of the art, which supports a research-partner channel | Harder to prove and to demo; the 18 November POC had to run on a fictional dataset |

## Points where the two already agree

Two building blocks survive whichever engine wins, and should be kept. The primary customer: both land on risk teams and corporate or public-affairs intelligence as the most solvent buyer. The ethical line: independence by design, parties never customers, no political advertising, no sale of reader data. The caveat is that the same buyer would purchase different products in the two versions, legislative tracking versus influence mapping, so agreeing on the buyer is not the same as agreeing on the offer.

## The decision this forces

The question I had framed was whether Orbite leads with theme forecasting, influence mapping or unusual-activity detection. This one-pager does not pick among those three; it introduces a fourth path, legislative accountability. The debrief must therefore first decide whether that fourth path replaces the other three, complements them, or betrays the project's original intent.

Proposed synthesis, to debate: keep the institutional promise-to-action spine as the factual backbone (it is solid and legally safe), but reconnect the influence and emerging-theme layer on top of it as an anticipation signal. That would restore what the accountability one-pager removes, a reason to exist that existing regulatory-tracking vendors do not offer, while keeping the cost discipline and credibility the one-pager buys. The cost of the influence layer stays the open question, and the agent is the proposed answer to it.

## Next step (imperative)

Before any further technical build, produce the customer map. For each candidate category, document three things:

1. Who they are — the precise segment (not "risk teams" but, for example, sovereign-risk analysts at a given type of institution), including categories beyond politics that the same engine could serve, to widen the field of the possible.
2. Their pain point — the concrete problem they face today, in their own terms, and what it currently costs them in time, money or risk.
3. How Orbite answers it — which part of the product meets that need, or what specifically would interest them, and what they would plausibly pay for.

This list is the prerequisite to settling the product direction and to feeding both the technical scope and the business model. It is the professor's stated priority (18 December) and it gates everything downstream: no customer map, no decision on which of the three product identities leads the v1.
