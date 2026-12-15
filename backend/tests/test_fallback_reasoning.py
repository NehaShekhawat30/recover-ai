import unittest

from fallback_reasoning import fallback_decide, fallback_diagnose


class FallbackDiagnosisTests(unittest.TestCase):
    def test_insufficient_funds_maps_to_high_recovery_probability(self):
        result = fallback_diagnose("Insufficient balance", "insufficient_funds")
        self.assertEqual(result["root_cause"], "insufficient_funds")
        self.assertEqual(result["por_score"], 85)
        self.assertEqual(result["decision_source"], "fallback_heuristic")

    def test_expired_card_is_classified(self):
        result = fallback_diagnose("Card expired", "")
        self.assertEqual(result["root_cause"], "expired_card")
        self.assertEqual(result["por_score"], 40)

    def test_blocked_card_is_classified(self):
        result = fallback_diagnose("Card blocked by issuer", "")
        self.assertEqual(result["root_cause"], "blocked_card")
        self.assertEqual(result["por_score"], 10)

    def test_risk_flag_is_classified(self):
        result = fallback_diagnose("Suspected fraud risk", "")
        self.assertEqual(result["root_cause"], "risk_flag")
        self.assertEqual(result["por_score"], 0)

    def test_network_failure_is_classified_as_bank_decline(self):
        result = fallback_diagnose("Network error", "")
        self.assertEqual(result["root_cause"], "bank_decline")
        self.assertEqual(result["por_score"], 75)

    def test_empty_input_uses_safe_other_category(self):
        result = fallback_diagnose("", "")
        self.assertEqual(result["root_cause"], "other")
        self.assertEqual(result["por_score"], 50)


class FallbackDecisionTests(unittest.TestCase):
    def test_basic_plan_insufficient_funds_uses_smart_retry(self):
        result = fallback_decide("insufficient_funds", "", "Basic", 500)
        self.assertEqual(result["action"], "smart_retry")
        self.assertIsNotNone(result["retry_time"])

    def test_pro_plan_insufficient_funds_offers_plan_change(self):
        result = fallback_decide("insufficient_funds", "", "Pro", 1500)
        self.assertEqual(result["action"], "offer_plan_change")
        self.assertIn("downgrade", result["message_copy"])

    def test_b2b_soft_decline_drafts_finance_email(self):
        result = fallback_decide("bank_decline", "", "Business", 2000, "B2B")
        self.assertEqual(result["action"], "draft_finance_email")
        self.assertIn("Finance Team", result["message_copy"])

    def test_b2b_risk_flag_escalates_to_account_manager(self):
        result = fallback_decide("risk_flag", "", "Business", 2000, "B2B")
        self.assertEqual(result["action"], "escalate_to_am")


if __name__ == "__main__":
    unittest.main()
