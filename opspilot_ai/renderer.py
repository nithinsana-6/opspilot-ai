from __future__ import annotations

import json

from .models import IncidentReport


def render_json(report: IncidentReport) -> str:
    return json.dumps(report.to_dict(), indent=2)


def render_markdown(report: IncidentReport) -> str:
    lines = [
        f"# Incident Triage Report: {report.incident_id}",
        "",
        f"**Severity:** {report.severity.upper()}",
        f"**Confidence:** {report.confidence:.2f}",
        f"**Affected services:** {', '.join(report.affected_services)}",
        "",
        "## Executive Summary",
        report.summary,
        "",
        "## Root-Cause Hypotheses",
    ]
    for index, hypothesis in enumerate(report.hypotheses, start=1):
        evidence = ", ".join(hypothesis.evidence_ids) or "none"
        lines.extend(
            [
                f"{index}. **{hypothesis.title}** ({hypothesis.confidence:.2f})",
                f"   - Rationale: {hypothesis.rationale}",
                f"   - Evidence: {evidence}",
            ]
        )

    lines.extend(["", "## Recommended Actions"])
    for action in report.recommended_actions:
        lines.append(f"- {action}")

    lines.extend(["", "## Relevant Runbooks"])
    for runbook in report.runbooks:
        lines.append(f"- **{runbook.title}** ({runbook.service}, score={runbook.score})")
        if runbook.matched_terms:
            lines.append(f"  - Matched terms: {', '.join(runbook.matched_terms)}")

    lines.extend(["", "## Evidence"])
    for item in report.evidence:
        lines.append(f"- `{item.id}` [{item.source}] {item.timestamp} {item.service}: {item.text}")

    lines.extend(["", "## Metrics"])
    for key, value in report.metrics.items():
        lines.append(f"- {key}: {value}")

    return "\n".join(lines) + "\n"
