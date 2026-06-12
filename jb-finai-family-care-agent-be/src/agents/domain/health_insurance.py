"""HealthInsuranceRiskAgent — 건강/보험 데이터를 금융 부담 리스크로 연결한다."""
from src.core.policy import policy_decision
from src.core.trace import add_trace
from src.tools.financial_tools import health_insurance_risk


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
