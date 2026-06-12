"""장기기억(Long-term Memory) 저장소.

계층 구성 (참고: CrewAI memory 모듈, Letta/MemGPT 계층 메모리, Generative Agents memory stream):
- 에피소드 기억: ReflectionAgent가 남기는 실행 교훈 → runtime/memory_runtime.json (최근 50개 유지)
- 개인 장기 기억: 구성원별 memories → relevant_memories()로 중요도순 회수
- 절차 기억: memory/playbook.py — 반복 이상거래 패턴 학습
- 노출 통제: gates/memory_gate.py — 분석용 기억과 응답 노출용 기억을 분리
"""
import json
from pathlib import Path

from src.core.config import RUNTIME_MEMORY_PATH
from src.core.data_store import read_json, write_json


MAX_REFLECTIONS = 50  # 장기기억 무한 증식 방지 (최근 N개 유지)


def load_runtime_memory(path=RUNTIME_MEMORY_PATH):
    if not Path(path).exists():
        return {"reflections": []}
    try:
        memory = read_json(path)
    except (json.JSONDecodeError, OSError):
        return {"reflections": []}
    if not isinstance(memory, dict) or not isinstance(memory.get("reflections"), list):
        return {"reflections": []}
    return memory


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
    runtime_memory["reflections"] = runtime_memory["reflections"][-MAX_REFLECTIONS:]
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
