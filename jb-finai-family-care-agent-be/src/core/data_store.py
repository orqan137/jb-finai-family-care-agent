import json
from pathlib import Path

from src.core.config import DEMO_DATA_PATH, PERSONA_SEED_PATH, RUNTIME_MEMORY_PATH


def read_json(path):
    with Path(path).open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def load_demo_data(path=DEMO_DATA_PATH):
    return read_json(path)


def load_persona_seeds(path=PERSONA_SEED_PATH):
    if not Path(path).exists():
        return {"bucket_counts": {}, "seeds": []}
    return read_json(path)


def load_runtime_memory(path=RUNTIME_MEMORY_PATH):
    if not Path(path).exists():
        return {"reflections": []}
    return read_json(path)


def save_runtime_memory(runtime_memory, path=RUNTIME_MEMORY_PATH):
    write_json(path, runtime_memory)


def append_reflection(content, trace_ids):
    runtime_memory = load_runtime_memory()
    reflection = {
        "id": f"reflection_{len(runtime_memory['reflections']) + 1:03d}",
        "type": "reflection",
        "content": content,
        "trace_ids": trace_ids,
    }
    runtime_memory["reflections"].append(reflection)
    save_runtime_memory(runtime_memory)
    return reflection


def relevant_memories(data, owner_id, include_private=False):
    memories = []
    for item in data.get("memories", []):
        if item["owner_id"] != owner_id:
            continue
        if item["scope"] == "private" and not include_private:
            continue
        memories.append(item)
    return sorted(memories, key=lambda item: item.get("importance", 0), reverse=True)
