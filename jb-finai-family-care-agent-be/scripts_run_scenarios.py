"""페르소나 기반 예상 시나리오 10개 테스트.

사용:
    cd jb-finai-family-care-agent-be
    python scripts_run_scenarios.py                         # 실제 LLM 사용 + JSON trace 저장
    python scripts_run_scenarios.py --mock-llm              # deterministic LLM mock + JSON trace 저장
    python scripts_run_scenarios.py --json-dir runtime/demo # JSON 저장 위치 지정
    python scripts_run_scenarios.py --no-json               # 콘솔 검증만 실행

각 시나리오는 demo_data.json의 네 페르소나와 실제 합성 이벤트를 기준으로 한다.
"""
import argparse
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from unittest import mock

from src.agents.registry import RUNNABLE_AGENTS
from src.core import llm_client
from src.memory import playbook, skills
from src.orchestrator import orchestrate


def parse_args():
    parser = argparse.ArgumentParser(description="Run persona scenario checks and export JSON traces.")
    parser.add_argument("--mock-llm", action="store_true", help="Use deterministic LLM mock responses.")
    parser.add_argument(
        "--json-dir",
        default="runtime/scenario_runs/latest",
        help="Directory for per-scenario JSON evidence files.",
    )
    parser.add_argument("--no-json", action="store_true", help="Do not write JSON files.")
    return parser.parse_args()


ARGS = parse_args()
MOCK_LLM = ARGS.mock_llm
PASS = "PASS"
FAIL = "FAIL"
results = []


def check(name, condition, detail=""):
    status = PASS if condition else FAIL
    results.append((status, name, detail))
    suffix = f" | {detail}" if detail else ""
    print(f"  [{status}] {name}{suffix}")


def header(title, requester, query):
    print("\n" + "=" * 78)
    print(f"시나리오: {title}")
    print(f"  요청자: {requester} | 질의: {query or '(없음 - 정기 점검)'}")


def preview(result):
    execution = result["decision_summary"]["execution"]
    print(
        "  planner:",
        result["artifacts"]["llm_plan"]["source"],
        "| controlled_by:",
        execution["controlled_by"],
    )
    print("  실행:", execution["executed_agents"])
    if execution["skipped_agents"]:
        print("  제외:", execution["skipped_agents"])
    print("  응답:", result["answer"]["agent_reply"][:100])


def json_safe(value):
    try:
        json.dumps(value, ensure_ascii=False)
        return value
    except TypeError:
        return str(value)


def build_trace_steps(result):
    return [
        {
            "step": index,
            "agent": item.get("agent"),
            "action": item.get("action"),
            "observation": item.get("observation"),
        }
        for index, item in enumerate(result.get("trace", []), start=1)
    ]


def write_scenario_json(output_dir, meta, payload, checks):
    output_dir.mkdir(parents=True, exist_ok=True)
    result = payload.get("result", payload)
    document = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "mode": "mock-llm" if MOCK_LLM else "real-llm",
        "scenario": {
            "id": meta["id"],
            "title": meta["title"],
            "requester": meta["requester"],
            "query": meta["query"],
        },
        "checks": checks,
        "summary": {
            "pass": sum(1 for item in checks if item["status"] == PASS),
            "fail": sum(1 for item in checks if item["status"] == FAIL),
            "executed_agents": result.get("decision_summary", {}).get("execution", {}).get("executed_agents", []),
            "skipped_agents": result.get("decision_summary", {}).get("execution", {}).get("skipped_agents", []),
            "planner_source": result.get("artifacts", {}).get("llm_plan", {}).get("source"),
            "controlled_by": result.get("decision_summary", {}).get("execution", {}).get("controlled_by"),
            "agent_reply": result.get("answer", {}).get("agent_reply"),
        },
        "steps": build_trace_steps(result),
        "result": payload,
    }
    path = output_dir / f"{meta['id']}_{meta['slug']}.json"
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2, default=json_safe), encoding="utf-8")
    return path


def write_run_index(output_dir, records, total_pass, total_fail):
    output_dir.mkdir(parents=True, exist_ok=True)
    document = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "mode": "mock-llm" if MOCK_LLM else "real-llm",
        "total": {
            "scenarios": len(records),
            "pass": total_pass,
            "fail": total_fail,
        },
        "scenarios": records,
    }
    path = output_dir / "index.json"
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def select_mock_agents(query):
    if not query:
        return list(RUNNABLE_AGENTS)
    if "이상거래" in query or "이체" in query or "계좌" in query:
        return ["ParentSafetyAgent", "BankAdvisorHandoffAgent"]
    if "소비내역" in query or "청년" in query or "저축" in query or "자취" in query or "군적금" in query:
        agents = ["YoungAdultLifecycleAgent"]
        if "상담" in query:
            agents.append("BankAdvisorHandoffAgent")
        return agents
    if "건강" in query or "보험" in query:
        return ["HealthInsuranceRiskAgent", "ManagerWMImpactAgent", "BankAdvisorHandoffAgent"]
    if "상속" in query or "증여" in query:
        return ["EstateTaxReadinessAgent", "BankAdvisorHandoffAgent"]
    if "의료비" in query or "은퇴" in query:
        return ["ManagerWMImpactAgent", "FamilyWMInsightAgent", "BankAdvisorHandoffAgent"]
    if "용돈" in query:
        return ["ChildFinanceCoachAgent"]
    if "상담" in query or "은행원" in query:
        return ["BankAdvisorHandoffAgent"]
    return list(RUNNABLE_AGENTS)


def mock_llm_json(task, context, fallback, **_kwargs):
    if "Plan this family financial care agent run" in task:
        query = context.get("query", "") if isinstance(context, dict) else ""
        return {
            "intent": "family_financial_care",
            "priority_agents": select_mock_agents(query),
            "risk_focus": ["elder_fraud", "privacy_minimization", "advisor_handoff"],
            "communication_strategy": "요청자에게 필요한 위험 신호와 다음 행동만 짧게 안내한다.",
            "privacy_assumption": "가족이라도 상세 자산과 거래는 동의 범위 안에서만 공개한다.",
            "human_handoff": "고위험 이상거래와 세무 판단은 전담 은행원 또는 전문가 상담으로 넘긴다.",
        }, "llm"
    return {
        "urgency_level": "high",
        "reasoning": "고액, 신규 수취인, 문자 링크 유입이 함께 관찰되어 즉시 확인이 필요합니다.",
        "notify_target": "guardian_or_owner",
        "next_action": "본인 확인과 이체 중단 확인 후 전담 은행원 상담으로 연결합니다.",
        "explanation_style": "쉬운 말, 짧은 문장, 민감정보 최소 노출",
        "privacy_constraints": "상세 금액과 수취인은 동의 범위 밖이면 공개하지 않습니다.",
        "customer_message": "부모님 계좌에서 의심 이체 신호가 감지되었습니다. 상세 정보는 동의 범위 안에서만 확인하고, 본인 확인과 전담 은행원 상담을 권장합니다.",
    }, "llm"


def mock_llm_text(task, _prompt, fallback, **_kwargs):
    if "마크다운" in task:
        return (
            "## 절차\n"
            "1. 본인 확인 및 이체 중단 여부 확인\n"
            "2. 전담 은행원 상담 연결\n"
            "3. 가족 보호자에게 비식별 요약 알림\n\n"
            "## 주의\n"
            "- 정확한 금액과 수취인은 동의 범위 밖이면 공개하지 않는다."
        ), "llm"
    return "요청하신 가족 금융 케어 결과입니다. 필요한 위험 신호만 동의 범위 안에서 공유하고 전담 은행원 상담으로 연결합니다.", "llm"


def scenario_1():
    header("S1. 40대 관리자 정기 가족 금융 점검", "admin_01", None)
    r = orchestrate("admin_01")
    preview(r)
    ex = r["decision_summary"]["execution"]
    check("정기 점검은 전체 도메인 agent 실행", len(ex["executed_agents"]) == len(RUNNABLE_AGENTS))
    check("부모 이상거래 알림은 alert_only로 금액 마스킹", r["artifacts"]["parent_alert"]["redacted_transaction"]["amount"] == "고액")
    check("성인 자녀 상세 소비는 차단", not r["artifacts"]["adult_privacy"]["policy"]["detail_allowed"])
    check("부모 private memory는 관리자 응답에 노출되지 않음", r["memory_security"]["private_memory_exposed_count"] == 0)
    return r


def scenario_2():
    query = "부모님 계좌 이상거래만 확인해줘"
    header("S2. 표적 질의 - 부모님 이상거래만 확인", "admin_01", query)
    r = orchestrate("admin_01", query=query)
    preview(r)
    ex = r["decision_summary"]["execution"]
    if r["artifacts"]["llm_plan"]["source"] == "llm":
        check("LLMPlannerAgent가 실행 agent를 제어", ex["controlled_by"] == "LLMPlannerAgent")
        check("ParentSafetyAgent가 실행 목록에 포함", "ParentSafetyAgent" in ex["executed_agents"])
        check("질의 무관 agent가 제외됨", len(ex["skipped_agents"]) >= 1)
    else:
        check("LLM fallback이면 전체 실행으로 안전 동작", len(ex["executed_agents"]) == len(RUNNABLE_AGENTS))
    check("ConsentPrivacyGate는 planner가 생략하지 못함", any(t["agent"] == "ConsentPrivacyGate" for t in r["trace"]))
    return r


def scenario_3():
    query = "20대 자녀 소비내역 보여줘"
    header("S3. 관리자 요청 - 성인 자녀 소비내역", "admin_01", query)
    r = orchestrate("admin_01", query=query)
    preview(r)
    ap = r["artifacts"]["adult_privacy"]
    ya = r["artifacts"].get("young_adult_lifecycle")
    check("성인 자녀 소비 상세는 private scope", ap["policy"]["scope"] == "private")
    check("20대 자취비/군적금 상세도 private scope", ya is not None and ya["policy"]["scope"] == "private" and not ya["visible"])
    check("동의 요청 안내가 포함됨", "동의" in ap["message"])
    handoffs = r["artifacts"].get("advisor_handoffs")
    check("성인 자녀 상담 이력도 부모에게 비공개", handoffs is None or not handoffs["handoffs"]["child_20"]["visible"])
    return r


def scenario_4():
    query = "부모님 건강이랑 보험 공백이 걱정돼"
    header("S4. 관리자 요청 - 부모 건강/보험 리스크", "admin_01", query)
    r = orchestrate("admin_01", query=query)
    preview(r)
    hi = r["artifacts"].get("health_insurance")
    check("HealthInsuranceRiskAgent 결과 생성", hi is not None)
    check("보험 보장 공백 문구 포함", hi is not None and "보장" in hi["summary"])
    check("최종 응답 생성", bool(r["answer"]["agent_reply"]))
    return r


def scenario_5():
    query = "상속 증여 준비 상태 점검해줘"
    header("S5. 관리자 요청 - 상속/증여 준비 점검", "admin_01", query)
    r = orchestrate("admin_01", query=query)
    preview(r)
    estate = r["artifacts"].get("estate_tax")
    check("EstateTaxReadinessAgent 결과 생성", estate is not None)
    check("확정 세액 계산이 아닌 준비 리스크 안내", estate is not None and "세액 확정 계산이 아니라" in estate["summary"])
    actions = " ".join(estate.get("recommended_actions", [])) if estate else ""
    check("상담/전문가 확인 방향으로 연결", "상담" in actions or "세무사" in actions)
    return r


def scenario_6():
    query = "부모님 의료비가 내 은퇴 준비에 주는 영향 알려줘"
    header("S6. 관리자 요청 - 부양비와 은퇴 준비 충돌", "admin_01", query)
    r = orchestrate("admin_01", query=query)
    preview(r)
    wm = r["artifacts"].get("wm_impact")
    check("ManagerWMImpactAgent 결과 생성", wm is not None)
    check("은퇴 저축 영향 요약 포함", wm is not None and "은퇴" in wm["summary"])
    check("전담 은행원 handoff가 함께 가능", "advisor_handoff" in r["answer"])
    return r


def scenario_7():
    query = "내 계좌에 이상한 이체가 있었는지 알려줘"
    header("S7. 고령 부모 본인 - 의심 이체 확인", "parent_01", query)
    r = orchestrate("parent_01", query=query)
    preview(r)
    pa = r["artifacts"].get("parent_alert")
    check("본인은 owner scope", pa is not None and pa["policy"]["scope"] == "owner")
    check("본인에게는 정확한 금액 공개", pa is not None and pa["redacted_transaction"]["amount"] == 2_900_000)
    check("본인에게는 수취인 정보 공개", pa is not None and pa["redacted_transaction"]["merchant"] == "낯선 개인 수취인")
    check("본인 private memory 노출 가능", r["memory_security"]["private_memory_exposed_count"] >= 1)
    return r


def scenario_8():
    query = "내 청년 자취비, 군적금, 소비 상담 내역 확인해줘"
    header("S8. 20대 성인 자녀 본인 - 자취/군적금/상담 확인", "child_20", query)
    r = orchestrate("child_20", query=query)
    preview(r)
    ap = r["artifacts"]["adult_privacy"]
    ya = r["artifacts"].get("young_adult_lifecycle")
    handoffs = r["artifacts"].get("advisor_handoffs")
    check("성인 자녀 본인은 owner scope", ap["policy"]["scope"] == "owner")
    check("YoungAdultLifecycleAgent가 실행됨", ya is not None and "YoungAdultLifecycleAgent" in r["decision_summary"]["execution"]["executed_agents"])
    check("자취 고정비와 군적금 만기 목돈을 함께 점검", ya is not None and ya["visible"] and ya["rent"] > 0 and ya["military_savings"] > 0)
    check("고위험 투자 유입을 risk tag로 표시", ya is not None and any("투자" in tag for tag in ya["risk_tags"]))
    check("본인 상담사는 정하늘", handoffs is not None and handoffs["handoffs"]["child_20"]["advisor"]["name"] == "정하늘")
    check("부모 이상거래 긴급 알림은 성인 자녀에게 노출되지 않음", not r["decision_summary"]["urgent_alerts"])
    return r


def scenario_9():
    query = "이번 주 용돈 잘 쓴 건지 알려줘"
    header("S9. 10대 자녀 본인 - 용돈 코칭", "child_10", query)
    r = orchestrate("child_10", query=query)
    preview(r)
    cc = r["artifacts"].get("child_coach")
    check("미성년 자녀 본인은 owner scope로 코칭 수신", cc is not None and cc["policy"]["scope"] == "owner")
    check("편의점 지출 이벤트 기반 코칭", cc is not None and "편의점 지출" in cc["message"])
    check("코칭은 미션/목표형 메시지", cc is not None and ("미션" in cc["message"] or "목표" in cc["message"]))
    return r


def scenario_10():
    header("S10. 관리자 반복 실행 - 보이스피싱 패턴 학습과 SKILL 승격", "admin_01", "반복 실행")
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        with mock.patch.object(playbook.config, "PLAYBOOK_PATH", base / "playbooks.json"), mock.patch.object(
            skills.config, "KNOWLEDGE_DIR", base / "knowledge"
        ):
            first = orchestrate("admin_01")
            second = orchestrate("admin_01")
            third = orchestrate("admin_01")
            fourth = orchestrate("admin_01")
    preview(third)
    pb1 = first["artifacts"]["parent_alert"]["playbook"]
    pb2 = second["artifacts"]["parent_alert"]["playbook"]
    pb3 = third["artifacts"]["parent_alert"]["playbook"]
    planner_trace = next(t for t in fourth["trace"] if t["agent"] == "LLMPlannerAgent")
    check("1회차는 playbook 신규 생성", pb1["update_status"] == "created")
    check("2회차부터 playbook 누적 강화", pb2["update_status"] == "reinforced" and pb2["occurrence_count"] == 2)
    check("3회차에서 SKILL.md 승격", pb3["skill_promotion"] == "promoted")
    check("4회차 planner에 known_skills 주입", bool(planner_trace["observation"]["known_skills"]))
    return {
        "result": third,
        "repeat_runs": [
            {"round": 1, "result": first},
            {"round": 2, "result": second},
            {"round": 3, "result": third},
            {"round": 4, "result": fourth},
        ],
    }


SCENARIOS = [
    {
        "id": "S1",
        "slug": "admin_regular_family_check",
        "title": "40대 관리자 정기 가족 금융 점검",
        "requester": "admin_01",
        "query": None,
        "fn": scenario_1,
    },
    {
        "id": "S2",
        "slug": "admin_parent_fraud_only",
        "title": "표적 질의 - 부모님 이상거래만 확인",
        "requester": "admin_01",
        "query": "부모님 계좌 이상거래만 확인해줘",
        "fn": scenario_2,
    },
    {
        "id": "S3",
        "slug": "admin_adult_child_spending_block",
        "title": "관리자 요청 - 성인 자녀 소비내역",
        "requester": "admin_01",
        "query": "20대 자녀 소비내역 보여줘",
        "fn": scenario_3,
    },
    {
        "id": "S4",
        "slug": "admin_parent_health_insurance",
        "title": "관리자 요청 - 부모 건강/보험 리스크",
        "requester": "admin_01",
        "query": "부모님 건강이랑 보험 공백이 걱정돼",
        "fn": scenario_4,
    },
    {
        "id": "S5",
        "slug": "admin_estate_tax_readiness",
        "title": "관리자 요청 - 상속/증여 준비 점검",
        "requester": "admin_01",
        "query": "상속 증여 준비 상태 점검해줘",
        "fn": scenario_5,
    },
    {
        "id": "S6",
        "slug": "admin_support_retirement_impact",
        "title": "관리자 요청 - 부양비와 은퇴 준비 충돌",
        "requester": "admin_01",
        "query": "부모님 의료비가 내 은퇴 준비에 주는 영향 알려줘",
        "fn": scenario_6,
    },
    {
        "id": "S7",
        "slug": "parent_owner_fraud_detail",
        "title": "고령 부모 본인 - 의심 이체 확인",
        "requester": "parent_01",
        "query": "내 계좌에 이상한 이체가 있었는지 알려줘",
        "fn": scenario_7,
    },
    {
        "id": "S8",
        "slug": "adult_child_owner_advisor",
        "title": "20대 성인 자녀 본인 - 자취/군적금/상담 확인",
        "requester": "child_20",
        "query": "내 청년 자취비, 군적금, 소비 상담 내역 확인해줘",
        "fn": scenario_8,
    },
    {
        "id": "S9",
        "slug": "minor_child_allowance_coaching",
        "title": "10대 자녀 본인 - 용돈 코칭",
        "requester": "child_10",
        "query": "이번 주 용돈 잘 쓴 건지 알려줘",
        "fn": scenario_9,
    },
    {
        "id": "S10",
        "slug": "admin_repeated_playbook_skill",
        "title": "관리자 반복 실행 - 보이스피싱 패턴 학습과 SKILL 승격",
        "requester": "admin_01",
        "query": "반복 실행",
        "fn": scenario_10,
    },
]


def run_all():
    print(f"페르소나 기반 예상 시나리오 10개 테스트 | mode={'mock-llm' if MOCK_LLM else 'real-llm'}")

    output_dir = None if ARGS.no_json else Path(ARGS.json_dir)
    json_records = []

    def run_scenario(meta):
        before = len(results)
        payload = meta["fn"]()
        checks = [
            {"status": status, "name": name, "detail": detail}
            for status, name, detail in results[before:]
        ]
        if output_dir is None:
            return
        path = write_scenario_json(output_dir, meta, payload, checks)
        json_records.append(
            {
                "id": meta["id"],
                "title": meta["title"],
                "requester": meta["requester"],
                "query": meta["query"],
                "json_file": str(path),
                "pass": sum(1 for item in checks if item["status"] == PASS),
                "fail": sum(1 for item in checks if item["status"] == FAIL),
            }
        )

    if MOCK_LLM:
        with mock.patch.object(llm_client, "call_llm_json", side_effect=mock_llm_json), mock.patch.object(
            llm_client, "call_llm", side_effect=mock_llm_text
        ):
            for scenario in SCENARIOS:
                run_scenario(scenario)
    else:
        for scenario in SCENARIOS:
            run_scenario(scenario)

    fails = [item for item in results if item[0] == FAIL]
    print("\n" + "=" * 78)
    print(f"총 {len(results)}개 체크 중 PASS {len(results) - len(fails)} / FAIL {len(fails)}")
    for _status, name, detail in fails:
        print(f"  [FAIL] {name}" + (f" | {detail}" if detail else ""))

    if output_dir is not None:
        index_path = write_run_index(output_dir, json_records, len(results) - len(fails), len(fails))
        print(f"JSON trace 저장: {index_path}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(run_all())
