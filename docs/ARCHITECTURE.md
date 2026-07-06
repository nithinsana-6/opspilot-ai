# Architecture

OpsPilot AI is designed as an offline-first SRE assistant. It does not need an LLM API to produce useful output, but its data model is intentionally shaped so an LLM layer can be added later for natural-language summarization.

## Flow

1. Load incident evidence from JSON and JSONL files.
2. Normalize alerts, logs, deployment events, and runbooks into typed Python objects.
3. Score evidence using severity, log level, error keywords, and deployment recency.
4. Detect root-cause hypotheses from operational patterns.
5. Retrieve relevant runbooks with service-aware lexical ranking.
6. Render Markdown or JSON incident reports.
7. Display the same report in Streamlit for recruiter demos.

## Design Choices

- Deterministic first: every report can be reproduced in CI.
- Evidence-backed: every hypothesis includes evidence IDs.
- DevOps-aligned: the project focuses on incidents, runbooks, deployments, rollback, and SRE workflows.
- Extensible: the report object can be passed to OpenAI, Slack, Jira, PagerDuty, Datadog, or ServiceNow integrations later.

## Future Extensions

- OpenTelemetry trace ingestion
- Datadog/PagerDuty/Jira connectors
- Slack incident channel summarization
- Optional OpenAI summarizer with citation guardrails
- Postmortem generator with action-item extraction
