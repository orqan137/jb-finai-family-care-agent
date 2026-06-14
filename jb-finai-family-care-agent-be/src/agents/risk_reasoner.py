"""LLMRiskReasoningAgent — tool 관찰값과 동의 범위를 근거로 위험 해석·알림 대상·다음 행동을 판단한다."""
from src.core import llm_client
from src.core.trace import add_trace


RISK_REASONING_FALLBACK = {
    "urgency_level": "high",
    "reasoning": "고액, 신규 수취인, 문자 링크 유입이 함께 관찰되어 즉시 확인이 필요합니다.",
    "notify_target": "guardian_or_owner",
    "next_action": "본인 확인, 이체 중단 확인, 전담 은행원 상담 연결을 진행합니다.",
    "explanation_style": "쉬운 말, 짧은 문장, 민감정보 최소 노출",
    "privacy_constraints": "상세 금액과 수취인은 동의 범위 밖이면 공개하지 않습니다.",
    "customer_message": "보호자님, 최근 부모님 계좌에서 의심 이체 시도가 감지되었습니다. 상세 금액과 수취인은 비공개이며, 가족에게 다 말하지 않아도 먼저 본인 확인과 전담 은행원 상담으로 해결할 수 있게 안내하겠습니다.",
}


def llm_risk_reasoning_agent(data, trace, requester_id, parent_id, tx, score, reasons, policy, redacted_tx):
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
            "LLMRiskReasoningAgent",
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
            "Service motto: 가족에게 다 말하지 않아도, 위험은 혼자 떠안지 않게.",
        ],
    }
    reasoning, source = llm_client.call_llm_json(
        "Interpret this elder fraud observation and decide urgency, notify target, next action, and a short Korean customer_message. "
        "Keep private details masked unless policy allows disclosure, and prefer owner confirmation or bank advisor handoff before broad family disclosure.",
        context,
        RISK_REASONING_FALLBACK,
    )
    result = {**reasoning, "source": source}
    add_trace(
        trace,
        "LLMRiskReasoningAgent",
        "interpret_tool_observation",
        context,
        result,
        phase="reason",
        handoff_to="ConsentPrivacyGate",
    )
    return result
