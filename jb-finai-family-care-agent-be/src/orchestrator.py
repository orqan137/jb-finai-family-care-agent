"""FamilyOrchestrator — 실행 루프.

흐름: plan → route → memory(gate) → LLM planner가 고른 agent 실행
      → consent gate → LLM responder → playbook 학습(각 agent 내부) → reflection

LLM 판단(planner/risk/responder/reflection)은 agents/ 모듈에,
권한·마스킹은 gates/와 core/policy.py에, 계산은 tools/에 있다.
이 파일은 순서와 조립만 담당한다.
"""
from src.agents.planner import llm_planner_agent
from src.agents.reflection import reflection_agent
from src.agents.registry import AGENT_REGISTRY, RUNNABLE_AGENTS, SKIPPED_ANSWER
from src.agents.responder import llm_responder_agent
from src.core.config import LLM_BASE_URL, LLM_MODEL
from src.core.data_store import load_demo_data, load_persona_seeds
from src.memory.store import relevant_memories
from src.core.trace import add_trace
from src.gates.consent_gate import adult_child_privacy_agent
from src.gates.memory_gate import memory_security_gate


AGENT_GRAPH = {
    "orchestrator": "FamilyOrchestrator",
    "policy_gate": "ConsentPrivacyGate",
    "memory": "MemoryRouter",
    "memory_security": "MemorySecurityGate",
    "agents": [
        {
            "name": "FamilyWMInsightAgent",
            "role": "가족 자산/연금/부동산을 통합 요약하고 가족 단위 리스크를 계산",
            "inputs": ["assets", "consents", "family"],
        },
        {
            "name": "MemorySecurityGate",
            "role": "분석에 쓰인 장기 메모리가 응답에 노출될 수 있는지 소유자·동의 범위별로 판정",
            "inputs": ["memories", "consents", "requester_id"],
        },
        {
            "name": "LLMPlannerAgent",
            "role": "요청자·질의·위험 이벤트를 읽고 이번에 실행할 agent와 우선순위를 선택",
            "inputs": ["query", "family", "events", "memories", "available_agents"],
        },
        {
            "name": "ParentSafetyAgent",
            "role": "고령 부모의 이상거래를 탐지하고 보호자 알림 초안을 생성",
            "inputs": ["transactions", "events", "consents", "memory"],
        },
        {
            "name": "LLMRiskReasoningAgent",
            "role": "tool 관찰값과 동의 범위를 근거로 위험 해석, 알림 대상, 다음 행동을 판단",
            "inputs": ["fraud_score", "risk_reasons", "policy", "redacted_transaction"],
        },
        {
            "name": "HealthInsuranceRiskAgent",
            "role": "건강/보험 데이터를 금융 부담 리스크로 연결",
            "inputs": ["health", "insurance", "transactions"],
        },
        {
            "name": "ManagerWMImpactAgent",
            "role": "부모 부양이 관리자 은퇴 준비에 미치는 영향을 요약",
            "inputs": ["assets", "transactions", "memory"],
        },
        {
            "name": "EstateTaxReadinessAgent",
            "role": "상속/증여 세액 확정이 아니라 사전 준비 리스크와 상담 필요성을 점검",
            "inputs": ["assets", "estate_planning", "consents"],
        },
        {
            "name": "BankAdvisorHandoffAgent",
            "role": "가족 구성원별 전담 은행원과 최근 상담 이력을 동의 범위 안에서 연결",
            "inputs": ["bank_advisors", "advisor_assignments", "consultations", "consents"],
        },
        {
            "name": "YoungAdultLifecycleAgent",
            "role": "20대 성인 자녀의 월세·공과금·아르바이트·군적금·전역 목돈을 생애전환 관점으로 점검",
            "inputs": ["transactions", "assets", "consents"],
        },
        {
            "name": "ChildFinanceCoachAgent",
            "role": "미성년 자녀에게 용돈 기반 금융교육 메시지를 제공",
            "inputs": ["transactions", "events", "consents"],
        },
        {
            "name": "LLMResponderAgent",
            "role": "gate를 통과한 카드 결과만 읽고 요청자 질의에 대한 최종 한국어 응답을 합성",
            "inputs": ["query", "gated_answers", "llm_plan", "requester"],
        },
        {
            "name": "PlaybookMemoryDistillation",
            "role": "반복 이상거래/공격 패턴을 비식별 특징으로 누적 학습하는 장기기억 단계. 다음 탐지의 가중치와 planner 사전지식으로 재사용",
            "inputs": ["transaction_features", "risk_reasons", "next_action"],
        },
        {
            "name": "ReflectionAgent",
            "role": "이번 실행에서 다음 상담에 재사용할 장기 메모리를 기록",
            "inputs": ["trace"],
        },
    ],
}


EXECUTION_PLAN = [
    "가족 구성원과 생애주기별 데이터 요구를 라우팅한다.",
    "LLMPlannerAgent가 요청자 맥락·질의·이벤트를 읽고 이번에 실행할 agent와 우선순위를 결정한다.",
    "Orchestrator는 planner가 선택한 agent만 선택 순서대로 실행하고, 제외된 agent는 trace에 기록한다.",
    "민감정보는 core/policy.py와 ConsentPrivacyGate가 접근 범위와 마스킹 수준을 판정한다.",
    "장기 메모리는 분석에는 활용하되, 응답에는 동의 범위 안에서만 노출한다.",
    "자산/연금/부동산 통합 요약을 생성한다.",
    "고령 부모의 이상거래 위험을 tool로 계산하고 LLMRiskReasoningAgent가 다음 행동을 판단한다.",
    "건강/보험 데이터를 재무 부담 리스크로 연결한다.",
    "관리자 은퇴 준비에 미치는 영향을 요약한다.",
    "상속/증여는 확정 세액 계산이 아니라 준비 리스크와 전문가 연결 필요성을 점검한다.",
    "전담 은행원과 최근 상담 이력을 확인하고 필요한 상담 채널로 handoff한다.",
    "20대 성인 자녀의 자취 고정비, 아르바이트 수입, 군적금, 전역 목돈을 생애전환 리스크로 점검한다.",
    "성인 자녀 상세 소비내역은 차단하고 동의 요청으로 전환한다.",
    "10대 자녀에게 용돈 코칭 메시지를 제공한다.",
    "LLMResponderAgent가 gate 통과 결과로 최종 응답을 합성한다.",
    "반복 이상거래 패턴을 비식별 플레이북으로 학습해 다음 탐지에 반영한다.",
    "실행 결과를 reflection memory로 저장한다.",
]


ADVISOR_QUERY_KEYWORDS = ("상담", "은행원", "예약", "전담", "상담사", "handoff")
YOUNG_ADULT_QUERY_KEYWORDS = ("20대", "청년", "자취", "월세", "공과금", "군적금", "장병", "전역", "아르바이트")


def query_focus_agents(query):
    if not query:
        return []
    focused = []
    if any(keyword in query for keyword in ("이상거래", "이상한 이체", "의심 이체", "계좌")):
        focused.append("ParentSafetyAgent")
        focused.append("BankAdvisorHandoffAgent")
    if any(keyword in query for keyword in ("건강", "보험", "의료비")):
        focused.append("HealthInsuranceRiskAgent")
        focused.append("BankAdvisorHandoffAgent")
    if any(keyword in query for keyword in ("의료비", "은퇴", "부양비")):
        focused.append("ManagerWMImpactAgent")
        focused.append("BankAdvisorHandoffAgent")
    if any(keyword in query for keyword in ("상속", "증여")):
        focused.append("EstateTaxReadinessAgent")
        focused.append("BankAdvisorHandoffAgent")
    if requires_young_adult_lifecycle(query) or "소비내역" in query:
        focused.append("YoungAdultLifecycleAgent")
    if "용돈" in query:
        focused.append("ChildFinanceCoachAgent")
    if requires_advisor_handoff(query):
        focused.append("BankAdvisorHandoffAgent")
    return [name for index, name in enumerate(focused) if name in RUNNABLE_AGENTS and name not in focused[:index]]


def requires_advisor_handoff(query):
    return bool(query and any(keyword in query for keyword in ADVISOR_QUERY_KEYWORDS))


def requires_young_adult_lifecycle(query):
    return bool(query and any(keyword in query for keyword in YOUNG_ADULT_QUERY_KEYWORDS))


def select_execution_agents(llm_plan, query):
    """planner의 priority_agents가 실제 실행 목록이 된다.

    - 질의가 있고 planner가 LLM 판단이면: 선택된 agent만, 선택 순서대로 실행
    - 질의가 없거나(정기 점검) planner가 fallback이면: 전체 실행하되 planner 우선순위 먼저
    """
    requested = list(llm_plan["priority_agents"])
    focus_agents = query_focus_agents(query)
    if query and llm_plan["source"] == "llm" and focus_agents:
        requested = [name for name in requested if name in focus_agents]
        requested.extend(name for name in focus_agents if name not in requested)
        llm_plan["priority_agents"] = requested
    if requires_advisor_handoff(query) and "BankAdvisorHandoffAgent" not in requested:
        requested.append("BankAdvisorHandoffAgent")
        llm_plan["priority_agents"] = requested
    if requires_young_adult_lifecycle(query) and "YoungAdultLifecycleAgent" not in requested:
        requested.append("YoungAdultLifecycleAgent")
        llm_plan["priority_agents"] = requested
    if query and llm_plan["source"] == "llm":
        executed = requested
    else:
        executed = requested + [name for name in RUNNABLE_AGENTS if name not in requested]
    skipped = [name for name in RUNNABLE_AGENTS if name not in executed]
    return executed, skipped


def build_lifecycle_routes(data):
    return {
        member["id"]: {
            "name": member["name"],
            "role": member["role"],
            "life_stage": member["life_stage"],
            "data_needs": member["data_needs"],
            "intervention_style": member["intervention_style"],
        }
        for member in data["family"]
    }


def build_decision_summary(
    llm_plan,
    results,
    adult_privacy,
    memory_security,
    executed,
    skipped,
):
    parent_alert = results.get("parent_alert")
    urgent_alerts = []
    if parent_alert and parent_alert.get("policy", {}).get("alert_allowed") and parent_alert.get("risk_score", 0) > 0:
        urgent_alerts.append(
            {
                "subject_id": "parent_01",
                "level": "high" if parent_alert["risk_score"] >= 0.75 else "medium",
                "reason": ", ".join(parent_alert["risk_reasons"]),
                "privacy_scope": parent_alert["policy"]["scope"],
            }
        )

    family_actions = []
    for key, field in [
        ("health_insurance", "summary"),
        ("wm_impact", "summary"),
        ("estate_tax", "summary"),
        ("advisor_handoffs", "summary"),
        ("young_adult_lifecycle", "summary"),
        ("child_coach", "message"),
    ]:
        item = results.get(key)
        if item and field in item:
            family_actions.append(item[field])

    advisor_handoffs = results.get("advisor_handoffs")
    advisor_rows = []
    if advisor_handoffs:
        advisor_rows = [
            {
                "subject_id": subject_id,
                "visible": item["visible"],
                "advisor": item.get("advisor", {}).get("name") if item.get("advisor") else None,
                "next_action": item["next_action"],
                "scope": item["policy"]["scope"],
            }
            for subject_id, item in advisor_handoffs["handoffs"].items()
        ]

    return {
        "urgent_alerts": urgent_alerts,
        "privacy_blocks": [
            {
                "subject_id": "child_20",
                "reason": adult_privacy["message"],
                "scope": adult_privacy["policy"]["scope"],
            }
        ],
        "memory_security": {
            "owner_id": memory_security["owner_id"],
            "scope": memory_security["policy_scope"],
            "analysis_memory_ids": memory_security["analysis_memory_ids"],
            "response_memory_ids": memory_security["response_memory_ids"],
            "private_memory_exposed_count": memory_security["private_memory_exposed_count"],
        },
        "llm_brain": {
            "planner_source": llm_plan["source"],
            "risk_reasoning_source": (parent_alert or {}).get("llm_reasoning", {}).get("source", "not_run"),
            "priority_agents": llm_plan["priority_agents"],
            "risk_focus": llm_plan["risk_focus"],
            "communication_strategy": llm_plan["communication_strategy"],
        },
        "execution": {
            "executed_agents": executed,
            "skipped_agents": skipped,
            "controlled_by": "LLMPlannerAgent" if llm_plan["source"] == "llm" else "fallback_full_run",
        },
        "family_actions": family_actions,
        "advisor_handoffs": advisor_rows,
    }


def orchestrate(requester_id="admin_01", query=None):
    data = load_demo_data()
    persona_seed_info = load_persona_seeds()
    trace = []
    lifecycle_routes = build_lifecycle_routes(data)

    add_trace(
        trace,
        "FamilyOrchestrator",
        "plan",
        {"requester_id": requester_id, "query": query},
        {"steps": EXECUTION_PLAN},
        phase="plan",
        handoff_to="LifeStageRouter",
    )
    add_trace(
        trace,
        "LifeStageRouter",
        "route_by_member_lifecycle",
        {
            "members": list(lifecycle_routes.keys()),
            "persona_seed_source": persona_seed_info.get("source"),
            "persona_seed_counts": persona_seed_info.get("bucket_counts", {}),
        },
        lifecycle_routes,
        phase="route",
        handoff_to="MemoryRouter",
    )

    parent_memories = relevant_memories(data, "parent_01", include_private=True)
    llm_plan = llm_planner_agent(data, trace, requester_id, lifecycle_routes, parent_memories, query=query)
    add_trace(
        trace,
        "MemoryRouter",
        "retrieve_scoped_memory",
        {"owner_id": "parent_01", "include_private_for_analysis": True},
        {"memory_ids": [memory["id"] for memory in parent_memories]},
        phase="retrieve",
        handoff_to="MemorySecurityGate",
    )
    memory_security = memory_security_gate(data, trace, requester_id, "parent_01", parent_memories)

    # LLM planner의 선택이 실제 실행을 결정한다.
    executed, skipped = select_execution_agents(llm_plan, query)
    add_trace(
        trace,
        "FamilyOrchestrator",
        "execute_llm_selected_agents",
        {"priority_agents": llm_plan["priority_agents"], "planner_source": llm_plan["source"], "query": query},
        {"executed_agents": executed, "skipped_agents": skipped},
        phase="plan",
        handoff_to=executed[0] if executed else "ConsentPrivacyGate",
    )

    results = {}
    for name in executed:
        spec = AGENT_REGISTRY[name]
        results[spec["result_key"]] = spec["run"](data, trace, requester_id)
    for name in skipped:
        add_trace(
            trace,
            "FamilyOrchestrator",
            "skip_agent_by_llm_plan",
            {"agent": name, "planner_source": llm_plan["source"]},
            {"skipped": True},
            phase="plan",
        )

    # ConsentPrivacyGate는 planner가 생략할 수 없는 고정 gate다.
    adult_privacy = adult_child_privacy_agent(data, trace, requester_id, "child_20")

    gated_answers = {}
    for name, spec in AGENT_REGISTRY.items():
        item = results.get(spec["result_key"])
        gated_answers[spec["answer_key"]] = item[spec["answer_field"]] if item else SKIPPED_ANSWER
    gated_answers["adult_child_privacy"] = adult_privacy["message"]

    parent_alert_result = results.get("parent_alert")
    if parent_alert_result and parent_alert_result.get("playbook"):
        learned = parent_alert_result["playbook"]
        gated_answers["pattern_learning"] = (
            f"이상거래 패턴 '{learned['signature']}'을 플레이북에 "
            f"{'새로 등록' if learned['update_status'] == 'created' else '누적 강화'}했습니다 "
            f"(관찰 {learned['occurrence_count']}회). 같은 수법이 재발하면 위험 가중치와 planner 사전지식으로 반영됩니다."
        )
    else:
        gated_answers["pattern_learning"] = "이번 실행에서 새로 학습한 이상거래 패턴은 없습니다."

    responder = llm_responder_agent(data, trace, requester_id, query, llm_plan, gated_answers, executed, skipped)
    reflection = reflection_agent(trace, llm_plan=llm_plan, executed=executed, skipped=skipped, query=query)

    decision_summary = build_decision_summary(
        llm_plan,
        results,
        adult_privacy,
        memory_security,
        executed,
        skipped,
    )
    decision_summary["llm_brain"]["responder_source"] = responder["source"]

    return {
        "service": "우리 가족 안심금융 Agent",
        "model": LLM_MODEL,
        "llm_base_url": LLM_BASE_URL,
        "agent_framework": "custom_lightweight_orchestration",
        "agent_graph": AGENT_GRAPH,
        "execution_plan": EXECUTION_PLAN,
        "query": query,
        "decision_summary": decision_summary,
        "answer": {
            "agent_reply": responder["reply"],
            "llm_brain": llm_plan["communication_strategy"],
            **gated_answers,
            "reflection": reflection["content"],
        },
        "memory_security": memory_security,
        "lifecycle_routes": lifecycle_routes,
        "persona_seed_summary": {
            "source": persona_seed_info.get("source"),
            "bucket_counts": persona_seed_info.get("bucket_counts", {}),
            "seed_count": len(persona_seed_info.get("seeds", [])),
        },
        "artifacts": {
            "llm_plan": llm_plan,
            "execution": {"executed_agents": executed, "skipped_agents": skipped},
            "memory_security": memory_security,
            "adult_privacy": adult_privacy,
            "responder": responder,
            **results,
        },
        "trace": trace,
    }
