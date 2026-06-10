from src.core.config import GEMMA_BASE_URL, GEMMA_MODEL
from src.core.data_store import append_reflection, load_demo_data, load_persona_seeds, relevant_memories
from src.core.llm_client import call_gemma_json
from src.core.policy import policy_decision, redact_transaction
from src.core.trace import add_trace
from src.tools.financial_tools import (
    adult_child_privacy_message,
    advisor_handoff,
    child_allowance_coaching,
    estate_tax_readiness,
    family_wm_overview,
    fraud_score,
    health_insurance_risk,
    manager_retirement_impact,
    money_band,
    transaction_by_id,
)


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
            "name": "GemmaPlannerAgent",
            "role": "요청자·가족·위험 이벤트를 읽고 이번 실행의 우선순위와 상담 전략을 판단",
            "inputs": ["family", "events", "memories", "available_agents"],
        },
        {
            "name": "ParentSafetyAgent",
            "role": "고령 부모의 이상거래를 탐지하고 보호자 알림 초안을 생성",
            "inputs": ["transactions", "events", "consents", "memory"],
        },
        {
            "name": "GemmaRiskReasoningAgent",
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
            "name": "ChildFinanceCoachAgent",
            "role": "미성년 자녀에게 용돈 기반 금융교육 메시지를 제공",
            "inputs": ["transactions", "events", "consents"],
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
    "GemmaPlannerAgent가 요청자 맥락과 이벤트를 읽고 실행 우선순위를 판단한다.",
    "민감정보는 ConsentPrivacyGate에서 먼저 접근 범위를 판정한다.",
    "장기 메모리는 분석에는 활용하되, 응답에는 동의 범위 안에서만 노출한다.",
    "자산/연금/부동산 통합 요약을 생성한다.",
    "고령 부모의 이상거래 위험을 tool로 계산하고 GemmaRiskReasoningAgent가 다음 행동을 판단한다.",
    "건강/보험 데이터를 재무 부담 리스크로 연결한다.",
    "관리자 은퇴 준비에 미치는 영향을 요약한다.",
    "상속/증여는 확정 세액 계산이 아니라 준비 리스크와 전문가 연결 필요성을 점검한다.",
    "전담 은행원과 최근 상담 이력을 확인하고 필요한 상담 채널로 handoff한다.",
    "성인 자녀 상세 소비내역은 차단하고 동의 요청으로 전환한다.",
    "10대 자녀에게 용돈 코칭 메시지를 제공한다.",
    "실행 결과를 reflection memory로 저장한다.",
]


LLM_PLANNER_FALLBACK = {
    "intent": "family_financial_care",
    "priority_agents": [
        "ParentSafetyAgent",
        "ConsentPrivacyGate",
        "HealthInsuranceRiskAgent",
        "ManagerWMImpactAgent",
        "BankAdvisorHandoffAgent",
    ],
    "risk_focus": ["elder_fraud", "privacy_minimization", "advisor_handoff"],
    "communication_strategy": "요청자에게 필요한 위험 신호와 다음 행동만 짧게 안내한다.",
    "privacy_assumption": "가족이라도 상세 자산·거래·상담 원문은 본인 동의 전 비공개로 둔다.",
    "human_handoff": "고위험 이상거래와 세무/투자 판단은 전담 은행원 또는 전문가 상담으로 넘긴다.",
}

RISK_REASONING_FALLBACK = {
    "urgency_level": "high",
    "reasoning": "고액, 신규 수취인, 문자 링크 유입이 함께 관찰되어 즉시 확인이 필요합니다.",
    "notify_target": "guardian_or_owner",
    "next_action": "본인 확인, 이체 중단 확인, 전담 은행원 상담 연결을 진행합니다.",
    "explanation_style": "쉬운 말, 짧은 문장, 민감정보 최소 노출",
    "privacy_constraints": "상세 금액과 수취인은 동의 범위 밖이면 공개하지 않습니다.",
    "customer_message": "보호자님, 최근 부모님 계좌에서 의심 이체 시도가 감지되었습니다. 상세 금액과 수취인은 비공개이며, 본인 확인과 이체 중단 확인을 권장합니다.",
}


def member_by_id(data, member_id):
    return next(member for member in data["family"] if member["id"] == member_id)


def gemma_planner_agent(data, trace, requester_id, lifecycle_routes, memories):
    requester = member_by_id(data, requester_id)
    context = {
        "requester": {
            "id": requester["id"],
            "role": requester["role"],
            "life_stage": requester["life_stage"],
            "intervention_style": requester["intervention_style"],
        },
        "family_routes": lifecycle_routes,
        "events": [
            {
                "id": event["id"],
                "subject_id": event["subject_id"],
                "type": event["type"],
                "description": event["description"],
            }
            for event in data.get("events", [])
        ],
        "memory_tags": [tag for memory in memories for tag in memory.get("tags", [])],
        "available_agents": [agent["name"] for agent in AGENT_GRAPH["agents"]],
        "constraints": [
            "Do not expose private memory in the response.",
            "Do not provide exact tax calculation or investment product recommendation.",
            "Use bank advisor handoff for high-risk or regulated actions.",
        ],
    }
    plan, source = call_gemma_json(
        "Decide the execution focus for this family financial care agent run.",
        context,
        LLM_PLANNER_FALLBACK,
    )
    result = {**plan, "source": source}
    add_trace(
        trace,
        "GemmaPlannerAgent",
        "reason_about_execution_focus",
        context,
        result,
        phase="reason",
        handoff_to="MemoryRouter",
    )
    return result


def gemma_risk_reasoning_agent(data, trace, requester_id, parent_id, tx, score, reasons, policy, redacted_tx):
    if not policy["alert_allowed"]:
        result = {
            **RISK_REASONING_FALLBACK,
            "urgency_level": "hidden",
            "reasoning": "요청자에게 부모님 이상거래 알림을 공개할 동의가 없어 LLM 판단 호출을 생략했습니다.",
            "notify_target": "none",
            "next_action": "부모님 본인에게 공유 동의를 먼저 요청합니다.",
            "privacy_constraints": "권한 없는 요청자에게는 tool 관찰값과 거래 맥락을 LLM에도 전달하지 않습니다.",
            "customer_message": "부모님 이상거래 알림은 동의 범위 밖이므로 공개하지 않습니다.",
            "source": "privacy_block",
        }
        add_trace(
            trace,
            "GemmaRiskReasoningAgent",
            "skip_private_observation_without_consent",
            {"requester_id": requester_id, "subject_id": parent_id, "policy": policy},
            result,
            phase="guard",
            handoff_to="ConsentPrivacyGate",
        )
        return result

    context = {
        "requester_id": requester_id,
        "subject_id": parent_id,
        "fraud_observation": {
            "risk_score": score,
            "risk_reasons": reasons,
            "redacted_transaction": redacted_tx,
        },
        "policy": policy,
        "advisor_assignment": next(
            (assignment for assignment in data.get("advisor_assignments", []) if assignment["subject_id"] == parent_id),
            None,
        ),
        "constraints": [
            "Use the fraud tool result as observation, not as a detail disclosure permission.",
            "If policy is not owner/shared, keep exact amount and merchant hidden.",
            "Recommend confirmation or handoff instead of irreversible financial action.",
        ],
    }
    reasoning, source = call_gemma_json(
        "Interpret this elder fraud observation and decide urgency, notify target, next action, and a short Korean customer_message.",
        context,
        RISK_REASONING_FALLBACK,
    )
    result = {**reasoning, "source": source}
    add_trace(
        trace,
        "GemmaRiskReasoningAgent",
        "interpret_tool_observation",
        context,
        result,
        phase="reason",
        handoff_to="ConsentPrivacyGate",
    )
    return result


def family_wm_agent(data, trace, requester_id):
    overview = family_wm_overview(data)
    add_trace(
        trace,
        "FamilyWMInsightAgent",
        "integrate_asset_pension_real_estate",
        {"requester_id": requester_id, "data_sources": ["assets", "transactions", "consents"]},
        overview,
    )
    return overview


def parent_safety_agent(data, trace, requester_id, parent_id):
    event = next(event for event in data["events"] if event["id"] == "evt_001")
    tx = transaction_by_id(data, event["related_tx_id"])
    score, reasons = fraud_score(tx)

    policy = policy_decision(data, requester_id, parent_id, "fraud_alert", "guardian_safety")
    redacted_tx = redact_transaction(tx, policy["scope"])

    add_trace(
        trace,
        "ParentSafetyAgent",
        "fraud_score",
        {"tx_id": tx["id"], "reasons": reasons, "score": score},
        {"risk_level": "high" if score >= 0.75 else "medium"},
        handoff_to="GemmaRiskReasoningAgent",
    )
    llm_reasoning = gemma_risk_reasoning_agent(data, trace, requester_id, parent_id, tx, score, reasons, policy, redacted_tx)

    if policy["alert_allowed"]:
        message = llm_reasoning["customer_message"]
        source = llm_reasoning["source"]
    else:
        message = llm_reasoning["customer_message"]
        source = llm_reasoning["source"]

    add_trace(
        trace,
        "ConsentPrivacyGate",
        "apply_alert_policy",
        policy,
        {"redacted_transaction": redacted_tx, "message_source": source},
    )

    return {
        "risk_score": score,
        "risk_reasons": reasons,
        "policy": policy,
        "redacted_transaction": redacted_tx,
        "llm_reasoning": llm_reasoning,
        "guardian_alert": message,
        "message_source": source,
    }


def health_insurance_agent(data, trace, requester_id, parent_id):
    policy = policy_decision(data, requester_id, parent_id, "asset_detail", "family_wm")
    risk = health_insurance_risk(data, parent_id)
    if not policy["summary_allowed"] and not policy["alert_allowed"]:
        risk = {"risk_level": "hidden", "summary": "건강/보험 연계 리스크는 동의 범위 밖입니다."}

    add_trace(
        trace,
        "HealthInsuranceRiskAgent",
        "link_health_insurance_finance",
        {"policy": policy, "data_sources": ["health", "insurance", "transactions"]},
        risk,
    )
    return risk


def manager_wm_agent(data, trace, requester_id, parent_id):
    policy = policy_decision(data, requester_id, parent_id, "asset_detail", "family_wm")
    impact = manager_retirement_impact(data, parent_id)
    if policy["detail_allowed"]:
        result = impact
    elif policy["summary_allowed"]:
        result = {
            "saving_drop_band": impact["saving_drop_band"],
            "summary": impact["summary"],
            "redaction": "부모님 의료비 상세 금액과 계산값은 비공개 처리됨",
        }
    else:
        result = {"summary": "부모님 관련 재무 영향은 동의 범위 밖입니다."}

    add_trace(
        trace,
        "ManagerWMImpactAgent",
        "estimate_retirement_impact",
        {"policy": policy},
        result,
    )
    return result


def estate_tax_readiness_agent(data, trace, requester_id, parent_id):
    policy = policy_decision(data, requester_id, parent_id, "asset_detail", "family_wm")
    readiness = estate_tax_readiness(data, parent_id)
    if not policy["summary_allowed"] and not policy["alert_allowed"]:
        readiness = {
            "risk_level": "hidden",
            "summary": "상속/증여 준비 리스크는 부모님 동의 범위 밖이므로 공개하지 않습니다.",
            "risk_tags": [],
            "recommended_actions": ["부모님 본인 화면에서 공유 동의를 먼저 요청합니다."],
            "disclaimer": "세법 판단과 세액 계산은 대회 MVP 범위에서 확정 제공하지 않습니다.",
        }
    elif not policy["detail_allowed"]:
        readiness = {
            **readiness,
            "redaction": "상세 자산 금액과 상속인별 배분 정보는 비공개이며 리스크 요약만 제공합니다.",
        }

    add_trace(
        trace,
        "EstateTaxReadinessAgent",
        "triage_estate_and_gift_tax_readiness",
        {"policy": policy, "data_sources": ["assets", "estate_planning", "consents"]},
        readiness,
    )
    return readiness


def redact_advisor_handoff(handoff, policy):
    if not policy["summary_allowed"] and not policy["alert_allowed"] and not policy["detail_allowed"]:
        return {
            "subject_id": handoff["subject_id"],
            "policy": policy,
            "visible": False,
            "summary": "상담 배정과 상담 이력은 본인 동의 범위 밖이므로 공개하지 않습니다.",
            "next_action": "본인에게 상담 정보 공유 동의를 먼저 요청합니다.",
        }

    consultation = handoff.get("latest_consultation")
    advisor = handoff.get("advisor")
    result = {
        "subject_id": handoff["subject_id"],
        "policy": policy,
        "visible": True,
        "advisor": advisor,
        "assignment_reason": handoff.get("assignment_reason"),
        "handoff_rule": handoff.get("handoff_rule"),
        "summary": handoff["summary"],
        "next_action": handoff["next_action"],
    }
    if consultation:
        result["latest_consultation"] = {
            "id": consultation["id"],
            "date": consultation["date"],
            "channel": consultation["channel"],
            "topic": consultation["topic"],
            "summary": consultation["summary"],
            "next_action": consultation["next_action"],
            "privacy": consultation["privacy"],
        }
    if not policy["detail_allowed"]:
        result["redaction"] = "상담 원문, 계좌 상세, 구체 금액은 비공개이며 상담 주제와 다음 행동만 공유됩니다."
    return result


def bank_advisor_handoff_agent(data, trace, requester_id):
    subject_ids = ["parent_01", "admin_01", "child_20", "child_10"]
    handoffs = {}
    for subject_id in subject_ids:
        policy = policy_decision(data, requester_id, subject_id, "advisor_consultation", "family_support")
        handoffs[subject_id] = redact_advisor_handoff(advisor_handoff(data, subject_id), policy)

    visible = [item for item in handoffs.values() if item["visible"]]
    blocked = [subject_id for subject_id, item in handoffs.items() if not item["visible"]]
    add_trace(
        trace,
        "BankAdvisorHandoffAgent",
        "assign_and_retrieve_consultation_context",
        {
            "requester_id": requester_id,
            "subjects": subject_ids,
            "data_sources": ["bank_advisors", "advisor_assignments", "consultations", "consents"],
        },
        {
            "visible_subjects": [item["subject_id"] for item in visible],
            "blocked_subjects": blocked,
        },
        handoff_to="ConsentPrivacyGate",
    )
    return {
        "handoffs": handoffs,
        "summary": "전담 은행원 배정과 최근 상담 이력은 가족 구성원별 동의 범위에 맞춰 상담 주제와 다음 행동 중심으로 연결됩니다.",
    }


def adult_child_privacy_agent(data, trace, requester_id, child_id):
    policy = policy_decision(data, requester_id, child_id, "spending_detail", "family_wm")
    if policy["detail_allowed"]:
        message = "본인 소비내역은 본인 화면에서 확인할 수 있습니다. 가족에게 공유하려면 별도 동의 설정이 필요합니다."
        allowed = True
    else:
        message = adult_child_privacy_message()
        allowed = False
    add_trace(
        trace,
        "ConsentPrivacyGate",
        "block_adult_child_detail",
        policy,
        {"allowed": allowed, "message": message},
    )
    return {"policy": policy, "message": message}


def child_coach_agent(data, trace, requester_id, child_id):
    event = next(event for event in data["events"] if event["id"] == "evt_003")
    tx = transaction_by_id(data, event["related_tx_id"])
    policy = policy_decision(data, requester_id, child_id, "allowance_coaching", "education")
    if policy["summary_allowed"] or policy["alert_allowed"] or policy["detail_allowed"]:
        message = child_allowance_coaching(tx)
    else:
        message = "미성년 자녀 용돈 코칭은 보호자 또는 본인 동의 범위 밖이므로 공개하지 않습니다."

    add_trace(
        trace,
        "ChildFinanceCoachAgent",
        "allowance_coaching",
        {"policy": policy, "tx_category": tx["category"], "tx_amount_band": money_band(tx["amount"])},
        {"message": message},
    )
    return {"policy": policy, "message": message}


def reflection_agent(trace):
    content = (
        "이번 실행에서는 고령 부모의 의심 이체 이벤트를 보호자에게 알리되, "
        "정확한 금액과 수취인은 숨기는 운영 원칙을 장기 기억으로 강화했다."
    )
    reflection = append_reflection(content, [item["id"] for item in trace])
    add_trace(
        trace,
        "ReflectionAgent",
        "write_memory",
        {"trace_count": len(trace)},
        reflection,
        phase="reflect",
    )
    return reflection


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


def memory_security_gate(data, trace, requester_id, owner_id, memories):
    policy = policy_decision(data, requester_id, owner_id, "asset_detail", "family_wm")
    private_memories = [memory for memory in memories if memory.get("scope") == "private"]
    exposed_memories = []
    if policy["detail_allowed"]:
        exposed_memories = memories
    elif policy["summary_allowed"] or policy["alert_allowed"]:
        exposed_memories = [memory for memory in memories if memory.get("scope") != "private"]

    result = {
        "owner_id": owner_id,
        "requester_id": requester_id,
        "policy_scope": policy["scope"],
        "analysis_memory_ids": [memory["id"] for memory in memories],
        "response_memory_ids": [memory["id"] for memory in exposed_memories],
        "private_memory_used_for_analysis_count": len(private_memories),
        "private_memory_exposed_count": sum(1 for memory in exposed_memories if memory.get("scope") == "private"),
        "security_rule": "private memory may support risk analysis, but raw private memory is never returned unless requester is the owner.",
    }
    add_trace(
        trace,
        "MemorySecurityGate",
        "separate_analysis_memory_from_response_memory",
        {"policy": policy, "memory_ids": result["analysis_memory_ids"]},
        result,
        phase="guard",
        handoff_to="FamilyWMInsightAgent",
    )
    return result


def build_decision_summary(
    llm_plan,
    parent_alert,
    health_insurance,
    wm_impact,
    estate_tax,
    advisor_handoffs,
    adult_privacy,
    child_coach,
    memory_security,
):
    urgent_alerts = []
    if parent_alert["policy"]["alert_allowed"]:
        urgent_alerts.append(
            {
                "subject_id": "parent_01",
                "level": "high" if parent_alert["risk_score"] >= 0.75 else "medium",
                "reason": ", ".join(parent_alert["risk_reasons"]),
                "privacy_scope": parent_alert["policy"]["scope"],
            }
        )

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
            "risk_reasoning_source": parent_alert["llm_reasoning"]["source"],
            "priority_agents": llm_plan["priority_agents"],
            "risk_focus": llm_plan["risk_focus"],
            "communication_strategy": llm_plan["communication_strategy"],
        },
        "family_actions": [
            health_insurance["summary"],
            wm_impact["summary"],
            estate_tax["summary"],
            advisor_handoffs["summary"],
            child_coach["message"],
        ],
        "advisor_handoffs": [
            {
                "subject_id": subject_id,
                "visible": item["visible"],
                "advisor": item.get("advisor", {}).get("name") if item.get("advisor") else None,
                "next_action": item["next_action"],
                "scope": item["policy"]["scope"],
            }
            for subject_id, item in advisor_handoffs["handoffs"].items()
        ],
    }


def orchestrate(requester_id="admin_01"):
    data = load_demo_data()
    persona_seed_info = load_persona_seeds()
    trace = []
    lifecycle_routes = build_lifecycle_routes(data)

    add_trace(
        trace,
        "FamilyOrchestrator",
        "plan",
        {"requester_id": requester_id},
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
    llm_plan = gemma_planner_agent(data, trace, requester_id, lifecycle_routes, parent_memories)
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

    family_overview = family_wm_agent(data, trace, requester_id)
    parent_alert = parent_safety_agent(data, trace, requester_id, "parent_01")
    health_insurance = health_insurance_agent(data, trace, requester_id, "parent_01")
    wm_impact = manager_wm_agent(data, trace, requester_id, "parent_01")
    estate_tax = estate_tax_readiness_agent(data, trace, requester_id, "parent_01")
    advisor_handoffs = bank_advisor_handoff_agent(data, trace, requester_id)
    adult_privacy = adult_child_privacy_agent(data, trace, requester_id, "child_20")
    child_coach = child_coach_agent(data, trace, requester_id, "child_10")
    reflection = reflection_agent(trace)

    decision_summary = build_decision_summary(
        llm_plan,
        parent_alert,
        health_insurance,
        wm_impact,
        estate_tax,
        advisor_handoffs,
        adult_privacy,
        child_coach,
        memory_security,
    )

    return {
        "service": "우리 가족 안심금융 Agent",
        "model": GEMMA_MODEL,
        "llm_base_url": GEMMA_BASE_URL,
        "agent_framework": "custom_lightweight_orchestration",
        "agent_graph": AGENT_GRAPH,
        "execution_plan": EXECUTION_PLAN,
        "decision_summary": decision_summary,
        "answer": {
            "llm_brain": llm_plan["communication_strategy"],
            "family_wm_overview": family_overview["summary"],
            "guardian_alert": parent_alert["guardian_alert"],
            "health_insurance_risk": health_insurance["summary"],
            "manager_wm_summary": wm_impact["summary"],
            "estate_tax_readiness": estate_tax["summary"],
            "advisor_handoff": advisor_handoffs["summary"],
            "adult_child_privacy": adult_privacy["message"],
            "teen_coaching": child_coach["message"],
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
            "family_overview": family_overview,
            "memory_security": memory_security,
            "parent_alert": parent_alert,
            "health_insurance": health_insurance,
            "wm_impact": wm_impact,
            "estate_tax": estate_tax,
            "advisor_handoffs": advisor_handoffs,
            "adult_privacy": adult_privacy,
            "child_coach": child_coach,
        },
        "trace": trace,
    }
