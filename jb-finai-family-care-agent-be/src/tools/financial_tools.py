def transaction_by_id(data, tx_id):
    return next((tx for tx in data["transactions"] if tx["id"] == tx_id), None)


def transactions_for(data, owner_id):
    return [tx for tx in data["transactions"] if tx["owner_id"] == owner_id]


def advisor_by_id(data, advisor_id):
    return next(advisor for advisor in data.get("bank_advisors", []) if advisor["id"] == advisor_id)


def advisor_assignment_for(data, subject_id):
    return next(
        (assignment for assignment in data.get("advisor_assignments", []) if assignment["subject_id"] == subject_id),
        None,
    )


def consultations_for(data, subject_id):
    return [item for item in data.get("consultations", []) if item["subject_id"] == subject_id]


def latest_consultation(data, subject_id):
    consultations = consultations_for(data, subject_id)
    if not consultations:
        return None
    return sorted(consultations, key=lambda item: item["date"], reverse=True)[0]


def advisor_handoff(data, subject_id):
    assignment = advisor_assignment_for(data, subject_id)
    if not assignment:
        return {
            "subject_id": subject_id,
            "advisor": None,
            "summary": "배정된 은행원이 없습니다. 가족 상황에 맞는 상담 채널을 먼저 배정해야 합니다.",
            "next_action": "가족 관리자 화면에서 상담 배정을 요청합니다.",
        }

    advisor = advisor_by_id(data, assignment["advisor_id"])
    consultation = latest_consultation(data, subject_id)
    return {
        "subject_id": subject_id,
        "advisor": {
            "id": advisor["id"],
            "name": advisor["name"],
            "branch": advisor["branch"],
            "specialty": advisor["specialty"],
            "contact_channel": advisor["contact_channel"],
            "tone": advisor["tone"],
        },
        "assignment_reason": assignment["reason"],
        "handoff_rule": assignment["handoff_rule"],
        "latest_consultation": consultation,
        "summary": f"{advisor['name']} 은행원이 {assignment['reason']} 관점에서 다음 상담을 이어갈 수 있습니다.",
        "next_action": consultation["next_action"] if consultation else "첫 상담 예약을 제안합니다.",
    }


def fraud_score(tx):
    score = 0.0
    reasons = []

    if tx["category"] == "transfer":
        score += 0.25
        reasons.append("이체 거래")
    if tx["amount"] >= 1_000_000:
        score += 0.3
        reasons.append("고액")
    if tx.get("is_new_recipient"):
        score += 0.25
        reasons.append("신규 수취인")
    if "문자" in tx.get("memo", "") or "링크" in tx.get("memo", ""):
        score += 0.25
        reasons.append("문자/링크 유입")

    return min(score, 1.0), reasons


def medical_spend_for_parent(data, parent_id):
    return sum(tx["amount"] for tx in transactions_for(data, parent_id) if tx["category"] == "medical")


def money_band(amount):
    if amount >= 1_000_000:
        return "월 100만원 이상"
    if amount >= 500_000:
        return "월 50만원대"
    if amount >= 300_000:
        return "월 30만원대"
    if amount >= 100_000:
        return "월 10만원대"
    return "월 10만원 미만"


def asset_amount_band(amount):
    if amount >= 1_000_000_000:
        return "10억원 이상"
    if amount >= 500_000_000:
        return "5억원 이상"
    if amount >= 300_000_000:
        return "3억원 이상"
    if amount >= 100_000_000:
        return "1억원 이상"
    return "1억원 미만"


def manager_retirement_impact(data, parent_id):
    medical_spend = medical_spend_for_parent(data, parent_id)
    monthly_support_estimate = medical_spend * 1.4
    saving_drop = min(monthly_support_estimate, 600_000)
    saving_drop_band = money_band(saving_drop)
    return {
        "medical_spend": medical_spend,
        "monthly_support_estimate": int(monthly_support_estimate),
        "saving_drop": int(saving_drop),
        "saving_drop_band": saving_drop_band,
        "summary": f"부모님 의료비 지원이 반복되면 관리자님의 은퇴 저축 여력이 {saving_drop_band} 줄어들 수 있습니다.",
    }


def child_allowance_coaching(tx):
    if tx["amount"] >= 30_000:
        return "이번 주 편의점 지출이 목표보다 높습니다. 다음 주에는 간식비를 하루 단위로 나누는 미션을 제안합니다."
    return "이번 주 용돈 사용은 안정적입니다. 남은 금액을 저축 미션으로 연결해도 좋습니다."


def adult_child_privacy_message():
    return "성인 가족 구성원의 상세 소비내역은 본인 동의가 필요합니다. 관리자는 위험 요약 또는 동의 요청만 볼 수 있습니다."


def assets_for(data, owner_id):
    return [asset for asset in data.get("assets", []) if asset["owner_id"] == owner_id]


def young_adult_lifecycle_profile(data, owner_id):
    transactions = transactions_for(data, owner_id)
    assets = assets_for(data, owner_id)

    def tx_total(categories):
        return sum(tx["amount"] for tx in transactions if tx["category"] in categories)

    def asset_total(types):
        return sum(asset["amount"] for asset in assets if asset["type"] in types)

    rent = tx_total({"rent"})
    utilities = tx_total({"utilities"})
    living_cost = tx_total({"food", "living_cost", "subscription"})
    fixed_cost = rent + utilities + tx_total({"living_cost", "subscription"})
    monthly_income = asset_total({"part_time_income", "monthly_income"})
    military_savings = asset_total({"military_savings"})
    student_debt = asset_total({"student_debt"})
    investment_attempt = tx_total({"investment_attempt"})

    risk_tags = []
    if rent or utilities:
        risk_tags.append("자취 고정비 관리 필요")
    if monthly_income and fixed_cost >= monthly_income * 0.75:
        risk_tags.append("아르바이트 수입 대비 고정비 부담 높음")
    if military_savings:
        risk_tags.append("군적금 만기 목돈 배분 계획 필요")
    if investment_attempt >= 1_000_000:
        risk_tags.append("전역 목돈의 고위험 투자 유입 주의")
    if student_debt:
        risk_tags.append("학자금/생활비 대출 상환 계획 필요")

    recommended_actions = [
        "월세, 관리비, 공과금, 통신비를 먼저 고정비 예산으로 묶기",
        "군적금 만기 목돈은 비상금, 복학비, 저축, 투자 가능 금액으로 분리하기",
        "고위험 투자나 낯선 광고성 송금은 은행원 상담 전 보류하기",
    ]
    if student_debt:
        recommended_actions.append("학자금/생활비 대출 상환 일정을 복학·취업 계획과 함께 점검하기")

    summary = (
        f"20대 성인 자녀는 자취 고정비 {money_band(fixed_cost)}와 "
        f"군적금 만기 목돈 {asset_amount_band(military_savings)}을 함께 관리해야 합니다. "
        "상세 소비와 목돈 배분은 본인 동의 범위 안에서만 공유됩니다."
    )

    return {
        "stage_tags": ["university_renter", "military_transition", "adult_privacy"],
        "monthly_income": monthly_income,
        "rent": rent,
        "utilities": utilities,
        "living_cost": living_cost,
        "fixed_cost": fixed_cost,
        "military_savings": military_savings,
        "student_debt": student_debt,
        "investment_attempt": investment_attempt,
        "risk_tags": risk_tags,
        "recommended_actions": recommended_actions,
        "summary": summary,
    }


def family_wm_overview(data):
    asset_types = {}
    for asset in data.get("assets", []):
        asset_types.setdefault(asset["type"], 0)
        asset_types[asset["type"]] += asset["amount"]

    pension_income = asset_types.get("pension_income", 0)
    debt = asset_types.get("real_estate_debt", 0)
    retirement_saving = asset_types.get("retirement_saving", 0)

    risks = []
    if debt > retirement_saving * 3:
        risks.append("관리자 주택부채가 은퇴저축 대비 큼")
    if pension_income < 1_200_000:
        risks.append("고령 부모의 월 연금수입만으로 의료비 증가를 흡수하기 어려움")

    return {
        "summary": "가족 전체 관점에서는 관리자 은퇴저축, 주택부채, 부모님 연금수입, 부모님 의료비 증가를 함께 봐야 합니다.",
        "risk_tags": risks,
        "visible_assets": [
            "관리자 은퇴저축/주택부채: 본인 화면에서 상세 확인",
            "부모님 연금/부동산: 관리자에게는 요약 또는 위험 신호만 공유",
            "성인 자녀 자산형성 저축: 본인 동의 전 비공개",
        ],
    }


def health_insurance_risk(data, parent_id):
    health_items = [item for item in data.get("health", []) if item["owner_id"] == parent_id]
    insurance_items = [item for item in data.get("insurance", []) if item["owner_id"] == parent_id]

    rising_medical = any(item.get("level") == "rising" for item in health_items)
    gaps = [item["gap"] for item in insurance_items if item.get("gap")]

    if rising_medical and gaps:
        level = "medium_high"
        summary = "부모님 의료비 증가 추세와 보험 보장 공백 가능성이 함께 감지되었습니다."
    elif rising_medical:
        level = "medium"
        summary = "부모님 의료비 증가 추세가 감지되었습니다."
    else:
        level = "low"
        summary = "건강/보험 리스크는 현재 낮은 편입니다."

    return {
        "risk_level": level,
        "summary": summary,
        "insurance_gaps": gaps,
        "recommended_action": "정확한 보험 상품 추천보다는 보장 공백 평가와 전문 상담 연결을 권장합니다.",
    }


def estate_tax_readiness(data, parent_id):
    parent_assets = [asset for asset in data.get("assets", []) if asset["owner_id"] == parent_id]
    estate_items = [item for item in data.get("estate_planning", []) if item["owner_id"] == parent_id]
    estate_profile = estate_items[0] if estate_items else {}

    inheritable_asset_total = sum(
        asset["amount"]
        for asset in parent_assets
        if asset["type"] in {"real_estate", "deposit", "investment", "business_asset"}
    )
    gift_history_total = sum(item.get("amount", 0) for item in estate_profile.get("gift_history", []))
    missing_documents = estate_profile.get("missing_documents", [])
    has_will = estate_profile.get("has_will", False)
    beneficiaries = estate_profile.get("beneficiaries", [])

    risk_tags = []
    if inheritable_asset_total >= 300_000_000:
        risk_tags.append("부동산 중심 상속재산 사전 점검 필요")
    if gift_history_total > 0:
        risk_tags.append("최근 증여 이력 확인 필요")
    if not has_will:
        risk_tags.append("유언/상속 의사 문서 미비")
    if missing_documents:
        risk_tags.append("상담 전 준비서류 미비")
    if len(beneficiaries) >= 2:
        risk_tags.append("상속인 간 정보공유 범위와 동의 필요")

    risk_level = "medium_high" if len(risk_tags) >= 3 else "medium" if risk_tags else "low"
    return {
        "risk_level": risk_level,
        "inheritable_asset_band": asset_amount_band(inheritable_asset_total),
        "gift_history_total": gift_history_total,
        "beneficiary_count": len(beneficiaries),
        "risk_tags": risk_tags,
        "summary": "상속/증여 세액 확정 계산이 아니라, 가족 동의와 준비서류를 기반으로 한 사전 점검 리스크입니다.",
        "recommended_actions": [
            "부모님 본인 동의 범위 안에서 자산 요약만 가족 관리자에게 공유",
            "부동산, 예금, 증여 이력, 가족관계 서류를 상담 전 체크리스트로 정리",
            "세액 산출이나 신고 판단은 세무사/전문 상담으로 연결",
        ],
        "disclaimer": "세법 판단과 세액 계산은 대회 MVP 범위에서 확정 제공하지 않습니다.",
    }
