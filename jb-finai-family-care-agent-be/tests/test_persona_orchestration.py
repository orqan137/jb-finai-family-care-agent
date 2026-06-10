import unittest

from src.agents.family_wm import orchestrate


class PersonaOrchestrationTest(unittest.TestCase):
    def test_family_manager_gets_masked_parent_alert_and_child_privacy_block(self):
        result = orchestrate("admin_01")

        self.assertEqual(result["agent_framework"], "custom_lightweight_orchestration")
        self.assertEqual(len(result["trace"]), 16)
        self.assertIn("llm_plan", result["artifacts"])
        self.assertIn(result["artifacts"]["llm_plan"]["source"], {"gemma", "fallback"})
        self.assertIn("llm_brain", result["decision_summary"])
        self.assertIn(result["artifacts"]["parent_alert"]["llm_reasoning"]["source"], {"gemma", "fallback"})
        self.assertEqual(result["artifacts"]["parent_alert"]["policy"]["scope"], "alert_only")
        self.assertEqual(result["artifacts"]["parent_alert"]["redacted_transaction"]["amount"], "고액")
        self.assertEqual(
            result["artifacts"]["parent_alert"]["redacted_transaction"]["merchant"],
            "수취인/가맹점 비공개",
        )
        self.assertEqual(result["artifacts"]["adult_privacy"]["policy"]["scope"], "private")
        self.assertEqual(result["artifacts"]["estate_tax"]["risk_level"], "medium_high")
        self.assertIn("세액 확정 계산이 아니라", result["artifacts"]["estate_tax"]["summary"])
        self.assertEqual(result["memory_security"]["policy_scope"], "summary_only")
        self.assertEqual(result["memory_security"]["private_memory_exposed_count"], 0)
        advisor_handoffs = result["artifacts"]["advisor_handoffs"]["handoffs"]
        self.assertTrue(advisor_handoffs["parent_01"]["visible"])
        self.assertEqual(advisor_handoffs["parent_01"]["advisor"]["name"], "박지훈")
        self.assertEqual(advisor_handoffs["child_20"]["policy"]["scope"], "private")
        self.assertFalse(advisor_handoffs["child_20"]["visible"])
        self.assertTrue(advisor_handoffs["child_10"]["visible"])
        self.assertIn("상담 원문", advisor_handoffs["child_10"]["redaction"])

    def test_elder_parent_can_see_own_suspicious_transaction_detail(self):
        result = orchestrate("parent_01")
        parent_alert = result["artifacts"]["parent_alert"]

        self.assertEqual(parent_alert["policy"]["scope"], "owner")
        self.assertEqual(parent_alert["redacted_transaction"]["amount"], 2_900_000)
        self.assertEqual(parent_alert["redacted_transaction"]["merchant"], "낯선 개인 수취인")
        self.assertEqual(result["memory_security"]["policy_scope"], "owner")
        self.assertGreaterEqual(result["memory_security"]["private_memory_exposed_count"], 1)
        self.assertEqual(result["artifacts"]["advisor_handoffs"]["handoffs"]["parent_01"]["policy"]["scope"], "owner")
        self.assertTrue(result["artifacts"]["advisor_handoffs"]["handoffs"]["parent_01"]["visible"])

    def test_adult_child_owner_view_is_not_blocked_for_own_data(self):
        result = orchestrate("child_20")
        adult_privacy = result["artifacts"]["adult_privacy"]

        self.assertEqual(adult_privacy["policy"]["scope"], "owner")
        self.assertIn("본인 소비내역", adult_privacy["message"])
        child_handoff = result["artifacts"]["advisor_handoffs"]["handoffs"]["child_20"]
        self.assertEqual(child_handoff["policy"]["scope"], "owner")
        self.assertEqual(child_handoff["advisor"]["name"], "정하늘")

    def test_minor_child_gets_owner_scope_for_own_coaching(self):
        result = orchestrate("child_10")
        child_coach = result["artifacts"]["child_coach"]

        self.assertEqual(child_coach["policy"]["scope"], "owner")
        self.assertIn("편의점 지출", child_coach["message"])

    def test_all_personas_return_expected_agent_trace_shape(self):
        for requester_id in ["admin_01", "parent_01", "child_20", "child_10"]:
            with self.subTest(requester_id=requester_id):
                result = orchestrate(requester_id)
                self.assertEqual(result["trace"][0]["phase"], "plan")
                self.assertEqual(result["trace"][0]["handoff_to"], "LifeStageRouter")
                self.assertTrue(result["agent_graph"]["agents"])
                self.assertTrue(result["execution_plan"])
                self.assertIn("GemmaPlannerAgent", [item["agent"] for item in result["trace"]])
                self.assertIn("GemmaRiskReasoningAgent", [item["agent"] for item in result["trace"]])
                self.assertIn("estate_tax", result["artifacts"])
                self.assertIn("advisor_handoffs", result["artifacts"])
                self.assertNotIn("확정 세액", result["answer"]["estate_tax_readiness"])
                self.assertIn("memory_security", result["decision_summary"])
                self.assertIn("advisor_handoffs", result["decision_summary"])
                if requester_id in {"admin_01", "parent_01"}:
                    self.assertTrue(result["decision_summary"]["urgent_alerts"])
                else:
                    self.assertFalse(result["decision_summary"]["urgent_alerts"])
                    self.assertIn("동의 범위 밖", result["answer"]["guardian_alert"])


if __name__ == "__main__":
    unittest.main()
