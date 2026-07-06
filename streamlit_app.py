import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from opspilot_ai.loader import load_incident_data
from opspilot_ai.renderer import render_json, render_markdown
from opspilot_ai.triage import analyze_incident


st.set_page_config(page_title="OpsPilot AI", layout="wide")

st.title("OpsPilot AI")
st.caption("AI-assisted incident triage and runbook retrieval for DevOps/SRE workflows.")

with st.sidebar:
    st.header("Incident Data")
    data_dir = st.text_input("Data directory", "data/sample_incident")
    output_format = st.radio("Report format", ["markdown", "json"], horizontal=True)
    run = st.button("Run Triage", type="primary")

if run or "report" not in st.session_state:
    alerts, logs, deploys, runbooks = load_incident_data(ROOT / data_dir)
    st.session_state.report = analyze_incident(alerts, logs, deploys, runbooks)

report = st.session_state.report

metric_cols = st.columns(5)
metric_cols[0].metric("Severity", report.severity.upper())
metric_cols[1].metric("Confidence", f"{report.confidence:.2f}")
metric_cols[2].metric("Alerts", report.metrics["alerts"])
metric_cols[3].metric("Logs", report.metrics["logs"])
metric_cols[4].metric("Runbooks", report.metrics["runbooks_ranked"])

left, right = st.columns([1.05, 0.95])

with left:
    st.subheader("Executive Summary")
    st.write(report.summary)

    st.subheader("Root-Cause Hypotheses")
    for hypothesis in report.hypotheses:
        with st.expander(f"{hypothesis.title} ({hypothesis.confidence:.2f})", expanded=True):
            st.write(hypothesis.rationale)
            st.code(", ".join(hypothesis.evidence_ids) or "no evidence ids")

    st.subheader("Recommended Actions")
    for action in report.recommended_actions:
        st.write(f"- {action}")

with right:
    st.subheader("Relevant Runbooks")
    for runbook in report.runbooks:
        with st.expander(f"{runbook.title} - score {runbook.score}", expanded=True):
            st.write(f"Service: `{runbook.service}`")
            st.write("Matched terms: " + ", ".join(runbook.matched_terms))
            st.write("Actions")
            for action in runbook.actions:
                st.write(f"- {action}")
            st.write("Rollback")
            for step in runbook.rollback_steps:
                st.write(f"- {step}")

    st.subheader("Evidence")
    for item in report.evidence:
        st.write(f"**{item.id}** `{item.source}` `{item.service}`")
        st.caption(f"{item.timestamp} - weight {item.weight}")
        st.write(item.text)

st.subheader("Exported Report")
if output_format == "json":
    st.code(render_json(report), language="json")
else:
    st.code(render_markdown(report), language="markdown")
