# Evaluation Report

## Goal

Evaluate whether OpsPilot AI produces useful, grounded incident triage output from alerts, logs, deployments, and runbooks.

## Current Eval Cases

| Case | Expected Result | Status |
|---|---|---|
| Checkout 5xx after deployment | Critical severity, deployment regression hypothesis, checkout rollback runbook | Passing |
| Runbook retrieval | Checkout deployment runbook ranks first for checkout timeout query | Passing |
| Recommended actions | Includes rollback and postmortem guidance | Passing |

## Metrics Tracked

- Severity classification
- Top hypothesis correctness
- Runbook top-1 match
- Evidence count
- Action coverage

## Why This Matters

For AI-assisted DevOps tools, correctness is not only about a fluent summary. The assistant must be grounded in operational evidence, cite the data it used, retrieve the right runbook, and avoid unsafe recommendations. This project demonstrates those evaluation habits directly.
