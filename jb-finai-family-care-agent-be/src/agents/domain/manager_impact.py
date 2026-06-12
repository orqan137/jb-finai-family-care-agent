"""ManagerWMImpactAgent — 부모 부양이 관리자 은퇴 준비에 미치는 영향을 요약한다."""
from src.core.policy import policy_decision
from src.core.trace import add_trace
from src.tools.financial_tools import manager_retirement_impact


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
