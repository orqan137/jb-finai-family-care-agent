import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from src.memory import playbook


SAMPLE_TX = {
    "id": "tx_001",
    "owner_id": "parent_01",
    "amount": 2_900_000,
    "category": "transfer",
    "channel": "mobile",
    "is_new_recipient": True,
    "memo": "문자 링크 안내 후 이체",
    "merchant": "낯선 개인 수취인",
}


class PlaybookMemoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "playbooks.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_signature_is_deidentified(self):
        signature = playbook.pattern_signature(SAMPLE_TX)
        self.assertNotIn("2900000", signature.replace(",", ""))
        self.assertNotIn("낯선", signature)
        self.assertIn("transfer", signature)
        self.assertIn("new_recipient", signature)
        self.assertIn("sms_link_origin", signature)
        self.assertIn("high_amount", signature)

    def test_record_then_boost_on_recurrence(self):
        # 첫 관찰: 플레이북 생성, 부스트 없음
        boost, note, entry = playbook.pattern_boost(SAMPLE_TX, path=self.path)
        self.assertEqual(boost, 0.0)
        first = playbook.record_fraud_pattern(SAMPLE_TX, ["이체 거래", "고액"], 0.9, "이체 중단 확인", path=self.path)
        self.assertEqual(first["update_status"], "created")
        self.assertEqual(first["occurrence_count"], 1)

        # 재발: 부스트 발생 + 누적 강화
        boost, note, entry = playbook.pattern_boost(SAMPLE_TX, path=self.path)
        self.assertGreater(boost, 0.0)
        self.assertIn("재발", note)
        second = playbook.record_fraud_pattern(SAMPLE_TX, ["이체 거래"], 0.95, None, path=self.path)
        self.assertEqual(second["update_status"], "reinforced")
        self.assertEqual(second["occurrence_count"], 2)

    def test_boost_is_capped(self):
        for _ in range(10):
            playbook.record_fraud_pattern(SAMPLE_TX, ["이체 거래"], 0.9, None, path=self.path)
        boost, _, _ = playbook.pattern_boost(SAMPLE_TX, path=self.path)
        self.assertLessEqual(boost, 0.15)

    def test_stored_playbook_has_no_sensitive_fields(self):
        playbook.record_fraud_pattern(SAMPLE_TX, ["이체 거래", "고액"], 0.9, "이체 중단 확인", path=self.path)
        raw = json.dumps(json.loads(self.path.read_text(encoding="utf-8")), ensure_ascii=False)
        self.assertNotIn("2900000", raw.replace(",", ""))
        self.assertNotIn("낯선 개인 수취인", raw)
        self.assertNotIn("문자 링크 안내 후 이체", raw)

    def test_relevant_playbooks_ranked_by_occurrence(self):
        other_tx = {**SAMPLE_TX, "amount": 50_000, "is_new_recipient": False, "memo": ""}
        playbook.record_fraud_pattern(other_tx, ["이체 거래"], 0.3, None, path=self.path)
        for _ in range(3):
            playbook.record_fraud_pattern(SAMPLE_TX, ["이체 거래"], 0.9, None, path=self.path)
        top = playbook.relevant_playbooks(path=self.path)
        self.assertEqual(top[0]["occurrence_count"], 3)
        self.assertNotIn("max_observed_risk_score", top[0])  # planner에는 요약만


class PlaybookOrchestrationTest(unittest.TestCase):
    """orchestrate 통합: 첫 실행 학습 → 두 번째 실행에서 위험 가중 + planner 주입."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "playbooks.json"
        self.patcher = mock.patch.object(playbook.config, "PLAYBOOK_PATH", self.path)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.tmp.cleanup()

    def test_second_run_gets_pattern_boost_and_planner_context(self):
        from src.orchestrator import orchestrate
        from src.core import llm_client

        with mock.patch.object(llm_client, "call_llm_json", side_effect=lambda t, c, fb, **kw: (fb, "fallback")), mock.patch.object(
            llm_client, "call_llm", side_effect=lambda t, p, fb, **kw: (fb, "fallback")
        ):
            first = orchestrate("admin_01")
            second = orchestrate("admin_01")

        pb1 = first["artifacts"]["parent_alert"]["playbook"]
        pb2 = second["artifacts"]["parent_alert"]["playbook"]
        self.assertEqual(pb1["update_status"], "created")
        self.assertIn("플레이북에 새로 등록", first["answer"]["pattern_learning"])
        self.assertEqual(pb2["update_status"], "reinforced")
        self.assertEqual(pb2["occurrence_count"], 2)
        # 재발 가중치가 위험 사유에 추가되고 점수가 상승(상한 1.0)
        self.assertTrue(any("재발" in reason for reason in second["artifacts"]["parent_alert"]["risk_reasons"]))
        self.assertGreaterEqual(second["artifacts"]["parent_alert"]["risk_score"],
                                first["artifacts"]["parent_alert"]["risk_score"])
        # planner 컨텍스트에 학습된 플레이북 주입
        planner_trace = next(t for t in second["trace"] if t["agent"] == "LLMPlannerAgent")
        self.assertTrue(planner_trace["observation"]["known_playbooks"])
        # 학습 trace 기록
        self.assertTrue(any(t["agent"] == "PlaybookMemoryDistillation" and t["phase"] == "learn" for t in second["trace"]))


if __name__ == "__main__":
    unittest.main()
