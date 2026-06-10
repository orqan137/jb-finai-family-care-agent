def add_trace(trace, agent, action, observation, result, phase="act", handoff_to=None):
    item = {
        "id": f"trace_{len(trace) + 1:03d}",
        "phase": phase,
        "agent": agent,
        "action": action,
        "observation": observation,
        "result": result,
    }
    if handoff_to:
        item["handoff_to"] = handoff_to
    trace.append(item)
    return item
