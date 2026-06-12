"""페르소나 기반 가상 시나리오 5개 테스트.

사용:
    cd jb-finai-family-care-agent-be
    python scripts_run_scenarios.py            # 실제 LLM 사용 (불가 시 fallback)
    python scripts_run_scenarios.py --mock-llm # LLM planner의 subset 선택을 모의 재현

각 시나리오는 페르소나(admin_01/parent_01/child_20/child_10)와
demo_data의 이벤트(보이스피싱 의심 이체, 용돈 초과 지출)를 기반으로 한다.
"""
import sys
from unittest import mock

from src.agents.planner import LLM_PLANNER_FALLBACK
from src.core import llm_client
from src.orchestrator import orchestrate

MOCK_LLM = "--mock-llm" in sys.argv

PASS = "PASS"
FAIL = "FAIL"
results = []


def check(name, condition, detail=""):
    status = PASS if condition else FAIL
    results.append((status, name, detail))
    print(f"  [{status}] {name}" + (f" — {detail}" if detail else ""))


def header(title, requester, query):
    print(f"\n{'=' * 70}\n시나리오: {title}\n  요청자: {requester} | 질의: {query or '(없음 — 정기 점검)'}")


def preview(result):
    print(f"  · planner: {result['artifacts']['llm_plan']['source']} | controlled_by: {result['decision_summary']['execution']['controlled_by']}")
    print(f"  · 실행: {result['decision_summary']['execution']['executed_agents']}")
    if result['decision_summary']['execution']['skipped_agents']:
        print(f"  · 제외: {result['decision_summary']['execution']['skipped_agents']}")
    print(f"  · 최종 응답: {result['answer']['agent_reply'][:90]}")


# ── 시나리오 1: 40대 관리자의 정기 가족 점검 ─────────────────────────────
def scenario_1():
    header("1. 40대 관리자 정기 가족 금융 점검", "admin_01", None)
    r = orchestrate("admin_01")
    preview(r)
    ex = r["decision_summary"]["execution"]
    check("전체 7개 agent 실행 (정기 점검)", len(ex["executed_agents"]) == 7)
    check("부모 이상거래 알림은 받되 금액 마스킹(alert_only)",
          r["artifacts"]["parent_alert"]["policy"]["scope"] == "alert_only"
          and r["artifacts"]["parent_alert"]["redacted_transaction"]["amount"] == "고액")
    check("성인 자녀(child_20) 소비내역 차단", not r["artifacts"]["adult_privacy"]["policy"]["detail_allowed"])
    check("부모 private memory 응답 비노출", r["memory_security"]["private_memory_exposed_count"] == 0)
    check("최종 응답(agent_reply) 생성", bool(r["answer"]["agent_reply"]))
    check("긴급 알림에 부모 위험 포함", any(a["subject_id"] == "parent_01" for a in r["decision_summary"]["urgent_alerts"]))


# ── 시나리오 2: 관리자의 표적 질의 → planner가 실행 agent 선택 ───────────
def scenario_2():
    header("2. 표적 질의 — 부모님 이상거래만 확인", "admin_01", "부모님 계좌 이상거래만 확인해줘")
    if MOCK_LLM:
        fake_plan = {**LLM_PLANNER_FALLBACK,
                     "priority_agents": ["ParentSafetyAgent", "BankAdvisorHandoffAgent"]}

        def selective(task, context, fallback, **kw):
            if "Plan this family financial care agent run" in task:
                return fake_plan, "llm"
            return fallback, "fallback"

        with mock.patch.object(llm_client, "call_llm_json", side_effect=selective), \
             mock.patch.object(llm_client, "call_llm", side_effect=lambda t, p, fb, **kw: (fb, "fallback")):
            r = orchestrate("admin_01", query="부모님 계좌 이상거래만 확인해줘")
    else:
        r = orchestrate("admin_01", query="부모님 계좌 이상거래만 확인해줘")
    preview(r)
    ex = r["decision_summary"]["execution"]
    if ex["controlled_by"] == "LLMPlannerAgent":
        check("planner가 질의 관련 agent만 선택", "ParentSafetyAgent" in ex["executed_agents"] and len(ex["skipped_agents"]) >= 1)
        check("제외 agent의 카드에 제외 안내", any("제외해 실행하지" in v for v in r["answer"].values()))
    else:
        check("LLM 불가 시 fallback 전체 실행으로 안전 동작", len(ex["executed_agents"]) == 7,
              "LLM 연결 환경에서 다시 실행하면 subset 선택을 확인할 수 있음")
    check("고정 gate(ConsentPrivacyGate) 항상 실행", any(t["agent"] == "ConsentPrivacyGate" for t in r["trace"]))
    check("trace에 실행/제외 결정 기록", any(t["action"] == "execute_llm_selected_agents" for t in r["trace"]))


# ── 시나리오 3: 고령 부모 본인이 자기 이상거래 확인 ──────────────────────
def scenario_3():
    header("3. 고령 부모 본인의 의심 이체 확인", "parent_01", "내 계좌에 이상한 이체가 있었는지 알려줘")
    r = orchestrate("parent_01", query="내 계좌에 이상한 이체가 있었는지 알려줘")
    preview(r)
    pa = r["artifacts"].get("parent_alert")
    check("본인은 owner scope", pa is not None and pa["policy"]["scope"] == "owner")
    check("본인에게는 정확한 금액 공개 (2,900,000원)", pa is not None and pa["redacted_transaction"]["amount"] == 2_900_000)
    check("본인에게는 수취인 정보 공개", pa is not None and pa["redacted_transaction"]["merchant"] == "낯선 개인 수취인")
    check("본인 private memory는 본인에게 노출 가능", r["memory_security"]["private_memory_exposed_count"] >= 1)
    check("전담 은행원(박지훈) handoff 연결",
          r["artifacts"].get("advisor_handoffs") is None
          or r["artifacts"]["advisor_handoffs"]["handoffs"]["parent_01"]["visible"])


# ── 시나리오 4: 성인 자녀 사생활 — 관리자 차단 vs 본인 허용 ──────────────
def scenario_4():
    header("4. 성인 자녀(child_20) 소비내역 사생활 보호", "admin_01 vs child_20", "20대 자녀 소비내역 보여줘")
    r_admin = orchestrate("admin_01", query="20대 자녀 소비내역 보여줘")
    r_child = orchestrate("child_20")
    print("  [admin_01 요청]")
    preview(r_admin)
    check("관리자에게는 자녀 상세 소비 차단", not r_admin["artifacts"]["adult_privacy"]["policy"]["detail_allowed"])
    check("차단 시 동의 요청 안내 제공", "동의" in r_admin["artifacts"]["adult_privacy"]["message"])
    check("자녀 상담 이력도 관리자에게 비공개",
          r_admin["artifacts"].get("advisor_handoffs") is None
          or not r_admin["artifacts"]["advisor_handoffs"]["handoffs"]["child_20"]["visible"])
    check("본인(child_20)은 owner로 접근 가능", r_child["artifacts"]["adult_privacy"]["policy"]["scope"] == "owner")


# ── 시나리오 5: 10대 자녀 용돈 코칭 ──────────────────────────────────────
def scenario_5():
    header("5. 10대 자녀(child_10) 용돈 코칭", "child_10", "이번 주 용돈 잘 쓴 건지 알려줘")
    r = orchestrate("child_10", query="이번 주 용돈 잘 쓴 건지 알려줘")
    preview(r)
    cc = r["artifacts"].get("child_coach")
    check("본인은 owner scope로 코칭 수신", cc is not None and cc["policy"]["scope"] == "owner")
    check("편의점 지출 이벤트 기반 코칭 메시지", cc is not None and "편의점 지출" in cc["message"])
    check("코칭은 금액 비난이 아닌 교육 미션형", cc is not None and ("미션" in cc["message"] or "목표" in cc["message"]))
    check("미성년 위험 콘텐츠 없음 — 부모 이상거래 상세는 비공개",
          r["artifacts"].get("parent_alert") is None
          or r["artifacts"]["parent_alert"]["policy"]["scope"] in {"alert_only", "private", "emergency_only"}
          or "동의 범위 밖" in r["answer"]["guardian_alert"])


if __name__ == "__main__":
    mode = "mock-LLM(planner subset 재현)" if MOCK_LLM else "실 LLM(불가 시 fallback)"
    print(f"페르소나 시나리오 테스트 — 모드: {mode}")
    scenario_1()
    scenario_2()
    scenario_3()
    scenario_4()
    scenario_5()

    fails = [r for r in results if r[0] == FAIL]
    print(f"\n{'=' * 70}\n총 {len(results)}개 체크 중 PASS {len(results) - len(fails)} / FAIL {len(fails)}")
    for status, name, detail in fails:
        print(f"  [FAIL] {name} {detail}")
    sys.exit(1 if fails else 0)
