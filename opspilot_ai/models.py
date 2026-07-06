from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class Alert:
    id: str
    service: str
    severity: str
    metric: str
    value: float
    threshold: float
    timestamp: str
    description: str
    labels: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class LogEvent:
    id: str
    timestamp: str
    service: str
    level: str
    message: str
    component: str = ""
    trace_id: str = ""


@dataclass(frozen=True)
class DeployEvent:
    id: str
    timestamp: str
    service: str
    version: str
    author: str
    status: str
    change_summary: str


@dataclass(frozen=True)
class Runbook:
    id: str
    service: str
    title: str
    symptoms: list[str]
    actions: list[str]
    rollback_steps: list[str]
    owners: list[str]
    tags: list[str]


@dataclass(frozen=True)
class Evidence:
    id: str
    source: str
    service: str
    timestamp: str
    text: str
    weight: int


@dataclass(frozen=True)
class RootCauseHypothesis:
    title: str
    confidence: float
    rationale: str
    evidence_ids: list[str]


@dataclass(frozen=True)
class RunbookMatch:
    runbook_id: str
    title: str
    service: str
    score: float
    matched_terms: list[str]
    actions: list[str]
    rollback_steps: list[str]


@dataclass(frozen=True)
class IncidentReport:
    incident_id: str
    severity: str
    confidence: float
    affected_services: list[str]
    summary: str
    hypotheses: list[RootCauseHypothesis]
    runbooks: list[RunbookMatch]
    recommended_actions: list[str]
    evidence: list[Evidence]
    timeline: list[str]
    metrics: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
