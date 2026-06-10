def consent_scope(data, requester_id, subject_id, data_type, purpose):
    if requester_id == subject_id:
        return "owner"

    for item in data["consents"]:
        if (
            item["requester_id"] == requester_id
            and item["subject_id"] == subject_id
            and item["data_type"] == data_type
            and item["purpose"] == purpose
        ):
            return item["scope"]
    return "private"


def can_access_detail(scope):
    return scope in {"owner", "shared"}


def can_receive_summary(scope):
    return scope in {"owner", "shared", "summary_only", "guardian_summary"}


def can_receive_alert(scope):
    return scope in {"owner", "shared", "summary_only", "guardian_summary", "alert_only", "emergency_only"}


def mask_amount(amount, scope):
    if can_access_detail(scope):
        return f"{amount:,}원"
    if amount >= 1_000_000:
        return "고액"
    if amount >= 100_000:
        return "중간 금액"
    return "소액"


def redact_transaction(tx, scope):
    if can_access_detail(scope):
        return dict(tx)

    return {
        "id": tx["id"],
        "owner_id": tx["owner_id"],
        "date": tx["date"],
        "amount": mask_amount(tx["amount"], scope),
        "merchant": "수취인/가맹점 비공개",
        "category": tx["category"],
        "channel": tx["channel"],
        "is_new_recipient": tx["is_new_recipient"],
        "memo": "상세 메모 비공개",
    }


def policy_decision(data, requester_id, subject_id, data_type, purpose):
    scope = consent_scope(data, requester_id, subject_id, data_type, purpose)
    return {
        "requester_id": requester_id,
        "subject_id": subject_id,
        "data_type": data_type,
        "purpose": purpose,
        "scope": scope,
        "detail_allowed": can_access_detail(scope),
        "summary_allowed": can_receive_summary(scope),
        "alert_allowed": can_receive_alert(scope),
    }
