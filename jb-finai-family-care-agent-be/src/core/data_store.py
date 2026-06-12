"""데이터 IO — JSON 읽기/쓰기와 데모 데이터 조회만 담당한다 (기억 관리는 src/memory/)."""
import json
from pathlib import Path

from src.core.config import DEMO_DATA_PATH, PERSONA_SEED_PATH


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


def member_by_id(data, member_id):
    member = next((member for member in data["family"] if member["id"] == member_id), None)
    if member is None:
        raise ValueError(f"알 수 없는 가족 구성원 ID: {member_id}")
    return member


def find_event(data, subject_id, event_type):
    return next(
        (event for event in data.get("events", []) if event["subject_id"] == subject_id and event["type"] == event_type),
        None,
    )
