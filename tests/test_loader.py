import unittest

from opspilot_ai.loader import load_incident_data


class LoaderTests(unittest.TestCase):
    def test_loads_sample_incident(self):
        alerts, logs, deploys, runbooks = load_incident_data("data/sample_incident")

        self.assertEqual(len(alerts), 3)
        self.assertEqual(len(logs), 6)
        self.assertEqual(len(deploys), 2)
        self.assertEqual(len(runbooks), 3)
        self.assertEqual(alerts[0].service, "checkout-api")


if __name__ == "__main__":
    unittest.main()
