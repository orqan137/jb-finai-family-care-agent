"""ConsentPrivacyGate — 가족 간 정보 공개 범위를 판정하는 고정 gate (planner가 생략 불가)."""
from src.core.policy import policy_decision
from src.core.trace import add_trace
from src.tools.financial_tools import adult_child_privacy_message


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
