from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor as PptRGB
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches as PptInches, Pt as PptPt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "submission" / "drafts"
PPTX_OUT = OUT_DIR / "MVP제안서_v2_우리_가족_안심금융_Agent.pptx"
DOCX_OUT = OUT_DIR / "기능명세서_v2_우리_가족_안심금융_Agent.docx"
PDF_OUT = OUT_DIR / "기능명세서_v2_우리_가족_안심금융_Agent.pdf"

TEAM_NAME = "팀명 입력 필요"
TEAM_MEMBERS = "팀원 정보 입력 필요"
SERVICE_NAME = "우리 가족 안심금융 Agent"
TOPIC = "지정주제 1. 개인 라이프케어 AI - LifeLong WM AI Agent"
DATE = "2026.06.09"

NAVY = PptRGB(16, 42, 67)
BLUE = PptRGB(26, 98, 150)
SKY = PptRGB(226, 241, 252)
MINT = PptRGB(214, 242, 233)
LIME = PptRGB(230, 245, 215)
AMBER = PptRGB(255, 237, 204)
ROSE = PptRGB(255, 225, 225)
INK = PptRGB(29, 38, 48)
MUTED = PptRGB(91, 103, 118)
WHITE = PptRGB(255, 255, 255)
LIGHT = PptRGB(246, 248, 251)
LINE = PptRGB(204, 214, 226)


def add_bg(slide, color=LIGHT):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, PptInches(13.333), PptInches(7.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.z_order = 0


def add_textbox(slide, x, y, w, h, text, size=20, bold=False, color=INK, align="left", line_spacing=1.05):
    box = slide.shapes.add_textbox(PptInches(x), PptInches(y), PptInches(w), PptInches(h))
    tf = box.text_frame
    tf.clear()
    tf.margin_left = PptInches(0.05)
    tf.margin_right = PptInches(0.05)
    tf.margin_top = PptInches(0.02)
    tf.margin_bottom = PptInches(0.02)
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = "Malgun Gothic"
        p.font.size = PptPt(size)
        p.font.bold = bold
        p.font.color.rgb = color
        p.line_spacing = line_spacing
        if align == "center":
            p.alignment = PP_ALIGN.CENTER
        elif align == "right":
            p.alignment = PP_ALIGN.RIGHT
        else:
            p.alignment = PP_ALIGN.LEFT
    return box


def title(slide, section, headline, sub=None):
    add_textbox(slide, 0.55, 0.28, 2.0, 0.28, section, 10, True, BLUE)
    add_textbox(slide, 0.55, 0.58, 11.2, 0.55, headline, 24, True, INK)
    if sub:
        add_textbox(slide, 0.58, 1.12, 8.8, 0.35, sub, 10.5, False, MUTED)


def footer(slide):
    add_textbox(slide, 10.5, 7.05, 2.25, 0.22, "JB금융그룹 Fin:AI Challenge", 8, False, MUTED, "right")


def card(slide, x, y, w, h, fill, heading, body="", accent=None, heading_size=15, body_size=10.5):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptInches(x), PptInches(y), PptInches(w), PptInches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = accent or LINE
    shape.line.width = PptPt(1)
    if heading:
        add_textbox(slide, x + 0.18, y + 0.14, w - 0.36, 0.38, heading, heading_size, True, INK)
    if body:
        add_textbox(slide, x + 0.18, y + 0.62, w - 0.36, h - 0.74, body, body_size, False, MUTED)
    return shape


def pill(slide, x, y, w, text, fill, color=INK):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptInches(x), PptInches(y), PptInches(w), PptInches(0.34))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    add_textbox(slide, x, y + 0.06, w, 0.18, text, 8.5, True, color, "center")
    return shape


def arrow(slide, x1, y1, x2, y2):
    line = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT,
        PptInches(x1),
        PptInches(y1),
        PptInches(x2),
        PptInches(y2),
    )
    line.line.color.rgb = LINE
    line.line.width = PptPt(2)
    line.line.end_arrowhead = True
    return line


def build_pptx():
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)
    blank = prs.slide_layouts[6]

    # 1. Cover
    s = prs.slides.add_slide(blank)
    add_bg(s, NAVY)
    add_textbox(s, 0.65, 0.55, 4.0, 0.28, "JB금융그룹 Fin:AI Challenge", 10, True, PptRGB(171, 216, 255))
    add_textbox(s, 0.65, 1.35, 7.3, 1.0, SERVICE_NAME, 34, True, WHITE)
    add_textbox(s, 0.68, 2.34, 7.15, 0.55, "가족 돌봄과 프라이버시 충돌을 Agent 구조로 해결하는 LifeLong WM MVP", 15, False, PptRGB(219, 232, 244))
    pill(s, 0.72, 3.25, 1.95, "Agent Orchestration", BLUE, WHITE)
    pill(s, 2.85, 3.25, 1.7, "Memory Security", PptRGB(50, 145, 119), WHITE)
    pill(s, 4.72, 3.25, 1.55, "Privacy Gate", PptRGB(214, 146, 49), WHITE)
    card(s, 8.6, 1.05, 3.85, 4.45, PptRGB(235, 244, 252), "핵심 관점", "위험은 조기에 감지하고\n상세 정보는 최소 노출\n\n툴은 넓게 사용하되\n공개는 동의 범위로 제한", heading_size=18, body_size=15)
    add_textbox(s, 0.72, 6.73, 4.5, 0.28, f"{TEAM_NAME}  |  {DATE}", 9.5, False, PptRGB(196, 211, 226))

    # 2. Summary
    s = prs.slides.add_slide(blank)
    add_bg(s)
    title(s, "1. Summary", "개인 WM을 가족 돌봄 맥락으로 확장", "가족별 동의 범위를 지키면서 자산·건강·보험·이상거래 리스크를 통합 관리")
    card(s, 0.65, 1.75, 3.0, 3.95, SKY, "서비스", f"{SERVICE_NAME}\n\n{TOPIC}", heading_size=17, body_size=11)
    card(s, 3.95, 1.75, 2.6, 1.55, MINT, "대상", "40~50대 가족 관리자\n고령 부모 / 자녀", heading_size=16, body_size=11)
    card(s, 6.75, 1.75, 2.6, 1.55, AMBER, "차별점", "가족 공유보다\n동의 기반 제한 공유", heading_size=16, body_size=11)
    card(s, 9.55, 1.75, 2.75, 1.55, LIME, "MVP", "FastAPI + Agent trace\n합성 데이터 시연", heading_size=16, body_size=11)
    card(s, 3.95, 3.65, 8.35, 2.05, WHITE, "한 줄 정의", "가족 구성원의 생애주기와 동의 범위를 고려해 금융 리스크를 탐지하고\n알림·상담·교육 행동으로 연결하는 Family LifeLong WM Agent", heading_size=18, body_size=16)
    footer(s)

    # 3. Problem
    s = prs.slides.add_slide(blank)
    add_bg(s)
    title(s, "2. 문제 정의", "가족 금융의 본질은 ‘돌봄’과 ‘경계’의 동시 관리")
    card(s, 0.72, 1.55, 3.55, 3.55, ROSE, "고령 부모", "보이스피싱·낯선 이체\n의료비 증가\n디지털 금융 취약", heading_size=18, body_size=14)
    card(s, 4.88, 1.55, 3.55, 3.55, AMBER, "중년 관리자", "부모 부양비\n본인 은퇴 준비\n자녀 교육비 압박", heading_size=18, body_size=14)
    card(s, 9.04, 1.55, 3.55, 3.55, SKY, "성인/미성년 자녀", "소비 습관 관리\n금융교육 필요\n상세 소비 비공개 요구", heading_size=18, body_size=14)
    add_textbox(s, 1.0, 5.75, 11.4, 0.55, "문제는 ‘가족에게 모두 공개’가 아니라, 필요한 위험 신호만 안전하게 공유하는 것", 20, True, NAVY, "center")
    footer(s)

    # 4. Solution
    s = prs.slides.add_slide(blank)
    add_bg(s)
    title(s, "3. 제안 솔루션", "Agent가 판단하고, Gate가 지킨다", "전문 Agent가 tool을 사용하되 응답 공개는 Privacy/Memory Gate가 통제")
    steps = [
        ("요청자", "가족 관리자\n부모/자녀"),
        ("Router", "생애주기\n권한 분기"),
        ("Memory", "분석 기억\n노출 기억 분리"),
        ("Tools", "이상거래\n보험/은퇴/상속"),
        ("Gate", "마스킹\n동의 범위"),
        ("Output", "알림 카드\ntrace"),
    ]
    xs = [0.55, 2.7, 4.85, 7.0, 9.15, 11.1]
    fills = [WHITE, SKY, MINT, AMBER, ROSE, LIME]
    for i, (h, b) in enumerate(steps):
        card(s, xs[i], 2.2, 1.72, 1.55, fills[i], h, b, heading_size=14, body_size=11.5)
        if i < len(steps) - 1:
            arrow(s, xs[i] + 1.78, 2.97, xs[i + 1] - 0.08, 2.97)
    card(s, 1.0, 4.55, 11.3, 1.05, WHITE, "운영 원칙", "Gemma가 우선순위와 위험 해석을 맡고, 계산·마스킹·동의 통제는 코드 기반 tool과 gate가 검증", heading_size=16, body_size=13)
    footer(s)

    # 5. Features
    s = prs.slides.add_slide(blank)
    add_bg(s)
    title(s, "4. 주요 기능", "많은 기능보다 통제된 실행 흐름이 핵심")
    features = [
        ("생애주기 라우팅", "고령 부모·중년 관리자·자녀별 경로"),
        ("이상거래 탐지", "고액, 신규 수취인, 문자 링크"),
        ("Privacy Gate", "상세 금액·수취인·소비내역 마스킹"),
        ("Memory Gate", "private memory 원문 노출 차단"),
        ("건강/보험 리스크", "의료비 증가와 보장 공백 연결"),
        ("은퇴 영향 요약", "부양비가 저축 여력에 미치는 영향"),
        ("상속 준비 점검", "세액 계산이 아닌 상담 필요성 triage"),
        ("은행원 Handoff", "전담 직원과 상담 이력 연결"),
        ("Agent Trace", "판단 근거와 실행 로그 확인"),
    ]
    for i, (h, b) in enumerate(features):
        x = 0.72 + (i % 3) * 4.16
        y = 1.45 + (i // 3) * 1.58
        fill = [SKY, MINT, AMBER][i % 3]
        card(s, x, y, 3.35, 1.18, fill, h, b, heading_size=13.5, body_size=9.6)
    footer(s)

    # 6. Data & Tech
    s = prs.slides.add_slide(blank)
    add_bg(s)
    title(s, "5. 데이터 및 기술", "합성 데이터로 시연하고, 위험 판단은 tool로 고정")
    card(s, 0.75, 1.65, 3.1, 3.75, SKY, "Data", "NVIDIA Nemotron persona seed\n합성 가족/거래/자산\n보험·건강·상속·상담 이벤트\n실제 개인정보 없음", heading_size=18, body_size=12)
    card(s, 5.1, 1.65, 3.1, 3.75, MINT, "Backend", "FastAPI\nCustom agent graph\nGemma/vLLM endpoint\nfallback 메시지", heading_size=18, body_size=12)
    card(s, 9.45, 1.65, 3.1, 3.75, AMBER, "Guardrail", "룰 기반 risk scoring\n동의 범위 마스킹\nmemory disclosure control\nJSON trace", heading_size=18, body_size=12)
    arrow(s, 3.95, 3.52, 5.0, 3.52)
    arrow(s, 8.3, 3.52, 9.35, 3.52)
    footer(s)

    # 7. Scenario
    s = prs.slides.add_slide(blank)
    add_bg(s)
    title(s, "6. 사용자 시나리오", "48세 가족 관리자가 Agent를 실행하는 60초 데모")
    journey = [
        ("1", "이상거래 감지", "부모님 계좌의 낯선 고액 이체 시도"),
        ("2", "마스킹 알림", "관리자에게 수취인·금액 상세 비공개"),
        ("3", "리스크 요약", "의료비·보험 공백·은퇴 영향 연결"),
        ("4", "정보 차단", "성인 자녀 소비내역은 동의 요청만"),
        ("5", "교육/기록", "미성년 자녀 코칭과 trace 저장"),
    ]
    for i, (num, h, b) in enumerate(journey):
        x = 0.7 + i * 2.45
        shape = s.shapes.add_shape(MSO_SHAPE.OVAL, PptInches(x), PptInches(1.78), PptInches(0.62), PptInches(0.62))
        shape.fill.solid()
        shape.fill.fore_color.rgb = BLUE
        shape.line.fill.background()
        add_textbox(s, x, 1.92, 0.62, 0.2, num, 12, True, WHITE, "center")
        card(s, x - 0.3, 2.65, 1.9, 2.05, [SKY, MINT, AMBER, ROSE, LIME][i], h, b, heading_size=13.5, body_size=10.2)
        if i < len(journey) - 1:
            arrow(s, x + 0.72, 2.08, x + 2.15, 2.08)
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptInches(0.95), PptInches(5.32), PptInches(11.3), PptInches(1.05))
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = LINE
    box.line.width = PptPt(1)
    add_textbox(s, 1.2, 5.5, 2.0, 0.28, "시연 포인트", 15, True, INK)
    add_textbox(s, 1.2, 5.93, 10.4, 0.28, "같은 데이터라도 요청자가 관리자·부모·성인 자녀·미성년 자녀인지에 따라 공개 범위가 달라짐", 12, False, MUTED)
    footer(s)

    # 8. Impact
    s = prs.slides.add_slide(blank)
    add_bg(s)
    title(s, "7. 기대 효과 및 확장성", "금융 위험 대응과 내부통제 친화성을 동시에 확보")
    card(s, 0.78, 1.55, 3.45, 3.05, MINT, "사용자 가치", "가족 금융 위험 조기 탐지\n고령층 보호 알림\n자녀 금융교육 연결", heading_size=18, body_size=13)
    card(s, 4.88, 1.55, 3.45, 3.05, SKY, "금융권 가치", "설명 가능한 trace\n민감정보 최소 노출\n상담/영업점 handoff", heading_size=18, body_size=13)
    card(s, 8.98, 1.55, 3.45, 3.05, AMBER, "확장 계획", "마이데이터·카드·보험 연동\n가족 동의 UI\nmemory retention policy", heading_size=18, body_size=13)
    add_textbox(s, 1.0, 5.3, 11.3, 0.6, "본 MVP는 세무·투자 결정을 확정 제공하지 않고, 상담/확인 필요성을 안내합니다.", 18, True, NAVY, "center")
    footer(s)

    prs.save(PPTX_OUT)


def set_doc_cell_text(cell, text, bold=False, fill=None):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.font.name = "Malgun Gothic"
    run.font.size = Pt(9)
    run.bold = bold
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if fill:
        tc_pr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), fill)
        tc_pr.append(shd)


def doc_heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)
    run = p.add_run(text)
    run.font.name = "Malgun Gothic"
    run.font.size = Pt(14)
    run.bold = True
    run.font.color.rgb = RGBColor(31, 78, 121)


def doc_para(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.name = "Malgun Gothic"
    run.font.size = Pt(10)


def doc_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(f"- {item}")
        run.font.name = "Malgun Gothic"
        run.font.size = Pt(10)


def doc_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        set_doc_cell_text(table.rows[0].cells[i], h, True, "D9EAF7")
    for row in rows:
        cells = table.add_row().cells
        for i, v in enumerate(row):
            set_doc_cell_text(cells[i], str(v))
    doc.add_paragraph()


def build_docx():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.72)
    section.bottom_margin = Inches(0.72)
    section.left_margin = Inches(0.72)
    section.right_margin = Inches(0.72)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("JB금융그룹 Fin:AI Challenge 기능 명세서")
    r.font.name = "Malgun Gothic"
    r.font.size = Pt(18)
    r.bold = True
    r.font.color.rgb = RGBColor(31, 78, 121)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(SERVICE_NAME)
    r.font.name = "Malgun Gothic"
    r.font.size = Pt(14)
    r.bold = True

    doc_table(doc, ["항목", "내용"], [
        ["팀명", TEAM_NAME],
        ["주제 구분", TOPIC],
        ["팀원 정보", TEAM_MEMBERS],
        ["작성일", DATE],
    ])

    doc_heading(doc, "1. 서비스 개요")
    doc_table(doc, ["항목", "내용"], [
        ["서비스명", SERVICE_NAME],
        ["한줄 소개", "가족 돌봄과 프라이버시 충돌을 Agent 구조로 해결하는 Family LifeLong WM MVP"],
        ["개발 목표", "고령 부모의 금융사기·의료비 리스크, 중년 관리자의 은퇴 부담, 자녀 금융 습관을 하나의 흐름에서 관리하되, 상세 정보는 동의 범위 안에서만 노출한다."],
        ["타겟 사용자", "40~50대 가족 관리자, 고령 부모, 성인 자녀, 미성년 자녀"],
        ["기대 효과", "위험은 조기에 감지하고, 민감정보는 최소 노출하며, 상담·알림·교육 행동으로 연결한다."],
    ])

    doc_heading(doc, "2. 시스템 구성도")
    doc_bullets(doc, [
        "사용자/데모 UI → FastAPI Backend → FamilyOrchestrator",
        "LifeStageRouter → MemoryRouter → MemorySecurityGate",
        "전문 Agent → ConsentPrivacyGate → 응답 카드/JSON trace/reflection memory",
        "Gemma Planner/Reasoner가 실행 우선순위와 위험 해석을 수행",
    ])

    doc_heading(doc, "3. 핵심 기능 명세")
    doc_table(doc, ["기능명", "기능 설명", "입력/출력", "관련 기술", "구현"], [
        ["가족 생애주기 라우팅", "요청자와 생애주기에 따라 실행 경로 분기", "requester_id / lifecycle_routes", "Rule router", "O"],
        ["MemorySecurityGate", "분석용 private memory와 응답 노출 memory 분리", "memories / response_memory_ids", "Memory disclosure policy", "O"],
        ["이상거래 탐지", "고액·신규 수취인·문자 링크 유입 탐지", "transactions / risk_score", "Rule scoring", "O"],
        ["ConsentPrivacyGate", "동의 범위별 금액·수취인·소비내역 마스킹", "consents / redacted output", "Policy engine", "O"],
        ["건강/보험 리스크", "의료비 증가와 보장 공백 연결", "health, insurance / summary", "Risk mapping", "O"],
        ["은퇴 영향 요약", "부모 부양비가 은퇴 저축 여력에 미치는 영향 band 산출", "assets, tx / saving_drop", "Financial tool", "O"],
        ["상속/증여 준비 점검", "확정 세액 계산이 아니라 준비서류와 상담 필요성 triage", "estate_planning / readiness", "Risk triage", "O"],
        ["은행원 handoff", "전담 은행원 배정과 최근 상담 이력을 동의 범위 안에서 연결", "advisors, consultations / next_action", "Handoff policy", "O"],
        ["Agent trace", "실행 계획·판단·정책 적용 과정을 JSON으로 제공", "trace / artifacts", "FastAPI, JSON", "O"],
    ])

    doc_heading(doc, "4. 주요 기능 흐름도")
    doc_bullets(doc, [
        "가족 구성원이 Agent 실행을 요청한다.",
        "요청자와 대상자의 관계·동의 범위를 확인한다.",
        "필요한 memory와 tool을 호출하되, 응답 공개 범위는 별도 gate에서 제한한다.",
        "전문 Agent가 이상거래, 건강/보험, 은퇴 영향, 상속/증여 준비, 은행원 handoff, 자녀 코칭을 수행한다.",
        "마스킹된 결과 카드와 trace를 반환하고 reflection memory를 저장한다.",
    ])

    doc_heading(doc, "5. 향후 발전 방향")
    doc_bullets(doc, [
        "마이데이터, 카드, 보험, 연금, 상담 예약 시스템 연동",
        "가족 구성원별 동의 설정 UI와 변경 이력 관리",
        "실제 알림 채널 및 영업점/전문가 handoff",
        "owner별 메모리 암호화, 보존 기간, 노출 감사 로그 고도화",
    ])

    doc_heading(doc, "6. 부록")
    doc_bullets(doc, [
        "데이터는 공개 persona seed와 합성 금융 이벤트를 사용하며 실제 개인정보는 포함하지 않는다.",
        "참고 구조: Hermes, OpenClaw, Letta, LangGraph, AutoGen, CrewAI의 memory/orchestration 패턴",
        "본 MVP는 세무·투자 결정을 확정 제공하지 않고 상담/확인 필요성을 안내한다.",
    ])

    doc_heading(doc, "7. 기능 변경이력")
    doc_table(doc, ["변경 일자", "변경 대상", "변경 내용", "사유"], [[DATE, "예선 제출본", "초기 MVP 기능 명세 작성", "예선 제출"]])
    doc.save(DOCX_OUT)


def register_pdf_fonts():
    font_dir = Path("C:/Windows/Fonts")
    pdfmetrics.registerFont(TTFont("Malgun", str(font_dir / "malgun.ttf")))
    pdfmetrics.registerFont(TTFont("Malgun-Bold", str(font_dir / "malgunbd.ttf")))


def pdf_table(headers, rows, widths=None):
    normal = ParagraphStyle("cell", fontName="Malgun", fontSize=8.2, leading=11, textColor=colors.HexColor("#1D2630"))
    header = ParagraphStyle("header", fontName="Malgun-Bold", fontSize=8.4, leading=11, textColor=colors.HexColor("#163A5A"))
    data = [[Paragraph(h, header) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(value).replace("\n", "<br/>"), normal) for value in row])
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9EAF7")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B7C5D6")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return table


def build_feature_pdf():
    register_pdf_fonts()
    doc = SimpleDocTemplate(
        str(PDF_OUT),
        pagesize=A4,
        leftMargin=17 * mm,
        rightMargin=17 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )
    title_style = ParagraphStyle("title", fontName="Malgun-Bold", fontSize=18, leading=24, alignment=1, textColor=colors.HexColor("#1F4E79"))
    subtitle_style = ParagraphStyle("subtitle", fontName="Malgun-Bold", fontSize=13, leading=18, alignment=1, textColor=colors.HexColor("#1D2630"))
    h_style = ParagraphStyle("h", fontName="Malgun-Bold", fontSize=12.5, leading=16, spaceBefore=10, spaceAfter=5, textColor=colors.HexColor("#1F4E79"))
    body_style = ParagraphStyle("body", fontName="Malgun", fontSize=9.2, leading=13, textColor=colors.HexColor("#1D2630"))

    story = [
        Paragraph("JB금융그룹 Fin:AI Challenge 기능 명세서", title_style),
        Paragraph(SERVICE_NAME, subtitle_style),
        Spacer(1, 8),
        pdf_table(["항목", "내용"], [
            ["팀명", TEAM_NAME],
            ["주제 구분", TOPIC],
            ["팀원 정보", TEAM_MEMBERS],
            ["작성일", DATE],
        ], [32 * mm, 130 * mm]),
    ]

    def heading(text):
        story.append(Paragraph(text, h_style))

    def bullets(items):
        for item in items:
            story.append(Paragraph(f"- {item}", body_style))
        story.append(Spacer(1, 4))

    heading("1. 서비스 개요")
    story.append(pdf_table(["항목", "내용"], [
        ["서비스명", SERVICE_NAME],
        ["한줄 소개", "가족 돌봄과 프라이버시 충돌을 Agent 구조로 해결하는 Family LifeLong WM MVP"],
        ["개발 목표", "고령 부모의 금융사기·의료비 리스크, 중년 관리자의 은퇴 부담, 자녀 금융 습관을 하나의 흐름에서 관리하되, 상세 정보는 동의 범위 안에서만 노출한다."],
        ["타겟 사용자", "40~50대 가족 관리자, 고령 부모, 성인 자녀, 미성년 자녀"],
        ["기대 효과", "위험은 조기에 감지하고, 민감정보는 최소 노출하며, 상담·알림·교육 행동으로 연결한다."],
    ], [32 * mm, 130 * mm]))

    heading("2. 시스템 구성도")
    bullets([
        "사용자/데모 UI → FastAPI Backend → FamilyOrchestrator",
        "LifeStageRouter → MemoryRouter → MemorySecurityGate",
        "전문 Agent → ConsentPrivacyGate → 응답 카드/JSON trace/reflection memory",
        "Gemma Planner/Reasoner가 실행 우선순위와 위험 해석을 수행",
    ])

    heading("3. 핵심 기능 명세")
    story.append(pdf_table(["기능명", "기능 설명", "입력/출력", "관련 기술", "구현"], [
        ["가족 생애주기 라우팅", "요청자와 생애주기에 따라 실행 경로 분기", "requester_id / lifecycle_routes", "Rule router", "O"],
        ["MemorySecurityGate", "분석용 private memory와 응답 노출 memory 분리", "memories / response_memory_ids", "Memory disclosure policy", "O"],
        ["이상거래 탐지", "고액·신규 수취인·문자 링크 유입 탐지", "transactions / risk_score", "Rule scoring", "O"],
        ["ConsentPrivacyGate", "동의 범위별 금액·수취인·소비내역 마스킹", "consents / redacted output", "Policy engine", "O"],
        ["건강/보험 리스크", "의료비 증가와 보장 공백 연결", "health, insurance / summary", "Risk mapping", "O"],
        ["은퇴 영향 요약", "부모 부양비가 은퇴 저축 여력에 미치는 영향 band 산출", "assets, tx / saving_drop", "Financial tool", "O"],
        ["상속/증여 준비 점검", "확정 세액 계산이 아니라 준비서류와 상담 필요성 triage", "estate_planning / readiness", "Risk triage", "O"],
        ["은행원 handoff", "전담 은행원 배정과 최근 상담 이력을 동의 범위 안에서 연결", "advisors, consultations / next_action", "Handoff policy", "O"],
        ["Agent trace", "실행 계획·판단·정책 적용 과정을 JSON으로 제공", "trace / artifacts", "FastAPI, JSON", "O"],
    ], [28 * mm, 45 * mm, 36 * mm, 34 * mm, 13 * mm]))

    heading("4. 주요 기능 흐름도")
    bullets([
        "가족 구성원이 Agent 실행을 요청한다.",
        "요청자와 대상자의 관계·동의 범위를 확인한다.",
        "필요한 memory와 tool을 호출하되, 응답 공개 범위는 별도 gate에서 제한한다.",
        "전문 Agent가 이상거래, 건강/보험, 은퇴 영향, 상속/증여 준비, 은행원 handoff, 자녀 코칭을 수행한다.",
        "마스킹된 결과 카드와 trace를 반환하고 reflection memory를 저장한다.",
    ])

    heading("5. 향후 발전 방향")
    bullets([
        "마이데이터, 카드, 보험, 연금, 상담 예약 시스템 연동",
        "가족 구성원별 동의 설정 UI와 변경 이력 관리",
        "실제 알림 채널 및 영업점/전문가 handoff",
        "owner별 메모리 암호화, 보존 기간, 노출 감사 로그 고도화",
    ])

    heading("6. 부록")
    bullets([
        "데이터는 공개 persona seed와 합성 금융 이벤트를 사용하며 실제 개인정보는 포함하지 않는다.",
        "참고 구조: Hermes, OpenClaw, Letta, LangGraph, AutoGen, CrewAI의 memory/orchestration 패턴",
        "본 MVP는 세무·투자 결정을 확정 제공하지 않고 상담/확인 필요성을 안내한다.",
    ])

    heading("7. 기능 변경이력")
    story.append(pdf_table(["변경 일자", "변경 대상", "변경 내용", "사유"], [[DATE, "예선 제출본", "초기 MVP 기능 명세 작성", "예선 제출"]], [28 * mm, 35 * mm, 65 * mm, 30 * mm]))
    doc.build(story)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_pptx()
    build_docx()
    build_feature_pdf()
    print(PPTX_OUT)
    print(DOCX_OUT)
    print(PDF_OUT)


if __name__ == "__main__":
    main()
