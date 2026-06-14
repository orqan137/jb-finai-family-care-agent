"""ParentSafetyAgent — 고령 부모의 이상거래를 탐지하고, LLM 위험 해석과 플레이북 학습을 연결한다."""
from src.agents.risk_reasoner import RISK_REASONING_FALLBACK, llm_risk_reasoning_agent
from src.core.data_store import find_event
from src.core.policy import policy_decision, redact_transaction
from src.core.trace import add_trace
from src.memory.playbook import pattern_boost, record_fraud_pattern
from src.memory.skills import maybe_promote_playbook
from src.tools.financial_tools import fraud_score, transaction_by_id


def parent_safety_agent(data, trace, requester_id, parent_id):
    event = find_event(data, parent_id, "fraud_risk")
    policy = policy_decision(data, requester_id, parent_id, "fraud_alert", "guardian_safety")
    tx = transaction_by_id(data, event["related_tx_id"]) if event else None
    if tx is None:
        result = {
            "risk_score": 0.0,
            "risk_reasons": [],
            "policy": policy,
            "redacted_transaction": None,
            "llm_reasoning": {"source": "no_event"},
            "guardian_alert": "최근 부모님 계좌에서 이상거래 신호가 감지되지 않았습니다.",
            "message_source": "no_event",
        }
        add_trace(
            trace,
            "ParentSafetyAgent",
            "no_fraud_event_detected",
            {"subject_id": parent_id},
            {"risk_level": "none"},
        )
        return result

    score, reasons = fraud_score(tx)

    # 학습된 플레이북과 같은 패턴이면 위험 가중치를 더한다 (결정적, 상한 0.15)
    boost, boost_note, _known_pattern = pattern_boost(tx)
    if boost_note:
        score = min(score + boost, 1.0)
        reasons = reasons + [boost_note]

    redacted_tx = redact_transaction(tx, policy["scope"])

    add_trace(
        trace,
        "ParentSafetyAgent",
        "fraud_score",
        {"tx_id": tx["id"], "reasons": reasons, "score": score},
        {"risk_level": "high" if score >= 0.75 else "medium"},
        handoff_to="LLMRiskReasoningAgent",
    )
    llm_reasoning = llm_risk_reasoning_agent(data, trace, requester_id, parent_id, tx, score, reasons, policy, redacted_tx)

    message = llm_reasoning.get("customer_message", RISK_REASONING_FALLBACK["customer_message"])
    source = llm_reasoning["source"]

    # 이번에 관찰한 패턴을 플레이북에 학습 (신규 생성 또는 누적 강화)
    playbook = record_fraud_pattern(tx, reasons, score, llm_reasoning.get("next_action"))
    add_trace(
        trace,
        "PlaybookMemoryDistillation",
        "learn_fraud_pattern",
        {"signature": playbook["signature"], "known_before": bool(boost_note)},
        {"occurrence_count": playbook["occurrence_count"], "update_status": playbook["update_status"]},
        phase="learn",
    )

    # 임계치(3회) 이상 검증된 패턴은 Hermes식 SKILL.md로 승격
    skill = maybe_promote_playbook(playbook)
    if skill and skill["status"] == "promoted":
        add_trace(
            trace,
            "PlaybookMemoryDistillation",
            "promote_pattern_to_skill_md",
            {"signature": playbook["signature"], "threshold_reached": True},
            {"skill": skill["name"], "path": skill["path"]},
            phase="learn",
        )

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
        "playbook": {
            "id": playbook["id"],
            "signature": playbook["signature"],
            "occurrence_count": playbook["occurrence_count"],
            "update_status": playbook["update_status"],
            "recommended_actions": playbook["recommended_actions"],
            "skill_promotion": (skill or {}).get("status"),
        },
    }
