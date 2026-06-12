"""BankAdvisorHandoffAgent — 가족 구성원별 전담 은행원과 상담 이력을 동의 범위 안에서 연결한다."""
from src.core.policy import policy_decision
from src.core.trace import add_trace
from src.tools.financial_tools import advisor_handoff


def redact_advisor_handoff(handoff, policy):
    if not policy["summary_allowed"] and not policy["alert_allowed"] and not policy["detail_allowed"]:
        return {
            "subject_id": handoff["subject_id"],
            "policy": policy,
            "visible": False,
            "summary": "상담 배정과 상담 이력은 본인 동의 범위 밖이므로 공개하지 않습니다.",
            "next_action": "본인에게 상담 정보 공유 동의를 먼저 요청합니다.",
        }

    consultation = handoff.get("latest_consultation")
    advisor = handoff.get("advisor")
    result = {
        "subject_id": handoff["subject_id"],
        "policy": policy,
        "visible": True,
        "advisor": advisor,
        "assignment_reason": handoff.get("assignment_reason"),
        "handoff_rule": handoff.get("handoff_rule"),
        "summary": handoff["summary"],
        "next_action": handoff["next_action"],
    }
    if consultation:
        result["latest_consultation"] = {
            "id": consultation["id"],
            "date": consultation["date"],
            "channel": consultation["channel"],
            "topic": consultation["topic"],
            "summary": consultation["summary"],
            "next_action": consultation["next_action"],
            "privacy": consultation["privacy"],
        }
    if not policy["detail_allowed"]:
        result["redaction"] = "상담 원문, 계좌 상세, 구체 금액은 비공개이며 상담 주제와 다음 행동만 공유됩니다."
    return result


def bank_advisor_handoff_agent(data, trace, requester_id):
    subject_ids = ["parent_01", "admin_01", "child_20", "child_10"]
    handoffs = {}
    for subject_id in subject_ids:
        policy = policy_decision(data, requester_id, subject_id, "advisor_consultation", "family_support")
        handoffs[subject_id] = redact_advisor_handoff(advisor_handoff(data, subject_id), policy)

    visible = [item for item in handoffs.values() if item["visible"]]
    blocked = [subject_id for subject_id, item in handoffs.items() if not item["visible"]]
    add_trace(
        trace,
        "BankAdvisorHandoffAgent",
        "assign_and_retrieve_consultation_context",
        {
            "requester_id": requester_id,
            "subjects": subject_ids,
            "data_sources": ["bank_advisors", "advisor_assignments", "consultations", "consents"],
        },
        {
            "visible_subjects": [item["subject_id"] for item in visible],
            "blocked_subjects": blocked,
        },
        handoff_to="ConsentPrivacyGate",
    )
    return {
        "handoffs": handoffs,
        "summary": "전담 은행원 배정과 최근 상담 이력은 가족 구성원별 동의 범위에 맞춰 상담 주제와 다음 행동 중심으로 연결됩니다.",
    }
