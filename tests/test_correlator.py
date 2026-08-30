import json
import unittest
from pathlib import Path

from revenuesre.correlator import analyze


ROOT = Path(__file__).parents[1]


class CorrelatorTests(unittest.TestCase):
    def setUp(self):
        self.incident = json.loads((ROOT / "examples/kubernetes-checkout-incident/438-alerts.json").read_text())

    def test_compresses_438_alerts(self):
        self.assertEqual(analyze(self.incident)["incident_compression"]["raw_alerts"], 438)

    def test_release_is_primary_hypothesis(self):
        first = analyze(self.incident)["hypotheses"][0]
        self.assertIn("retry-amplification", first["cause"])

    def test_detects_dns_and_database_amplifiers(self):
        causes = " ".join(item["cause"] for item in analyze(self.incident)["hypotheses"])
        self.assertIn("DNS", causes)
        self.assertIn("database", causes)

    def test_checkout_slo_breached(self):
        transactions = {item["name"]: item for item in analyze(self.incident)["affected_transactions"]}
        self.assertEqual(transactions["checkout-payment"]["status"], "breached")

    def test_telemetry_degradation_visible(self):
        self.assertFalse(analyze(self.incident)["telemetry_health"]["healthy"])

    def test_economics_are_explicit(self):
        economics = analyze(self.incident)["economics"]
        self.assertEqual(economics["modeled_exposure_reduction_per_incident_usd"], 58333.33)
        self.assertEqual(economics["monthly_oncall_toil_exposure_usd"], 16000)

    def test_never_auto_executes(self):
        self.assertFalse(analyze(self.incident)["remediation"]["auto_execute"])

    def test_receipt_is_deterministic(self):
        self.assertEqual(analyze(self.incident)["receipt_sha256"], analyze(self.incident)["receipt_sha256"])


if __name__ == "__main__":
    unittest.main()
