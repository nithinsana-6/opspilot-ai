from __future__ import annotations

import argparse
from pathlib import Path

from .loader import load_incident_data
from .renderer import render_json, render_markdown
from .triage import analyze_incident


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="OpsPilot AI incident triage assistant")
    subparsers = parser.add_subparsers(dest="command", required=True)
    analyze = subparsers.add_parser("analyze", help="Analyze an incident data directory")
    analyze.add_argument("data_dir", help="Directory containing alerts.json, logs.jsonl, deployments.json, and runbooks.json")
    analyze.add_argument("--format", choices=["markdown", "json"], default="markdown")
    analyze.add_argument("--out", help="Optional output file path")
    analyze.add_argument("--incident-id", default="INC-2026-OPS-001")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.command == "analyze":
        alerts, logs, deploys, runbooks = load_incident_data(args.data_dir)
        report = analyze_incident(alerts, logs, deploys, runbooks, incident_id=args.incident_id)
        output = render_json(report) if args.format == "json" else render_markdown(report)
        if args.out:
            Path(args.out).write_text(output, encoding="utf-8")
        else:
            print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
