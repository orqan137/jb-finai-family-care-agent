"""YoungAdultLifecycleAgent — 20대 자녀의 자취비·군적금·전역 목돈을 생애전환 관점으로 점검한다."""
from src.core.policy import policy_decision
from src.core.trace import add_trace
from src.tools.financial_tools import asset_amount_band, money_band, young_adult_lifecycle_profile


def young_adult_lifecycle_agent(data, trace, requester_id, young_adult_id):
    policy = policy_decision(data, requester_id, young_adult_id, "young_adult_finance", "lifecycle_care")
    profile = young_adult_lifecycle_profile(data, young_adult_id)

    if not policy["summary_allowed"] and not policy["alert_allowed"] and not policy["detail_allowed"]:
        result = {
            "policy": policy,
            "visible": False,
            "stage_tags": profile["stage_tags"],
            "summary": "성인 자녀의 자취비, 아르바이트 수입, 군적금, 전역 목돈 상세는 본인 동의 전 비공개입니다. 가족 관리자는 동의 요청과 상담 연결만 진행할 수 있습니다.",
            "risk_tags": ["성인 자녀 금융정보 동의 필요"],
            "recommended_actions": ["성인 자녀에게 자취비·군적금 점검 리포트 공유 동의를 요청합니다."],
        }
    else:
        result = {
            "policy": policy,
            "visible": True,
            **profile,
            "fixed_cost_band": money_band(profile["fixed_cost"]),
            "military_savings_band": asset_amount_band(profile["military_savings"]),
        }

    add_trace(
        trace,
        "YoungAdultLifecycleAgent",
        "analyze_rent_utilities_part_time_and_military_savings",
        {
            "requester_id": requester_id,
            "subject_id": young_adult_id,
            "policy": policy,
            "data_sources": ["transactions", "assets", "consents"],
        },
        {
            "visible": result["visible"],
            "stage_tags": result["stage_tags"],
            "risk_tags": result["risk_tags"],
        },
        handoff_to="ConsentPrivacyGate",
    )
    return result
