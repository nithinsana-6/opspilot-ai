import unittest

from opspilot_ai.loader import load_incident_data
from opspilot_ai.retriever import rank_runbooks


class RetrieverTests(unittest.TestCase):
    def test_checkout_deployment_runbook_ranks_first(self):
        _, _, _, runbooks = load_incident_data("data/sample_incident")
        query = "checkout-api 5xx timeout deployment rollback payment client"
        matches = rank_runbooks(query, ["checkout-api"], runbooks)

        self.assertGreaterEqual(len(matches), 1)
        self.assertEqual(matches[0].runbook_id, "rb-checkout-rollback")
        self.assertIn("timeout", matches[0].matched_terms)


if __name__ == "__main__":
    unittest.main()
