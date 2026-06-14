"""LLMPlannerAgent — 질의·요청자 맥락·이벤트를 읽고 이번에 실행할 agent와 우선순위를 선택한다."""
from src.agents.registry import RUNNABLE_AGENTS
from src.core import llm_client
from src.core.data_store import member_by_id
from src.memory.playbook import relevant_playbooks
from src.memory.skills import load_skills
from src.core.trace import add_trace


LLM_PLANNER_FALLBACK = {
    "intent": "family_financial_care",
    "priority_agents": list(RUNNABLE_AGENTS),
    "risk_focus": ["elder_fraud", "privacy_minimization", "advisor_handoff"],
    "communication_strategy": "요청자에게 필요한 위험 신호와 다음 행동만 짧게 안내한다.",
    "privacy_assumption": "가족이라도 상세 자산·거래·상담 원문은 본인 동의 전 비공개로 둔다.",
    "human_handoff": "고위험 이상거래와 세무/투자 판단은 전담 은행원 또는 전문가 상담으로 넘긴다.",
}


def llm_planner_agent(data, trace, requester_id, lifecycle_routes, memories, query=None):
    requester = member_by_id(data, requester_id)
    context = {
        "query": query or "가족 전체 금융 케어 정기 점검",
        "requester": {
            "id": requester["id"],
            "role": requester["role"],
            "life_stage": requester["life_stage"],
            "intervention_style": requester["intervention_style"],
        },
        "family_routes": lifecycle_routes,
        "events": [
            # planner에는 이벤트 유형 태그만 전달한다 (서술 원문은 LLM 입력에서 제외)
            {"id": event["id"], "subject_id": event["subject_id"], "type": event["type"]}
            for event in data.get("events", [])
        ],
        "memory_tags": [tag for memory in memories for tag in memory.get("tags", [])],
        "known_playbooks": relevant_playbooks(query),
        "known_skills": load_skills()[:3],
        "available_agents": list(RUNNABLE_AGENTS),
        "constraints": [
            "priority_agents must be an ordered subset of available_agents; the orchestrator will execute ONLY the agents you select, in that order.",
            "If the query is broad or a routine full check, select all available_agents.",
            "If the query targets a specific concern, select only the agents needed to answer it.",
            "If the query asks about 상담, 상담 내역, 은행원, 예약, or 전담 담당자, include BankAdvisorHandoffAgent.",
            "If the query asks about 20대, 청년, 자취, 월세, 공과금, 군적금, 장병월급, 전역 목돈, or 아르바이트, include YoungAdultLifecycleAgent.",
            "Do not expose private memory in the response.",
            "Do not provide exact tax calculation or investment product recommendation.",
            "Use bank advisor handoff for high-risk or regulated actions.",
        ],
    }
    plan, source = llm_client.call_llm_json(
        "Plan this family financial care agent run: choose which agents to execute for the query, in priority order, plus risk focus and communication strategy.",
        context,
        LLM_PLANNER_FALLBACK,
    )
    result = {**plan, "source": source}
    # planner 출력 검증: 등록된 agent만, 순서 유지, 비어 있으면 전체 실행으로 복구
    valid_agents = [name for name in result.get("priority_agents", []) if name in RUNNABLE_AGENTS]
    result["priority_agents"] = valid_agents or list(RUNNABLE_AGENTS)
    add_trace(
        trace,
        "LLMPlannerAgent",
        "reason_about_execution_focus",
        context,
        result,
        phase="reason",
        handoff_to="MemoryRouter",
    )
    return result
