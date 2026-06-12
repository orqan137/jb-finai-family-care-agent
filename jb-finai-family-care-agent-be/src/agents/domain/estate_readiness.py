"""EstateTaxReadinessAgent — 상속/증여를 세액 확정이 아니라 준비 리스크 관점에서 점검한다."""
from src.core.policy import policy_decision
from src.core.trace import add_trace
from src.tools.financial_tools import estate_tax_readiness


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
