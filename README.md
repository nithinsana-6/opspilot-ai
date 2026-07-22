# OpsPilot AI

AI-assisted incident triage and runbook retrieval workbench for DevOps and SRE teams.

Live demo: [opspilot-ai-elkcx4q97w5a9sebdkskg4.streamlit.app](https://opspilot-ai-elkcx4q97w5a9sebdkskg4.streamlit.app)

OpsPilot AI analyzes alerts, logs, deployment events, and runbooks to produce a release/incident readiness report with severity, likely root causes, evidence, and recommended next actions. The first version is deterministic and offline, so recruiters and CI systems can run it without API keys.

## Why This Project Exists

Production incidents are usually not blocked by a lack of dashboards. They are blocked by slow context gathering: which service changed, which alerts fired, which logs matter, what runbook applies, and what action is safe. OpsPilot AI demonstrates how AI-assisted operations can reduce that investigation time while keeping every recommendation tied to evidence.

## Features

- Correlates alerts, logs, and deployment events by service and time window
- Scores incident severity using alert priority, error volume, deployment recency, and signal diversity
- Generates root-cause hypotheses with confidence and evidence citations
- Retrieves relevant runbooks using service-aware lexical ranking
- Produces Markdown and JSON incident reports
- Includes Streamlit demo, CLI, tests, Dockerfile, GitHub Actions CI, sample data, and architecture docs

## Quick Start

```powershell
python -m opspilot_ai.cli analyze data/sample_incident --format markdown
```

Write JSON output:

```powershell
python -m opspilot_ai.cli analyze data/sample_incident --format json --out incident_report.json
```

Run tests:

```powershell
python -m unittest discover tests
```

Run the Streamlit demo:

```powershell
pip install -r requirements-streamlit.txt
streamlit run streamlit_app.py
```

## Recruiter Demo Story

1. Load the sample incident.
2. Show how alerts, logs, and deploy events are correlated.
3. Explain the root-cause hypothesis and evidence trail.
4. Open the retrieved runbook and recommended rollback/verification steps.
5. Show tests, CI, Dockerfile, and docs to prove the project is production-minded.

## Tech Stack

Python, deterministic retrieval, incident scoring, evidence ranking, Streamlit, Docker, GitHub Actions, JSON/Markdown reporting.

## Deploy

See `docs/DEPLOY_STREAMLIT.md`. The recommended Streamlit Cloud main file is `streamlit_app.py`. Streamlit is included in the root `requirements.txt` so Streamlit Cloud can install the app automatically.

## Resume Bullet

Built OpsPilot AI, an AI-assisted SRE incident triage and runbook retrieval workbench that correlates alerts, logs, deployments, and runbooks to generate severity scores, root-cause hypotheses, evidence-backed recommendations, and Markdown/JSON incident reports.
