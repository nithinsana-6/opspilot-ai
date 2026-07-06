from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone

from .models import Alert, DeployEvent, Evidence, IncidentReport, LogEvent, RootCauseHypothesis, Runbook
from .retriever import rank_runbooks


SEVERITY_POINTS = {"critical": 50, "high": 30, "medium": 15, "low": 5}
ERROR_TERMS = ("error", "exception", "failed", "timeout", "refused", "5xx", "unavailable")
DB_TERMS = ("postgres", "database", "db", "connection pool", "connection refused")
MEMORY_TERMS = ("memory", "oom", "out of memory", "heap")
DEPLOY_TERMS = ("deploy", "release", "version", "rollback", "config")


def parse_time(value: str) -> datetime:
    normalized = value.replace("Z", "+00:00")
    return datetime.fromisoformat(normalized).astimezone(timezone.utc)


def minutes_between(left: str, right: str) -> float:
    return abs((parse_time(left) - parse_time(right)).total_seconds()) / 60


def build_evidence(alerts: list[Alert], logs: list[LogEvent], deploys: list[DeployEvent]) -> list[Evidence]:
    evidence: list[Evidence] = []
    for alert in alerts:
        weight = SEVERITY_POINTS.get(alert.severity.lower(), 5)
        text = f"{alert.metric}={alert.value} breached threshold {alert.threshold}: {alert.description}"
        evidence.append(Evidence(alert.id, "alert", alert.service, alert.timestamp, text, weight))

    for log in logs:
        message = log.message.lower()
        weight = 5
        if log.level.upper() in {"ERROR", "CRITICAL"}:
            weight += 15
        if any(term in message for term in ERROR_TERMS):
            weight += 10
        evidence.append(Evidence(log.id, "log", log.service, log.timestamp, log.message, weight))

    for deploy in deploys:
        text = f"{deploy.version} by {deploy.author}: {deploy.change_summary} ({deploy.status})"
        evidence.append(Evidence(deploy.id, "deployment", deploy.service, deploy.timestamp, text, 12))
    return sorted(evidence, key=lambda item: (item.timestamp, item.weight), reverse=True)


def affected_services(alerts: list[Alert], logs: list[LogEvent]) -> list[str]:
    counts: Counter[str] = Counter()
    for alert in alerts:
        counts[alert.service] += SEVERITY_POINTS.get(alert.severity.lower(), 5)
    for log in logs:
        if log.level.upper() in {"ERROR", "CRITICAL", "WARN"}:
            counts[log.service] += 10
    return [service for service, _ in counts.most_common()]


def severity_from_score(score: int) -> str:
    if score >= 85:
        return "critical"
    if score >= 55:
        return "high"
    if score >= 30:
        return "medium"
    return "low"


def detect_hypotheses(
    alerts: list[Alert],
    logs: list[LogEvent],
    deploys: list[DeployEvent],
    evidence: list[Evidence],
) -> list[RootCauseHypothesis]:
    all_text = " ".join([item.text.lower() for item in evidence])
    evidence_by_source = defaultdict(list)
    for item in evidence:
        evidence_by_source[item.source].append(item.id)

    hypotheses: list[RootCauseHypothesis] = []
    recent_deploy_ids = []
    for deploy in deploys:
        for alert in alerts:
            if deploy.service == alert.service and minutes_between(deploy.timestamp, alert.timestamp) <= 90:
                recent_deploy_ids.append(deploy.id)

    if recent_deploy_ids and any(term in all_text for term in DEPLOY_TERMS + ERROR_TERMS):
        ids = list(dict.fromkeys(recent_deploy_ids + evidence_by_source["alert"][:2] + evidence_by_source["log"][:3]))
        hypotheses.append(
            RootCauseHypothesis(
                "Recent deployment introduced a service regression",
                0.86,
                "A deployment occurred close to the alert window and the correlated logs show errors/timeouts after the release.",
                ids,
            )
        )

    if any(term in all_text for term in DB_TERMS):
        ids = [item.id for item in evidence if any(term in item.text.lower() for term in DB_TERMS)][:5]
        hypotheses.append(
            RootCauseHypothesis(
                "Database connectivity or connection-pool saturation",
                0.78,
                "Log evidence references database connectivity, refused connections, or pool exhaustion during the incident.",
                ids,
            )
        )

    if any(term in all_text for term in MEMORY_TERMS):
        ids = [item.id for item in evidence if any(term in item.text.lower() for term in MEMORY_TERMS)][:5]
        hypotheses.append(
            RootCauseHypothesis(
                "Memory pressure causing application instability",
                0.68,
                "Telemetry references memory pressure or OOM-style behavior that can cause restarts and elevated errors.",
                ids,
            )
        )

    if not hypotheses:
        top_ids = [item.id for item in evidence[:5]]
        hypotheses.append(
            RootCauseHypothesis(
                "Unknown service degradation requiring manual investigation",
                0.42,
                "The signals indicate degradation, but the deterministic analyzer did not find a stronger known pattern.",
                top_ids,
            )
        )
    return sorted(hypotheses, key=lambda item: item.confidence, reverse=True)


def recommended_actions(hypotheses: list[RootCauseHypothesis], runbooks: list, services: list[str]) -> list[str]:
    actions = [
        f"Declare incident ownership for {', '.join(services[:3])} and confirm customer impact.",
        "Freeze non-essential deployments until the primary hypothesis is confirmed or ruled out.",
    ]
    top_title = hypotheses[0].title.lower()
    if "deployment" in top_title or "regression" in top_title:
        actions.append("Compare the latest deployment diff against failing components and prepare rollback if error rate remains elevated.")
    if "database" in top_title:
        actions.append("Check database connection pool saturation, failover status, and recent schema/configuration changes.")
    if "memory" in top_title:
        actions.append("Inspect pod restarts, memory limits, heap usage, and recent traffic or workload changes.")
    for runbook in runbooks[:1]:
        actions.extend(runbook.actions[:2])
    actions.append("Document final root cause, contributing factors, customer impact, and prevention items in the postmortem.")
    return list(dict.fromkeys(actions))


def analyze_incident(
    alerts: list[Alert],
    logs: list[LogEvent],
    deploys: list[DeployEvent],
    runbooks: list[Runbook],
    incident_id: str = "INC-2026-OPS-001",
) -> IncidentReport:
    evidence = build_evidence(alerts, logs, deploys)
    services = affected_services(alerts, logs)
    score = sum(SEVERITY_POINTS.get(alert.severity.lower(), 5) for alert in alerts)
    score += sum(8 for log in logs if log.level.upper() in {"ERROR", "CRITICAL"})
    score += 12 if deploys else 0
    severity = severity_from_score(score)
    hypotheses = detect_hypotheses(alerts, logs, deploys, evidence)

    query = " ".join([item.text for item in evidence[:12]] + [hypotheses[0].title])
    matches = rank_runbooks(query, services, runbooks)
    actions = recommended_actions(hypotheses, matches, services)
    timeline = [f"{item.timestamp} [{item.source}] {item.service}: {item.text}" for item in sorted(evidence, key=lambda e: e.timestamp)]
    confidence = round(sum(h.confidence for h in hypotheses[:2]) / min(len(hypotheses), 2), 2)
    summary = (
        f"{severity.upper()} incident affecting {', '.join(services[:3])}. "
        f"Top hypothesis: {hypotheses[0].title}. Evidence includes {len(alerts)} alerts, "
        f"{len(logs)} log events, and {len(deploys)} deployment events."
    )
    metrics = {
        "alerts": len(alerts),
        "logs": len(logs),
        "deployments": len(deploys),
        "evidence_items": len(evidence),
        "severity_score": score,
        "runbooks_ranked": len(matches),
    }
    return IncidentReport(
        incident_id=incident_id,
        severity=severity,
        confidence=confidence,
        affected_services=services,
        summary=summary,
        hypotheses=hypotheses,
        runbooks=matches,
        recommended_actions=actions,
        evidence=evidence[:12],
        timeline=timeline,
        metrics=metrics,
    )
