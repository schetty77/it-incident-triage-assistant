import unittest

from triage_engine import triage


class TriageEngineTests(unittest.TestCase):
    def test_vpn_incident_routes_to_remote_access(self):
        result = triage("My VPN authentication fails and I cannot access the shared drive from home.")
        self.assertEqual(result.category.name, "VPN / remote access")
        self.assertEqual(result.category.team, "Remote Access Support")
        self.assertIn(result.priority, {"P1 — Critical", "P2 — High"})

    def test_security_incident_is_critical(self):
        result = triage("I clicked a suspicious phishing link and entered my work password.")
        self.assertEqual(result.category.name, "Security concern")
        self.assertEqual(result.priority, "P1 — Critical")
        self.assertIsNotNone(result.safety_note)

    def test_team_impact_elevates_priority(self):
        result = triage("The office Wi-Fi is unavailable.", impact="A team")
        self.assertEqual(result.category.name, "Wi-Fi access")
        self.assertEqual(result.priority, "P2 — High")

    def test_unknown_problem_has_safe_fallback(self):
        result = triage("The application behaves strangely after a recent update.")
        self.assertEqual(result.category.name, "General IT request")
        self.assertEqual(result.category.team, "IT Service Desk")


if __name__ == "__main__":
    unittest.main()
