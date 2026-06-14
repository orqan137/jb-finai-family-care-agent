"""Agent 레지스트리 — planner가 선택할 수 있는 도메인 agent 목록.

새 agent 추가 = agents/에 모듈 작성 후 이 레지스트리에 항목 1개 추가.
  result_key   : artifacts/results 저장 키
  answer_key   : answer 카드 키 (FE 카드와 1:1)
  answer_field : agent 결과에서 카드 텍스트로 쓰는 필드
  run          : 실행 함수 (data, trace, requester_id)
"""
from src.agents.domain.advisor_handoff import bank_advisor_handoff_agent
from src.agents.domain.child_coach import child_coach_agent
from src.agents.domain.estate_readiness import estate_tax_readiness_agent
from src.agents.domain.family_insight import family_wm_agent
from src.agents.domain.health_insurance import health_insurance_agent
from src.agents.domain.manager_impact import manager_wm_agent
from src.agents.domain.parent_safety import parent_safety_agent
from src.agents.domain.young_adult_lifecycle import young_adult_lifecycle_agent


SKIPPED_ANSWER = "LLMPlannerAgent가 이번 질의의 우선순위에서 제외해 실행하지 않았습니다."

AGENT_REGISTRY = {
    "FamilyWMInsightAgent": {
        "result_key": "family_overview",
        "answer_key": "family_wm_overview",
        "answer_field": "summary",
        "run": lambda data, trace, requester_id: family_wm_agent(data, trace, requester_id),
    },
    "ParentSafetyAgent": {
        "result_key": "parent_alert",
        "answer_key": "guardian_alert",
        "answer_field": "guardian_alert",
        "run": lambda data, trace, requester_id: parent_safety_agent(data, trace, requester_id, "parent_01"),
    },
    "HealthInsuranceRiskAgent": {
        "result_key": "health_insurance",
        "answer_key": "health_insurance_risk",
        "answer_field": "summary",
        "run": lambda data, trace, requester_id: health_insurance_agent(data, trace, requester_id, "parent_01"),
    },
    "ManagerWMImpactAgent": {
        "result_key": "wm_impact",
        "answer_key": "manager_wm_summary",
        "answer_field": "summary",
        "run": lambda data, trace, requester_id: manager_wm_agent(data, trace, requester_id, "parent_01"),
    },
    "EstateTaxReadinessAgent": {
        "result_key": "estate_tax",
        "answer_key": "estate_tax_readiness",
        "answer_field": "summary",
        "run": lambda data, trace, requester_id: estate_tax_readiness_agent(data, trace, requester_id, "parent_01"),
    },
    "BankAdvisorHandoffAgent": {
        "result_key": "advisor_handoffs",
        "answer_key": "advisor_handoff",
        "answer_field": "summary",
        "run": lambda data, trace, requester_id: bank_advisor_handoff_agent(data, trace, requester_id),
    },
    "YoungAdultLifecycleAgent": {
        "result_key": "young_adult_lifecycle",
        "answer_key": "young_adult_lifecycle",
        "answer_field": "summary",
        "run": lambda data, trace, requester_id: young_adult_lifecycle_agent(data, trace, requester_id, "child_20"),
    },
    "ChildFinanceCoachAgent": {
        "result_key": "child_coach",
        "answer_key": "teen_coaching",
        "answer_field": "message",
        "run": lambda data, trace, requester_id: child_coach_agent(data, trace, requester_id, "child_10"),
    },
}

RUNNABLE_AGENTS = list(AGENT_REGISTRY)
