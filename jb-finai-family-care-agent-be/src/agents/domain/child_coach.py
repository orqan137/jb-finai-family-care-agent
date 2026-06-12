"""ChildFinanceCoachAgent — 미성년 자녀에게 용돈 기반 금융교육 메시지를 제공한다."""
from src.core.data_store import find_event
from src.core.policy import policy_decision
from src.core.trace import add_trace
from src.tools.financial_tools import child_allowance_coaching, money_band, transaction_by_id


def child_coach_agent(data, trace, requester_id, child_id):
    event = find_event(data, child_id, "allowance_coaching")
    policy = policy_decision(data, requester_id, child_id, "allowance_coaching", "education")
    tx = transaction_by_id(data, event["related_tx_id"]) if event else None
    if tx is None:
        message = "이번 주 용돈 사용에 특이 신호가 없어 코칭 미션 없이 칭찬 메시지만 전달합니다."
        add_trace(
            trace,
            "ChildFinanceCoachAgent",
            "no_allowance_event_detected",
            {"policy": policy, "subject_id": child_id},
            {"message": message},
        )
        return {"policy": policy, "message": message}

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
