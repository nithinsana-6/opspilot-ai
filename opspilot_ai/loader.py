from __future__ import annotations

import json
from pathlib import Path

from .models import Alert, DeployEvent, LogEvent, Runbook


def read_json(path: Path) -> object:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def read_jsonl(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def load_incident_data(base_dir: str | Path) -> tuple[list[Alert], list[LogEvent], list[DeployEvent], list[Runbook]]:
    base = Path(base_dir)
    alerts = [Alert(**item) for item in read_json(base / "alerts.json")]
    logs = [LogEvent(**item) for item in read_jsonl(base / "logs.jsonl")]
    deploys = [DeployEvent(**item) for item in read_json(base / "deployments.json")]
    runbooks = [Runbook(**item) for item in read_json(base / "runbooks.json")]
    return alerts, logs, deploys, runbooks
