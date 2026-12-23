# Orbite

**Measure, never judge.** Orbite checks how public figures' posts are received against each account's own baseline, using free public data only, and turns each signal into a sourced brief a person reviews before anything is published.

| Plan | For | Price (hypothesis) | In the app |
|---|---|---|---|
| **Public** | Voters, students, anyone curious | Free, no account | Candidate census, Wikipedia attention index |
| **Signal** | Journalists, fact-checkers, engaged citizens | 55 €/month, 30-day trial | Baseline chart, flagged posts, comment stance (counts), sourced brief |
| **Expert** | Researchers, think tanks, NGOs | ≈ 490 €/month per team; studies on quote | Coordination bursts, repost network, method pack, CSV export |

Data cost: **0 €**. X is not used (pay-per-use was too expensive for follower-level work).

---

## New in v0.5: the French politics radar

The app now opens on **Radar**: what people look up, what is scheduled, and a 7-day attention forecast.

- `scripts/collect.py --radar` pulls a year of Wikipedia views per topic and 90 days of press volume and tone from GDELT. No keys, 0 €.
- `.github/workflows/collect.yml` runs it every morning. Turn it on: repo **Settings → Actions → General → Workflow permissions → Read and write**, then **Actions → daily radar → Run workflow**.
- Edit `config/topics.yaml` to change issues, poll figures or dated events. Every event needs a source.
- Until the first run, the page shows a saved copy of real data for 4 people (`data/real/`, checked against the totals published by Wikimedia's Pageviews tool).

**Tested on real data** (4 people, 58 start days, overlapping weeks, 1 Sep to 22 Dec 2026): right direction in 73% of weeks with a change above 25%, but only 47% of the big rises were caught; size only 4% better than "same as last week". Four people and one autumn is a small test.

**Not tested live:** the GDELT calls and the daily workflow. The GDELT parser is tested on a sample reply only.

**Collection rules:** use APIs and open indexes, obey robots.txt, keep totals only. franceinfo and France 24 disallow automated access to their feeds, so Orbite does not read them directly. X is not scraped. Press tone is not public opinion.

## New in v0.4: one job per technique

| Technique | Job in Orbite | File |
|---|---|---|
| Machine learning | Simple models the network must beat (logistic regression, gradient boosting) | `experiments/train_models.py` |
| Deep learning (1-D CNN) | Reads the shape of a surge over 48 hours, with its echo in three other places | `orbite/cnn.py` |
| Agent | Picks the next check, stops when evidence agrees or its 10 minutes are up | `orbite/agent.py` |
| RAG | Answers from `knowledge/cards.md` with a source, or refuses | `orbite/rag.py` |
| Generative AI (optional) | Rewrites retrieved cards and briefs; dropped if a sentence has no valid source | `orbite/llm.py` |
| Sealed calls and receipts | User commits before seeing Orbite's reading; anyone can check the receipt | `orbite/ledger.py`, `orbite/calls.py` |

**All v0.4 scores come from simulated surges.** The simulator is ours, so the network may be reading its quirks (for example, how abruptly a bought delivery stops). Real, documented cases are the next test. Agent evidence such as copied comments is also simulated, with rates we assumed.

- Retrain: `pip install -r requirements-train.txt && python experiments/train_models.py` (about 1 minute on 2 CPU cores)
- Re-score the agent and Ask Orbite: `python experiments/evaluate_agent.py`
- Not built: accounts, saved records, lodging the daily chain head with an outside party, live data in the Desk.
- YouTube: do not store statistics beyond 30 days or publish scores from them without YouTube's analytics approval.

---

## 1. Run the demo locally (5 minutes)

```bash
git clone https://github.com/<your-org>/orbite.git && cd orbite
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/make_synthetic.py                        # synthetic demo data + detector scores
streamlit run streamlit_app.py
```

Demo access codes (change them before sharing; see section 3): Signal `signal-demo`, Expert `expert-demo`.

Add real public data at any time, no key needed:

```bash
python scripts/collect.py --check        # which APIs can this machine reach?
python scripts/collect.py --wikipedia    # real daily page views for config/figures.yaml
```

Then switch on **Live data** in the app's sidebar.

## 2. Put it on GitHub

```bash
git init && git add . && git commit -m "Orbite v0.3"
gh repo create <your-org>/orbite --private --source . --push     # or create the repo on github.com
```

- **Actions → tests** runs on every push (`pytest` + synthetic scoring).
- **Daily collection** is not set up yet: the workflow file is missing from the repo.
- Repository secrets (Settings → Secrets and variables → Actions): `YOUTUBE_API_KEY`, `MISTRAL_API_KEY` (optional), `ORBITE_SALT` (any long random string). Variable: `ORBITE_CONTACT` (a project URL or team inbox for the User-Agent).

## 3. Host the demo on Streamlit Community Cloud

1. Go to share.streamlit.io → **Create app** → pick the repo, branch `main`, file `streamlit_app.py`.
2. **Advanced settings → Secrets**: paste `.streamlit/secrets.toml.example` with your own access codes (and `MISTRAL_API_KEY` if you want LLM briefs).
3. Deploy. Each push from the daily workflow redeploys the app with fresh data.

Limits to know: Community Cloud apps sleep when unused and wake on the next visit, and hosting is not in the EU. Fine for a demo with synthetic and public aggregates; for production use an EU host (section 5).

## 4. From demo to real time

| Stage | Freshness | How |
|---|---|---|
| Demo (now) | Daily | GitHub Actions cron → parquet in repo → Streamlit Cloud |
| Pilot (Dec–Jan) | Hourly | Cron every hour for Bluesky; YouTube stays daily (quota); move data from git to object storage (S3-compatible, EU) |
| Production (spring 2027) | Near real time | Bluesky firehose consumer (Jetstream) on a small EU VM; YouTube polling within quota; alerts by email; app on an EU container host (e.g. Scaleway) with a managed database |

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## 5. What the numbers mean (read before the demo)

Detectors scored on **synthetic** planted labels, pooled over 8 seeds (12 fictional figures × 120 days each):

| Detector | Precision | Recall | Worst seed precision | Target (P ≥ 0.70, R ≥ 0.80) |
|---|---|---|---|---|
| Engagement spike (robust z > 3.5) | 0.65 | 1.00 | 0.33 | Precision **missed** |
| Bought followers (step + no viral post) | 1.00 | 1.00 | 1.00 | Met |
| Comment pod (copy-paste share > 30%) | 1.00 | 1.00 | 1.00 | Met |
| Coordinated burst (5+ accounts in 60 s, same text) | 1.00 | 1.00 | 1.00 | Met |

- The perfect scores mean the planted patterns are easy, not that the detectors are right on real data. Report synthetic and real results separately.
- Spike false alarms come from multiple testing: about 1,700 posts are tested, and a MAD estimated from 60 posts gives z-scores heavier tails than a normal curve. Next step: estimate the false-alarm rate on quiet real weeks and consider Benjamini–Hochberg.
- Two method choices are published in the code: no spike flag before 30 posts of history, and a 5% minimum daily change for follower jumps.

## 6. Repository map

```
streamlit_app.py            menu; pages are in views/ (desk.py, monitoring.py)
orbite/collectors/          wikipedia.py · youtube.py · bluesky.py · wikidata.py (free APIs)
orbite/detect.py            robust z, follower steps (+ PELT), comment patterns, repost bursts
orbite/synthetic.py         generator with planted, labelled anomalies (fictional figures)
orbite/evaluate.py          precision / recall against labels
orbite/brief.py             grounded brief: every sentence cites a source ID or is rejected
orbite/stance.py, llm.py    optional Mistral calls (counts only; prompts logged)
orbite/privacy.py           salted hashes, comment scrubbing
orbite/store.py             parquet + DuckDB, no server
scripts/                    make_synthetic.py · collect.py · resolve_accounts.py
config/figures.yaml         who is followed (official accounts only, human-confirmed)
data/census_2026-11-25.csv  real candidate list (LCP, read 25 Nov 2026)
docs/                       ARCHITECTURE · DATA_SOURCES · ETHICS
```

## 7. Before any public launch

- Read the YouTube API Services terms and Bluesky's developer guidelines; store derived aggregates only.
- DPO review (GDPR Art. 9: political opinions). See [docs/ETHICS.md](docs/ETHICS.md).
- Validate stance on 300–500 hand-labelled French comments; run the name-swap bias test on briefs.
