import tempfile
import unittest
from pathlib import Path
from unittest import mock

from src.memory import playbook, skills


SAMPLE_PLAYBOOK = {
    "signature": "transfer|new_recipient|sms_link_origin|high_amount|mobile",
    "risk_features": ["이체 거래", "고액", "신규 수취인", "문자/링크 유입"],
    "recommended_actions": ["본인 확인 및 이체 중단 확인", "전담 은행원 상담 연결"],
    "occurrence_count": 3,
}


class SkillMemoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_below_threshold_not_promoted(self):
        low = {**SAMPLE_PLAYBOOK, "occurrence_count": 2}
        self.assertIsNone(skills.maybe_promote_playbook(low, path=self.path))

    def test_promotion_creates_skill_md_with_frontmatter(self):
        result = skills.maybe_promote_playbook(SAMPLE_PLAYBOOK, path=self.path)
        self.assertEqual(result["status"], "promoted")
        text = Path(result["path"]).read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---"))
        self.assertIn("name: transfer-new-recipient", text)
        self.assertIn("tags: [fraud-pattern", text)
        self.assertIn("## 절차", text)
        # 민감정보 없음
        self.assertNotIn("2900000", text.replace(",", ""))
        self.assertNotIn("낯선 개인 수취인", text)
        # 재승격 시도 → already_promoted
        again = skills.maybe_promote_playbook(SAMPLE_PLAYBOOK, path=self.path)
        self.assertEqual(again["status"], "already_promoted")

    def test_load_skills_parses_frontmatter(self):
        skills.maybe_promote_playbook(SAMPLE_PLAYBOOK, path=self.path)
        loaded = skills.load_skills(path=self.path)
        self.assertEqual(len(loaded), 1)
        self.assertIn("transfer-new-recipient", loaded[0]["name"])
        self.assertIn("대응 절차", loaded[0]["description"])

    def test_memory_md_dedup(self):
        first = skills.append_memory_md("의심 이체는 금액을 숨기고 알린다", path=self.path)
        self.assertEqual(first["status"], "appended")
        dup = skills.append_memory_md("의심 이체는 금액을 숨기고 알린다", path=self.path)
        self.assertEqual(dup["status"], "duplicate_skipped")
        text = (self.path / "MEMORY.md").read_text(encoding="utf-8")
        self.assertEqual(text.count("의심 이체는 금액을 숨기고 알린다"), 1)


class SkillPromotionIntegrationTest(unittest.TestCase):
    """orchestrate 3회 반복 → 패턴이 SKILL.md로 자동 승격되고 planner에 주입된다."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.pb_patch = mock.patch.object(playbook.config, "PLAYBOOK_PATH", base / "playbooks.json")
        self.kn_patch = mock.patch.object(skills.config, "KNOWLEDGE_DIR", base / "knowledge")
        self.pb_patch.start()
        self.kn_patch.start()

    def tearDown(self):
        self.pb_patch.stop()
        self.kn_patch.stop()
        self.tmp.cleanup()

    def test_three_runs_promote_skill_and_inject_to_planner(self):
        from src.orchestrator import orchestrate
        from src.core import llm_client

        with mock.patch.object(llm_client, "call_llm_json", side_effect=lambda t, c, fb, **kw: (fb, "fallback")), mock.patch.object(
            llm_client, "call_llm", side_effect=lambda t, p, fb, **kw: (fb, "fallback")
        ):
            for _ in range(2):
                result = orchestrate("admin_01")
                self.assertIsNone(result["artifacts"]["parent_alert"]["playbook"].get("skill_promotion"))

            third = orchestrate("admin_01")
            fourth = orchestrate("admin_01")

        self.assertEqual(third["artifacts"]["parent_alert"]["playbook"]["skill_promotion"], "promoted")
        self.assertTrue(any(t["action"] == "promote_pattern_to_skill_md" for t in third["trace"]))
        planner_trace = next(t for t in fourth["trace"] if t["agent"] == "LLMPlannerAgent")
        self.assertTrue(planner_trace["observation"]["known_skills"])
        self.assertEqual(fourth["artifacts"]["parent_alert"]["playbook"]["skill_promotion"], "already_promoted")


if __name__ == "__main__":
    unittest.main()
