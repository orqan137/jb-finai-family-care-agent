"""LLM 경로 검증 스크립트 (모델 중립).

사용:
    cd jb-finai-family-care-agent-be
    python scripts_check_llm_path.py

확인 항목:
1. LLM 서버 연결 (/v1/models) — Gemma든 DeepSeek이든 OpenAI 호환이면 동일
2. 질의 기반 planner 실행 제어 (controlled_by == LLMPlannerAgent)
3. 위험 해석/Reflection의 LLM 사용 여부
"""
import json
import sys
import urllib.request

from src.orchestrator import orchestrate
from src.core.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL


def check_server():
    try:
        request = urllib.request.Request(f"{LLM_BASE_URL}/models")
        if LLM_API_KEY:
            request.add_header("Authorization", f"Bearer {LLM_API_KEY}")
        with urllib.request.urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
        ids = [m.get("id") for m in payload.get("data", [])]
        print(f"[1] LLM 서버 연결: OK ({LLM_BASE_URL})")
        print(f"    모델 목록: {ids}")
        if LLM_MODEL not in ids:
            print(f"    !! 경고: 설정된 LLM_MODEL '{LLM_MODEL}'이 서버 목록에 없습니다. .env를 확인하세요.")
        return True
    except Exception as exc:  # noqa: BLE001
        print(f"[1] LLM 서버 연결 실패: {exc}")
        return False


def check_planner_control():
    query = "부모님 계좌 이상거래만 확인해줘"
    result = orchestrate("admin_01", query=query)
    execution = result["decision_summary"]["execution"]
    plan = result["artifacts"]["llm_plan"]
    print(f"\n[2] 질의: {query}")
    print(f"    model          : {result['model']}")
    print(f"    planner_source : {plan['source']}")
    print(f"    controlled_by  : {execution['controlled_by']}")
    print(f"    executed_agents: {execution['executed_agents']}")
    print(f"    skipped_agents : {execution['skipped_agents']}")
    print(f"\n[3] risk_reasoning_source: {result['decision_summary']['llm_brain']['risk_reasoning_source']}")
    reflection = result["answer"]["reflection"]
    print(f"    reflection: {reflection[:80]}")
    if "agent_reply" in result["answer"]:
        print(f"    agent_reply: {result['answer']['agent_reply'][:100]}")

    ok = execution["controlled_by"] == "LLMPlannerAgent"
    print(f"\n결과: {'PASS - LLM planner가 실행을 제어하고 있습니다.' if ok else 'FALLBACK - LLM 응답을 못 받아 전체 실행으로 동작했습니다. 서버/모델명을 확인하세요.'}")
    return ok


if __name__ == "__main__":
    server_ok = check_server()
    planner_ok = check_planner_control()
    sys.exit(0 if (server_ok and planner_ok) else 1)
