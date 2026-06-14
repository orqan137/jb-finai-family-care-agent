import unittest
from unittest import mock

from src.agents.planner import LLM_PLANNER_FALLBACK
from src.orchestrator import orchestrate
from src.agents.registry import RUNNABLE_AGENTS


class PersonaOrchestrationTest(unittest.TestCase):
    def setUp(self):
        self.llm_json = mock.patch(
            "src.core.llm_client.call_llm_json",
            side_effect=lambda task, context, fallback, **kw: (
                ({**fallback, "priority_agents": list(LLM_PLANNER_FALLBACK["priority_agents"])}, "fallback")
                if "Plan this family financial care agent run" in task
                else (fallback, "fallback")
            ),
        )
        self.llm_text = mock.patch(
            "src.core.llm_client.call_llm",
            side_effect=lambda task, prompt, fallback, **kw: (fallback, "fallback"),
        )
        self.llm_json.start()
        self.llm_text.start()

    def tearDown(self):
        self.llm_text.stop()
        self.llm_json.stop()

    def test_family_manager_gets_masked_parent_alert_and_child_privacy_block(self):
        result = orchestrate("admin_01")

        self.assertEqual(result["agent_framework"], "custom_lightweight_orchestration")
        self.assertGreaterEqual(len(result["trace"]), 16)
        self.assertIn("llm_plan", result["artifacts"])
        self.assertIn("execution", result["decision_summary"])
        self.assertIn("FamilyOrchestrator", [item["agent"] for item in result["trace"]])
        self.assertIn(result["artifacts"]["llm_plan"]["source"], {"llm", "fallback"})
        self.assertIn("llm_brain", result["decision_summary"])
        self.assertIn(result["artifacts"]["parent_alert"]["llm_reasoning"]["source"], {"llm", "fallback"})
        self.assertEqual(result["artifacts"]["parent_alert"]["policy"]["scope"], "alert_only")
        self.assertEqual(result["artifacts"]["parent_alert"]["redacted_transaction"]["amount"], "고액")
        self.assertEqual(
            result["artifacts"]["parent_alert"]["redacted_transaction"]["merchant"],
            "수취인/가맹점 비공개",
        )
        self.assertEqual(result["artifacts"]["adult_privacy"]["policy"]["scope"], "private")
        self.assertEqual(result["artifacts"]["young_adult_lifecycle"]["policy"]["scope"], "private")
        self.assertFalse(result["artifacts"]["young_adult_lifecycle"]["visible"])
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
        young_adult = result["artifacts"]["young_adult_lifecycle"]
        self.assertEqual(young_adult["policy"]["scope"], "owner")
        self.assertGreater(young_adult["rent"], 0)
        self.assertGreater(young_adult["military_savings"], 0)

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
                self.assertTrue(result["answer"]["agent_reply"])
                self.assertIn("LLMPlannerAgent", [item["agent"] for item in result["trace"]])
                self.assertIn("LLMRiskReasoningAgent", [item["agent"] for item in result["trace"]])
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

    def test_planner_priority_agents_drive_execution(self):
        result = orchestrate("admin_01", query="부모님 계좌 이상거래만 확인해줘")

        execution = result["decision_summary"]["execution"]
        self.assertEqual(result["query"], "부모님 계좌 이상거래만 확인해줘")
        # 실행 목록은 planner 산출물과 동일해야 한다 (LLM 불가 시 fallback 전체 실행)
        if result["artifacts"]["llm_plan"]["source"] == "llm":
            self.assertEqual(execution["executed_agents"], result["artifacts"]["llm_plan"]["priority_agents"])
            self.assertEqual(execution["controlled_by"], "LLMPlannerAgent")
        else:
            self.assertEqual(len(execution["executed_agents"]), len(RUNNABLE_AGENTS))
            self.assertEqual(execution["controlled_by"], "fallback_full_run")
        # 제외된 agent는 trace에 기록되고 answer에는 제외 안내가 들어간다
        skip_traces = [item for item in result["trace"] if item["action"] == "skip_agent_by_llm_plan"]
        self.assertEqual(len(skip_traces), len(execution["skipped_agents"]))
        # 가드는 planner가 생략할 수 없다
        trace_agents = [item["agent"] for item in result["trace"]]
        self.assertIn("ConsentPrivacyGate", trace_agents)
        self.assertIn("MemorySecurityGate", trace_agents)
        self.assertIn("ReflectionAgent", trace_agents)

    def test_responder_composes_final_reply(self):
        result = orchestrate("admin_01", query="부모님 건강과 보험 공백이 걱정돼")

        self.assertTrue(result["answer"]["agent_reply"])
        self.assertIn(result["artifacts"]["responder"]["source"], {"llm", "fallback"})
        self.assertEqual(result["decision_summary"]["llm_brain"]["responder_source"], result["artifacts"]["responder"]["source"])
        trace_agents = [item["agent"] for item in result["trace"]]
        self.assertIn("LLMResponderAgent", trace_agents)
        # responder는 reflection보다 먼저 와야 한다
        self.assertLess(trace_agents.index("LLMResponderAgent"), trace_agents.index("ReflectionAgent"))

    def test_skipped_agent_answer_is_marked(self):
        from src.agents.planner import LLM_PLANNER_FALLBACK
        from src.orchestrator import select_execution_agents

        plan = {**LLM_PLANNER_FALLBACK, "priority_agents": ["ParentSafetyAgent"], "source": "llm"}
        executed, skipped = select_execution_agents(plan, "부모님 이상거래 확인")
        self.assertEqual(executed, ["ParentSafetyAgent", "BankAdvisorHandoffAgent"])
        self.assertEqual(len(skipped), 6)
        self.assertNotIn("ParentSafetyAgent", skipped)

    def test_llm_selected_subset_simulation(self):
        from unittest import mock

        from src.agents.planner import LLM_PLANNER_FALLBACK
        from src.core import llm_client
        from src import orchestrator

        fake_plan = {**LLM_PLANNER_FALLBACK, "priority_agents": ["ParentSafetyAgent", "BankAdvisorHandoffAgent"]}

        def selective(task, context, fallback, **kw):
            if "Plan this family financial care agent run" in task:
                return fake_plan, "llm"
            return fallback, "fallback"

        with mock.patch.object(llm_client, "call_llm_json", side_effect=selective), mock.patch.object(
            llm_client, "call_llm", side_effect=lambda t, p, fb, **kw: (fb, "fallback")
        ):
            result = orchestrator.orchestrate("admin_01", query="부모님 계좌 이상거래만 확인해줘")

        execution = result["decision_summary"]["execution"]
        self.assertEqual(execution["controlled_by"], "LLMPlannerAgent")
        self.assertEqual(execution["executed_agents"], ["ParentSafetyAgent", "BankAdvisorHandoffAgent"])
        self.assertEqual(len(execution["skipped_agents"]), 6)
        self.assertIn("제외해 실행하지", result["answer"]["family_wm_overview"])
        self.assertTrue(result["answer"]["agent_reply"])


if __name__ == "__main__":
    unittest.main()
