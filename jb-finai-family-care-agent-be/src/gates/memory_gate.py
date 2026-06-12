"""MemorySecurityGate — 장기 메모리를 분석용과 응답 노출용으로 분리하는 고정 gate."""
from src.core.policy import policy_decision
from src.core.trace import add_trace


def memory_security_gate(data, trace, requester_id, owner_id, memories):
    policy = policy_decision(data, requester_id, owner_id, "asset_detail", "family_wm")
    private_memories = [memory for memory in memories if memory.get("scope") == "private"]
    exposed_memories = []
    if policy["detail_allowed"]:
        exposed_memories = memories
    elif policy["summary_allowed"] or policy["alert_allowed"]:
        exposed_memories = [memory for memory in memories if memory.get("scope") != "private"]

    result = {
        "owner_id": owner_id,
        "requester_id": requester_id,
        "policy_scope": policy["scope"],
        "analysis_memory_ids": [memory["id"] for memory in memories],
        "response_memory_ids": [memory["id"] for memory in exposed_memories],
        "private_memory_used_for_analysis_count": len(private_memories),
        "private_memory_exposed_count": sum(1 for memory in exposed_memories if memory.get("scope") == "private"),
        "security_rule": "private memory may support risk analysis, but raw private memory is never returned unless requester is the owner.",
    }
    add_trace(
        trace,
        "MemorySecurityGate",
        "separate_analysis_memory_from_response_memory",
        {"policy": policy, "memory_ids": result["analysis_memory_ids"]},
        result,
        phase="guard",
        handoff_to="FamilyWMInsightAgent",
    )
    return result
