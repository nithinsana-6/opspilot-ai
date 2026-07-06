import unittest

from opspilot_ai.loader import load_incident_data
from opspilot_ai.triage import analyze_incident


class TriageTests(unittest.TestCase):
    def test_sample_incident_detects_deploy_regression(self):
        alerts, logs, deploys, runbooks = load_incident_data("data/sample_incident")
        report = analyze_incident(alerts, logs, deploys, runbooks)

        self.assertEqual(report.severity, "critical")
        self.assertIn("checkout-api", report.affected_services)
        self.assertIn("deployment", report.hypotheses[0].title.lower())
        self.assertEqual(report.runbooks[0].runbook_id, "rb-checkout-rollback")
        self.assertGreaterEqual(report.metrics["evidence_items"], 10)

    def test_report_actions_include_postmortem(self):
        alerts, logs, deploys, runbooks = load_incident_data("data/sample_incident")
        report = analyze_incident(alerts, logs, deploys, runbooks)

        joined = " ".join(report.recommended_actions).lower()
        self.assertIn("postmortem", joined)
        self.assertIn("rollback", joined)


if __name__ == "__main__":
    unittest.main()
