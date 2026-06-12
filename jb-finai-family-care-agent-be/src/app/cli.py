import json
from pathlib import Path

from src.orchestrator import orchestrate


def print_section(title, body):
    print(f"\n## {title}")
    print(body)


def run_demo(save_path=None, show_json=False):
    result = orchestrate()

    print("# 우리 가족 안심금융 Agent MVP")
    print_section("Agent 최종 응답", result["answer"]["agent_reply"])
    print_section("LLM 판단 요약", result["answer"]["llm_brain"])
    print_section("통합 WM 요약", result["answer"]["family_wm_overview"])
    print_section("보호자 알림", result["answer"]["guardian_alert"])
    print_section("건강/보험 리스크", result["answer"]["health_insurance_risk"])
    print_section("관리자 WM 요약", result["answer"]["manager_wm_summary"])
    print_section("상속/증여 준비", result["answer"]["estate_tax_readiness"])
    print_section("은행원 Handoff", result["answer"]["advisor_handoff"])
    print_section("성인 자녀 프라이버시", result["answer"]["adult_child_privacy"])
    print_section("10대 자녀 코칭", result["answer"]["teen_coaching"])
    print_section("패턴 학습", result["answer"]["pattern_learning"])
    print_section("Reflection Memory", result["answer"]["reflection"])

    print("\n## Agent Trace")
    for item in result["trace"]:
        handoff = f" -> {item['handoff_to']}" if item.get("handoff_to") else ""
        print(f"- {item['id']} | {item['phase']} | {item['agent']} | {item['action']}{handoff}")

    if save_path:
        path = Path(save_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\nSaved: {path}")

    if show_json:
        print("\n## JSON")
        print(json.dumps(result, ensure_ascii=False, indent=2))
