"""ReflectionAgent — 이번 실행에서 다음 상담에 재사용할 장기 메모리를 기록한다."""
from src.core import llm_client
from src.memory.skills import append_memory_md
from src.memory.store import append_reflection
from src.core.trace import add_trace


def reflection_agent(trace, llm_plan=None, executed=None, skipped=None, query=None):
    fallback = (
        "이번 실행에서는 고령 부모의 의심 이체 이벤트를 보호자에게 알리되, "
        "정확한 금액과 수취인은 숨기는 운영 원칙을 장기 기억으로 강화했다."
    )
    run_summary = {
        "query": query or "가족 전체 금융 케어 정기 점검",
        "executed_agents": executed or [],
        "skipped_agents": skipped or [],
        "risk_focus": (llm_plan or {}).get("risk_focus", []),
        "key_actions": [item["action"] for item in trace if item["phase"] in {"reason", "guard"}],
    }
    content, source = llm_client.call_llm(
        "다음 실행 요약을 보고, 다음 상담에서 재사용할 운영 원칙 한 문장을 한국어로 작성하라. "
        "구체 금액·수취인·계좌는 쓰지 마라.",
        str(run_summary),
        fallback,
        max_tokens=160,
    )
    reflection = append_reflection(content, [item["id"] for item in trace])
    reflection["source"] = source
    reflection["memory_md"] = append_memory_md(content)["status"]
    add_trace(
        trace,
        "ReflectionAgent",
        "write_memory",
        {"trace_count": len(trace)},
        reflection,
        phase="reflect",
    )
    return reflection
