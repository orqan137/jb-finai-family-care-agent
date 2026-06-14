"""LLMResponderAgent — gate를 통과한 카드 결과만 읽고 질의에 대한 최종 응답을 합성한다.

원문 거래/메모리/자산 상세는 절대 입력에 넣지 않는다 — 이미 각 agent의
ConsentPrivacyGate 단계에서 마스킹된 요약만 사용한다.
"""
from src.agents.registry import SKIPPED_ANSWER
from src.core import llm_client
from src.core.data_store import member_by_id
from src.core.trace import add_trace


def llm_responder_agent(data, trace, requester_id, query, llm_plan, gated_answers, executed, skipped):
    requester = member_by_id(data, requester_id)
    effective_query = query or "가족 전체 금융 케어 정기 점검"
    key_answers = {key: text for key, text in gated_answers.items() if text and text != SKIPPED_ANSWER}
    fallback = (
        f"'{effective_query}' 요청에 대한 핵심 결과입니다. "
        + "가족에게 다 말하지 않아도 위험은 혼자 떠안지 않도록, 동의 범위 안에서 확인 가능한 조치부터 제안합니다. "
        + " ".join(list(key_answers.values())[:3])
    )
    context = {
        "query": effective_query,
        "requester_role": requester["role"],
        "intervention_style": requester["intervention_style"],
        "communication_strategy": llm_plan.get("communication_strategy", ""),
        "gated_results": key_answers,
        "skipped_agents": skipped,
    }
    reply, source = llm_client.call_llm(
        "다음은 동의/마스킹 gate를 통과한 결과 요약이다. 요청자의 질의에 직접 답하는 "
        "최종 한국어 응답을 3~5문장으로 작성하라. 위 요약에 없는 금액·수취인·계좌 정보를 "
        "만들어내지 말고, 가족에게 다 말하지 않아도 위험은 혼자 떠안지 않게 한다는 관점에서 "
        "본인 확인, 동의 요청, 전담 은행원 상담 같은 필요한 다음 행동을 마지막에 한 문장으로 제안하라.",
        str(context),
        fallback,
        max_tokens=420,
    )
    result = {"reply": reply, "source": source}
    add_trace(
        trace,
        "LLMResponderAgent",
        "compose_final_reply_from_gated_results",
        {"query": effective_query, "input_keys": list(key_answers.keys()), "executed_agents": executed},
        {"source": source, "reply_preview": reply[:80]},
        phase="respond",
        handoff_to="ReflectionAgent",
    )
    return result
