"""절차 기억(Procedural Memory) — 반복 이상거래/공격 패턴 학습 플레이북.

목적: 한 번 처리한 이상거래·취약 공격 패턴을 비식별 특징으로 누적 저장해,
같은 패턴이 재발하면 (1) 위험 점수를 가중하고 (2) planner에 사전 지식으로
주입해 점점 더 잘 대응하게 만든다.

학술적 근거 (자세한 정리는 paper/playbook_memory_design.md):
- Voyager의 skill library: 검증된 해결 절차를 재사용 가능한 단위로 저장
- Reflexion / ExpeL: 에피소드 경험을 언어적 인사이트로 증류해 다음 실행 개선
- 사례기반추론(CBR, Aamodt & Plaza 1994): 해결 사례 저장 → 유사 사례 검색 → 재적용

프라이버시 규칙 (금융 도메인 커스터마이징):
- 패턴에는 금액 밴드·채널·불리언 특징만 저장한다. 금액 원문, 수취인,
  계좌, 메모 원문은 절대 저장하지 않는다.
- 패턴은 비식별이므로 scope=family_shared 로 가족 보호에 공유 가능하다.
"""
import datetime
import json
from pathlib import Path

from src.core import config
from src.core.data_store import read_json, write_json


DEFAULT_ACTIONS = [
    "본인 확인 및 이체 중단 확인",
    "전담 은행원 상담 연결",
    "유사 수법 주의 안내를 가족 보호자에게 공유",
]


def _path(path=None):
    return Path(path) if path else Path(config.PLAYBOOK_PATH)


def load_playbooks(path=None):
    p = _path(path)
    if not p.exists():
        return {"playbooks": []}
    try:
        book = read_json(p)
    except (json.JSONDecodeError, OSError):
        # 손상된 파일은 학습을 잠시 잃을 뿐, 실행은 계속되어야 한다
        return {"playbooks": []}
    if not isinstance(book, dict) or not isinstance(book.get("playbooks"), list):
        return {"playbooks": []}
    return book


def _amount_band_token(amount):
    if amount >= 1_000_000:
        return "high_amount"
    if amount >= 100_000:
        return "mid_amount"
    return "low_amount"


def pattern_signature(tx):
    """거래에서 비식별 패턴 서명을 만든다. 원문 정보는 포함하지 않는다."""
    memo = tx.get("memo", "")
    features = [
        tx.get("category", "unknown"),
        "new_recipient" if tx.get("is_new_recipient") else "known_recipient",
        "sms_link_origin" if ("문자" in memo or "링크" in memo) else "no_sms_link",
        _amount_band_token(tx.get("amount", 0)),
        tx.get("channel", "unknown_channel"),
    ]
    return "|".join(features)


def pattern_boost(tx, path=None):
    """이미 학습된 동일 패턴이면 (가중치, 사유, 플레이북) 반환.

    가중치는 관찰 횟수당 0.05, 최대 0.15로 제한해 tool의 결정성을 유지한다.
    """
    signature = pattern_signature(tx)
    entry = next((p for p in load_playbooks(path)["playbooks"] if p["signature"] == signature), None)
    if not entry:
        return 0.0, None, None
    boost = min(0.05 * entry["occurrence_count"], 0.15)
    note = f"학습된 유사 패턴 재발(과거 {entry['occurrence_count']}회 관찰)"
    return boost, note, entry


def record_fraud_pattern(tx, reasons, score, next_action=None, path=None):
    """이번 실행에서 관찰한 패턴을 플레이북에 기록(신규) 또는 누적(재발)한다."""
    book = load_playbooks(path)
    signature = pattern_signature(tx)
    today = datetime.date.today().isoformat()
    entry = next((p for p in book["playbooks"] if p["signature"] == signature), None)

    if entry:
        entry["occurrence_count"] += 1
        entry["last_seen"] = today
        if next_action and next_action not in entry["recommended_actions"]:
            entry["recommended_actions"] = (entry["recommended_actions"] + [next_action])[:4]
        status = "reinforced"
    else:
        entry = {
            "id": f"pb_{len(book['playbooks']) + 1:03d}",
            "type": "fraud_pattern",
            "signature": signature,
            "risk_features": list(reasons),
            "max_observed_risk_score": round(float(score), 2),
            "occurrence_count": 1,
            "first_seen": today,
            "last_seen": today,
            "recommended_actions": ([next_action] if next_action else []) + DEFAULT_ACTIONS[:2],
            "scope": "family_shared",
            "privacy_note": "비식별 패턴 특징만 저장. 금액·수취인·계좌·메모 원문 없음.",
        }
        book["playbooks"].append(entry)
        status = "created"

    entry["max_observed_risk_score"] = max(entry.get("max_observed_risk_score", 0.0), round(float(score), 2))
    write_json(_path(path), book)
    return {**entry, "update_status": status}


def relevant_playbooks(query=None, top_k=3, path=None):
    """planner 주입용 — 자주 관찰된 순으로 상위 패턴을 비식별 요약으로 반환."""
    playbooks = load_playbooks(path)["playbooks"]
    ranked = sorted(playbooks, key=lambda p: (p["occurrence_count"], p["last_seen"]), reverse=True)
    return [
        {
            "signature": p["signature"],
            "occurrence_count": p["occurrence_count"],
            "recommended_actions": p["recommended_actions"][:2],
        }
        for p in ranked[:top_k]
    ]
