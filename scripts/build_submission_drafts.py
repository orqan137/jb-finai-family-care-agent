from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import shutil
import tempfile
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from lxml import etree


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / "data" / "competition" / "downloads"
OUT_DIR = ROOT / "submission" / "drafts"

DOCX_TEMPLATE = next(TEMPLATE_DIR.glob("*기능명세서*.docx"))
PPTX_TEMPLATE = next(TEMPLATE_DIR.glob("*MVP제안서*.pptx"))

DOCX_OUT = OUT_DIR / "기능명세서_초안_우리_가족_안심금융_Agent.docx"
PPTX_OUT = OUT_DIR / "MVP제안서_초안_우리_가족_안심금융_Agent.pptx"
MARKDOWN_OUT = OUT_DIR / "submission_draft_source.md"


TEAM_NAME = "팀명 입력 필요"
TEAM_MEMBERS = "팀원 정보 입력 필요"
SERVICE_NAME = "우리 가족 안심금융 Agent"
TOPIC = "지정주제 1. 개인 라이프케어 AI - LifeLong WM AI Agent"
DATE = "2026.06.09"


FEATURE_ROWS = [
    [
        "가족 생애주기 라우팅",
        "고령 부모, 40~50대 가족 관리자, 성인 자녀, 미성년 자녀의 요청자 맥락에 따라 실행 경로와 안내 방식을 분기",
        "requester_id, family profile / lifecycle_routes",
        "Rule-based LifeStageRouter, persona seed",
        "O",
    ],
    [
        "MemorySecurityGate",
        "private memory는 위험 분석에 활용하되 응답 원문 노출은 소유자 또는 동의 범위로 제한",
        "memories, consents / analysis_memory_ids, response_memory_ids",
        "Scoped memory routing, disclosure policy",
        "O",
    ],
    [
        "이상거래 탐지",
        "고령 부모의 고액 이체, 신규 수취인, 문자/링크 유입 등 금융사기 위험 신호를 점수화",
        "transactions, events / risk_score, risk_reasons",
        "Rule scoring, fraud signal detection",
        "O",
    ],
    [
        "ConsentPrivacyGate",
        "가족이라도 상세 자산·소비·건강·상속 정보는 기본 비공개로 두고, 동의 범위에 따라 마스킹",
        "consents, policy scope / redacted output",
        "privacy-by-default policy engine",
        "O",
    ],
    [
        "건강/보험 리스크 분석",
        "의료비 증가와 보험 보장 공백을 함께 분석해 생활·재무 리스크를 요약",
        "health, insurance, transactions / risk summary",
        "Rule analysis, cross-domain risk mapping",
        "O",
    ],
    [
        "은퇴 영향 요약",
        "부모 부양비가 가족 관리자 은퇴 저축 여력에 미치는 영향을 월 단위 band로 요약",
        "assets, transactions / saving_drop_band, summary",
        "Financial tool, amount banding",
        "O",
    ],
    [
        "상속/증여 준비 점검",
        "상속세·증여세 확정 계산이 아니라 준비서류, 증여 이력, 동의 범위, 상담 필요성을 triage",
        "estate_planning, assets / readiness summary",
        "Risk triage, expert handoff policy",
        "O",
    ],
    [
        "자녀 금융 코칭",
        "미성년 자녀 용돈 사용을 교육형 메시지로 전환하고, 성인 자녀 소비내역은 본인 동의 없이는 차단",
        "allowance tx, spending policy / coaching message",
        "Rule message, consent scope",
        "O",
    ],
    [
        "Agent trace 및 장기 메모리",
        "실행 계획, agent별 판단, 정책 적용, reflection memory를 JSON trace로 남겨 설명 가능성 확보",
        "execution trace / trace, reflection",
        "FastAPI, JSON artifacts, runtime memory",
        "O",
    ],
]


PPT_SLIDES = {
    1: {
        "title": "JB금융그룹 Fin:AI Challenge",
        "body": f"{SERVICE_NAME}\nMVP 제안서\n{TEAM_NAME}",
    },
    2: {
        "title": "1. Summary",
        "body": (
            f"팀명: {TEAM_NAME}\n"
            f"팀원: {TEAM_MEMBERS}\n"
            f"서비스명: {SERVICE_NAME}\n"
            f"주제: {TOPIC}\n\n"
            "한줄소개: 가족 구성원의 생애주기와 동의 범위를 고려해 자산, 연금, 건강, 보험, 이상거래 리스크를 통합 관리하는 가족 단위 LifeLong WM AI Agent.\n\n"
            "MVP 범위: FastAPI 기반 agent orchestration, persona/합성 금융 이벤트, privacy/memory gate, JSON trace, 로컬 Gemma/vLLM Planner·Reasoner."
        ),
    },
    3: {
        "title": "2. 문제 정의 (Problem Definition)",
        "body": (
            "문제 1. 개인 중심 WM은 실제 가족 돌봄 구조를 반영하지 못함\n"
            "- 40~50대 관리자는 부모 부양, 본인 은퇴, 자녀 교육/소비를 동시에 관리\n"
            "- 고령 부모는 금융사기와 의료비 증가에 취약\n\n"
            "문제 2. 가족 돌봄과 프라이버시가 충돌\n"
            "- 가족이라도 상세 자산, 소비, 건강, 상속 정보는 숨길 필요가 있음\n"
            "- 필요한 것은 전면 공유가 아니라 동의 범위 기반 요약/알림\n\n"
            "해결 목표: 위험은 조기에 감지하고, 민감정보는 최소 노출하며, 상담/알림/교육 행동으로 연결"
        ),
    },
    4: {
        "title": "3. 제안 솔루션 개요 (Solution Overview)",
        "body": (
            "FamilyOrchestrator가 요청자와 가족 구성원 생애주기를 판단한 뒤 전문 Agent를 순차 실행합니다.\n\n"
            "실행 흐름\n"
            "1) LifeStageRouter: 고령 부모, 가족 관리자, 성인/미성년 자녀 분기\n"
            "2) MemoryRouter + MemorySecurityGate: 분석용 기억과 응답 노출 기억 분리\n"
            "3) 전문 Agent: WM 요약, 이상거래, 건강/보험, 은퇴 영향, 상속/증여 준비, 자녀 코칭\n"
            "4) ConsentPrivacyGate: 동의 범위별 마스킹\n"
            "5) ReflectionAgent: 실행 결과를 장기 메모리로 저장\n\n"
            "Gemma는 실행 우선순위와 위험 해석을 담당하고, 계산·마스킹·동의 통제는 코드 기반 tool과 gate가 검증합니다."
        ),
    },
    5: {
        "title": "4. 주요 기능 정의 (Key Features)",
        "body": (
            "1. 가족 생애주기 라우팅: 구성원별 데이터 요구와 안내 방식 분리\n"
            "2. 이상거래 탐지: 고액, 신규 수취인, 문자/링크 유입 신호 탐지\n"
            "3. ConsentPrivacyGate: 가족이라도 상세 정보는 기본 비공개\n"
            "4. MemorySecurityGate: private memory 원문은 소유자에게만 노출\n"
            "5. 건강/보험 리스크: 의료비 증가와 보장 공백 연결\n"
            "6. 은퇴 영향 요약: 부모 부양비가 관리자 저축 여력에 미치는 영향 band 산출\n"
            "7. 상속/증여 준비 점검: 확정 세액 계산이 아닌 상담 필요성 triage\n"
            "8. Agent trace: 판단 근거와 정책 적용 과정을 JSON으로 확인"
        ),
    },
    6: {
        "title": "5. 데이터 및 기술 활용 (Data & Tech)",
        "body": (
            "데이터\n"
            "- NVIDIA Nemotron 기반 공개 persona seed를 생애주기별로 샘플링\n"
            "- 실제 개인정보 없이 합성 가족, 거래, 자산, 보험, 건강, 상속 준비 이벤트 구성\n\n"
            "기술\n"
            "- FastAPI backend: /agent/run, /health, /persona/summary, /memory/reflections\n"
            "- Custom lightweight orchestration: 복잡한 framework 대신 명시적 agent graph 구현\n"
            "- Tool layer: fraud_score, health_insurance_risk, estate_tax_readiness 등 룰 기반 판단\n"
            "- LLM endpoint: 로컬 Gemma/vLLM 또는 fallback 메시지\n\n"
            "제약 대응\n"
            "- 실제 금융 API 미제공: 합성 이벤트 기반 시연\n"
            "- 고위험 판단: 투자/세무 확정 조언 대신 상담/확인 필요성 안내"
        ),
    },
    7: {
        "title": "6. 사용자 시나리오 / 유즈케이스 (User Scenario)",
        "body": (
            "시나리오: 48세 가족 관리자 김민재\n"
            "1) 부모님 계좌에서 낯선 수취인 대상 고액 이체 시도 감지\n"
            "2) 보호자에게 금액/수취인을 마스킹한 알림 카드 생성\n"
            "3) 부모님의 의료비 증가와 보험 보장 공백을 재무 리스크로 요약\n"
            "4) 부모 부양비가 관리자 은퇴 저축 여력에 미치는 영향 제시\n"
            "5) 상속/증여는 세액 계산이 아니라 준비서류와 상담 필요성을 점검\n"
            "6) 성인 자녀 소비내역은 동의 없이는 차단\n"
            "7) 미성년 자녀에게는 용돈 코칭 메시지 제공\n"
            "8) 모든 판단은 trace와 reflection memory로 기록"
        ),
    },
    8: {
        "title": "7. 기대 효과 및 향후 확장성 (Expected Impact)",
        "body": (
            "기대 효과\n"
            "- 가족 단위 금융 위험을 조기 탐지하면서 민감정보 노출을 최소화\n"
            "- 고령층 금융사기 대응, 중장년 은퇴 준비, 자녀 금융교육을 하나의 WM 흐름으로 연결\n"
            "- trace와 policy artifact로 금융권 내부통제와 설명 가능성 확보\n\n"
            "향후 확장\n"
            "- 마이데이터, 카드, 보험, 연금, 상담 예약 시스템 연동\n"
            "- 실제 알림 채널, 가족 동의 UI, 영업점/전문가 상담 handoff\n"
            "- 장기 메모리 보안 고도화: owner별 암호화, 노출 감사 로그, memory retention policy\n\n"
            "주의: 본 MVP는 세무·투자 결정을 확정 제공하지 않고 상담/확인 필요성을 안내합니다."
        ),
    },
}


DOCX_SECTIONS = [
    ("1. 서비스 개요 (Service)", [
        ("서비스명", SERVICE_NAME),
        ("서비스 한줄 소개", "가족 구성원의 생애주기와 동의 범위를 고려해 자산, 연금, 건강, 보험, 이상거래 리스크를 통합 관리하는 가족 단위 LifeLong WM AI Agent."),
        ("개발 목표", "40~50대 가족 관리자가 고령 부모의 금융사기·의료비 리스크, 본인 은퇴 준비, 자녀 금융 습관을 함께 관리하되, 가족 구성원의 상세 자산·소비·건강 정보는 동의 범위 안에서만 공유하도록 돕는다."),
        ("타겟 사용자", "부모 부양과 자녀 교육, 본인 은퇴 준비를 동시에 고민하는 40~50대 가족 관리자와 고령 부모, 성인 자녀, 미성년 자녀."),
        ("기대 효과", "가족 단위 금융 위험을 조기에 탐지하고, 보호자 알림·상담 연결·자녀 금융교육으로 이어지는 행동을 제안한다. 동시에 privacy-by-default와 memory disclosure control로 민감정보 노출을 최소화한다."),
    ]),
]


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_text(cell, text, bold=False, color=None):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.bold = bold
    run.font.name = "Malgun Gothic"
    run.font.size = Pt(9)
    if color:
        run.font.color.rgb = RGBColor(*color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(14 if level == 1 else 12)
    run.font.name = "Malgun Gothic"
    run.font.color.rgb = RGBColor(31, 78, 121)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    for run in p.runs:
        run.font.name = "Malgun Gothic"
        run.font.color.rgb = RGBColor(31, 78, 121)
    return p


def add_para(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    if bold_prefix and text.startswith(bold_prefix):
        r = p.add_run(bold_prefix)
        r.bold = True
        r.font.name = "Malgun Gothic"
        p.add_run(text[len(bold_prefix):])
    else:
        p.add_run(text)
    for run in p.runs:
        run.font.name = "Malgun Gothic"
        run.font.size = Pt(10)
    return p


def add_bullets(doc, items):
    for item in items:
        try:
            p = doc.add_paragraph(style="List Bullet")
        except KeyError:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
        p.add_run(item)
        for run in p.runs:
            run.font.name = "Malgun Gothic"
            run.font.size = Pt(10)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for idx, header in enumerate(headers):
        set_cell_text(hdr[idx], header, bold=True, color=(255, 255, 255))
        set_cell_shading(hdr[idx], "1F4E79")
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            set_cell_text(cells[idx], str(value))
    if widths:
        for row in table.rows:
            for idx, width in enumerate(widths):
                row.cells[idx].width = Inches(width)
    doc.add_paragraph()
    return table


def clear_body(doc):
    body = doc._body._element
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)


def build_docx():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document(DOCX_TEMPLATE)
    clear_body(doc)

    sec = doc.sections[0]
    sec.top_margin = Inches(0.75)
    sec.bottom_margin = Inches(0.75)
    sec.left_margin = Inches(0.75)
    sec.right_margin = Inches(0.75)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("JB금융그룹 Fin:AI Challenge 기능 명세서")
    run.bold = True
    run.font.name = "Malgun Gothic"
    run.font.size = Pt(18)
    run.font.color.rgb = RGBColor(31, 78, 121)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = subtitle.add_run(SERVICE_NAME)
    r.bold = True
    r.font.name = "Malgun Gothic"
    r.font.size = Pt(14)

    add_table(
        doc,
        ["항목", "내용"],
        [
            ["팀명", TEAM_NAME],
            ["주제 구분", TOPIC],
            ["팀원 정보(역할)", TEAM_MEMBERS],
            ["작성일", DATE],
        ],
        [1.5, 5.7],
    )

    add_heading(doc, "1. 서비스 개요 (Service)")
    add_table(doc, ["항목", "내용"], DOCX_SECTIONS[0][1], [1.6, 5.6])

    add_heading(doc, "2. 시스템 구성도 (Architecture)")
    add_para(doc, "서비스 전체 구조는 복잡한 agent framework를 그대로 도입하기보다, 대회 MVP에 맞춘 경량 오케스트레이션으로 구현한다.")
    add_para(doc, "구성 흐름")
    add_bullets(doc, [
        "사용자/데모 UI → FastAPI Backend → FamilyOrchestrator",
        "LifeStageRouter → MemoryRouter → MemorySecurityGate",
        "FamilyWMInsightAgent, ParentSafetyAgent, HealthInsuranceRiskAgent, ManagerWMImpactAgent, EstateTaxReadinessAgent, ChildFinanceCoachAgent",
        "GemmaPlannerAgent/GemmaRiskReasoningAgent → ConsentPrivacyGate → 응답 카드/JSON trace/reflection memory",
    ])
    add_table(
        doc,
        ["구성 요소", "역할"],
        [
            ["FamilyOrchestrator", "전체 실행 계획을 만들고 전문 Agent를 순차 실행"],
            ["LifeStageRouter", "가족 구성원의 생애주기와 requester에 따라 처리 경로 결정"],
            ["MemorySecurityGate", "분석에 쓰는 private memory와 응답에 노출 가능한 memory를 분리"],
            ["ConsentPrivacyGate", "동의 범위에 따라 거래, 자산, 건강, 상속 정보를 마스킹"],
            ["Tool Layer", "이상거래 점수, 의료비·보험 리스크, 은퇴 영향, 상속/증여 준비 리스크를 코드 기반으로 산출"],
            ["LLM", "실행 우선순위, 위험 해석, 다음 행동과 알림 문구 판단"],
        ],
        [1.8, 5.4],
    )

    add_heading(doc, "3. 핵심 기능 명세 (Feature Specification)")
    add_table(doc, ["기능명", "기능 설명", "입력/출력 데이터", "관련 기술 및 알고리즘", "구현 여부"], FEATURE_ROWS, [1.2, 2.2, 1.6, 1.5, 0.6])

    add_heading(doc, "4. 주요 기능 흐름도 (Flow)")
    add_bullets(doc, [
        "가족 관리자 또는 가족 구성원이 데모 UI/API에서 요청한다.",
        "FamilyOrchestrator가 실행 계획을 만들고 LifeStageRouter가 요청자의 생애주기와 권한을 판정한다.",
        "MemoryRouter가 관련 장기 메모리를 조회하고 MemorySecurityGate가 분석용 기억과 응답 노출 기억을 분리한다.",
        "전문 Agent들이 이상거래, 건강/보험, 은퇴 영향, 상속/증여 준비, 자녀 금융 코칭을 수행한다.",
        "ConsentPrivacyGate가 가족 구성원별 동의 범위에 따라 상세 금액, 수취인, 건강·상속 정보를 마스킹한다.",
        "Gemma/vLLM 또는 fallback 메시지가 보호자 알림 문구를 생성한다.",
        "응답 카드, decision_summary, artifacts, trace를 반환하고 ReflectionAgent가 다음 상담에 활용할 기억을 저장한다.",
    ])

    add_heading(doc, "5. 향후 발전 방향 (Future Work)")
    add_bullets(doc, [
        "실제 마이데이터, 카드, 보험, 연금, 부동산 데이터 연동",
        "가족 구성원별 동의 설정 UI와 동의 변경 이력 관리",
        "실제 알림 채널 연동 및 영업점/세무사/보험 상담 handoff",
        "owner별 장기 메모리 암호화, 보존 기간, 노출 감사 로그 고도화",
        "대회 본선 단계에서는 시연 영상용 UI와 persona별 비교 시나리오 보강",
    ])

    add_heading(doc, "6. 부록 (Appendix)")
    add_bullets(doc, [
        "데이터: NVIDIA Nemotron 기반 공개 persona seed + 합성 가족 금융 이벤트. 실제 개인정보 없음.",
        "참고 agent 구조: Hermes, OpenClaw, Letta, LangGraph, AutoGen, CrewAI의 memory/orchestration 패턴 검토.",
        "주의: 본 MVP는 세무·투자 결정을 확정 제공하지 않고 상담/확인 필요성을 안내한다.",
        "구현 위치: jb-finai-family-care-agent-be/src/agents/family_wm.py, jb-finai-family-care-agent-be/src/tools/financial_tools.py",
    ])

    add_heading(doc, "7. 기능 변경이력 (Change Log)")
    add_table(
        doc,
        ["변경 일자", "변경 대상 기능", "변경 내용", "변경 사유"],
        [[DATE, "예선 제출본", "초기 MVP 기능 명세 작성", "예선 기능명세서 제출"]],
        [1.2, 1.6, 2.4, 2.0],
    )

    doc.save(DOCX_OUT)


def parse_slide_number(name):
    return int(re.search(r"slide(\d+)\.xml$", name).group(1))


def make_paragraph(template_p, text):
    p = deepcopy(template_p)
    for child in list(p):
        p.remove(child)
    r = etree.Element("{http://schemas.openxmlformats.org/drawingml/2006/main}r")
    r_pr = etree.Element("{http://schemas.openxmlformats.org/drawingml/2006/main}rPr")
    r_pr.set("lang", "ko-KR")
    t = etree.Element("{http://schemas.openxmlformats.org/drawingml/2006/main}t")
    t.text = text
    r.append(r_pr)
    r.append(t)
    p.append(r)
    return p


def set_shape_text(root, shape_index, text):
    ns = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main", "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    shapes = root.findall(".//p:sp", namespaces=ns)
    if shape_index >= len(shapes):
        return
    shape = shapes[shape_index]
    tx_body = shape.find("p:txBody", namespaces=ns)
    if tx_body is None:
        return
    paragraphs = tx_body.findall("a:p", namespaces=ns)
    template_p = paragraphs[0] if paragraphs else etree.Element("{http://schemas.openxmlformats.org/drawingml/2006/main}p")
    for p in paragraphs:
        tx_body.remove(p)
    for line in text.split("\n"):
        tx_body.append(make_paragraph(template_p, line))


TEMPLATE_TEXT_TO_BLANK = {
    "팀명",
    " 반드시 ",
    "데이콘",
    " ",
    "팀명과",
    " 동일한 ",
    " 작성",
    "팀원",
    "팀원 성명 작성",
    "서비스명",
    "주제 ",
    "선정한 주제",
    "(",
    "예 ",
    ": ",
    "지정주제 ",
    "1. ",
    "개인라이프케어",
    "AI)",
    "한줄소개",
    "서비스에 대해 간략히 작성",
    "[",
    "작성방법",
    "]",
    "] – ",
    "] - ",
    "해당 부분은 참고용 안내 문구이며 제거하여도 좋습니다",
    ".",
}


def blank_template_instructions(root):
    ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    for text_el in root.findall(".//a:t", namespaces=ns):
        if text_el.text in TEMPLATE_TEXT_TO_BLANK:
            text_el.text = ""


def build_pptx():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        with ZipFile(PPTX_TEMPLATE, "r") as zin:
            zin.extractall(tmp)

        slide_dir = tmp / "ppt" / "slides"
        for slide_path in slide_dir.glob("slide*.xml"):
            slide_no = parse_slide_number(slide_path.name)
            if slide_no not in PPT_SLIDES:
                continue
            parser = etree.XMLParser(remove_blank_text=False)
            root = etree.parse(str(slide_path), parser).getroot()
            if slide_no == 1:
                set_shape_text(root, 0, PPT_SLIDES[slide_no]["title"])
                set_shape_text(root, 1, PPT_SLIDES[slide_no]["body"])
            elif slide_no == 2:
                set_shape_text(root, 2, PPT_SLIDES[slide_no]["title"] + "\n\n" + PPT_SLIDES[slide_no]["body"])
            else:
                set_shape_text(root, 1, PPT_SLIDES[slide_no]["title"])
                set_shape_text(root, 3, PPT_SLIDES[slide_no]["body"])
            blank_template_instructions(root)
            etree.ElementTree(root).write(str(slide_path), xml_declaration=True, encoding="UTF-8", standalone=True)

        with ZipFile(PPTX_OUT, "w", ZIP_DEFLATED) as zout:
            for path in tmp.rglob("*"):
                if path.is_file():
                    zout.write(path, path.relative_to(tmp).as_posix())


def write_markdown_source():
    lines = [
        "# 제출 초안 원문",
        "",
        f"- 팀명: {TEAM_NAME}",
        f"- 서비스명: {SERVICE_NAME}",
        f"- 주제: {TOPIC}",
        f"- 작성일: {DATE}",
        "",
        "## MVP 제안서 슬라이드별 원문",
    ]
    for idx in range(1, 9):
        slide = PPT_SLIDES[idx]
        lines += ["", f"### Slide {idx}. {slide['title']}", "", slide["body"]]
    lines += ["", "## 기능명세서 핵심 기능표", ""]
    for row in FEATURE_ROWS:
        lines.append(f"- {row[0]}: {row[1]}")
    MARKDOWN_OUT.write_text("\n".join(lines), encoding="utf-8")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_docx()
    build_pptx()
    write_markdown_source()
    print(DOCX_OUT)
    print(PPTX_OUT)
    print(MARKDOWN_OUT)


if __name__ == "__main__":
    main()
