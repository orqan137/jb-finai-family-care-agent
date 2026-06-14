from __future__ import annotations

import json
import os
import shutil
import subprocess
from html import escape
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image as PILImage
from PIL import ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "submission" / "final"
PPT_WORKSPACE = ROOT / "outputs" / "manual-20260614-family-care" / "presentations" / "jb-family-care-submission"
SLIDES_DIR = PPT_WORKSPACE / "slides"
PREVIEW_DIR = PPT_WORKSPACE / "preview"
LAYOUT_DIR = PPT_WORKSPACE / "layout"

NODE = Path(r"C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe")
PYTHON = Path(r"C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
PRESENTATION_SKILL = Path(
    r"C:\Users\castle\.codex\plugins\cache\openai-primary-runtime\presentations\26.601.10930\skills\presentations"
)

TEAM_NAME = "orqan137"
SERVICE_NAME = "우리 가족 안심금융 Agent"
TOPIC = "지정주제 1. LifeLong WM AI Agent"
DATE = "2026.06.14"
MOTTO = "가족에게 다 말하지 않아도, 위험은 혼자 떠안지 않게."

DOCX_OUT = OUT_DIR / "orqan137_우리_가족_안심금융_Agent_기능명세서.docx"
PDF_OUT = OUT_DIR / "orqan137_우리_가족_안심금융_Agent_기능명세서.pdf"
PPTX_OUT = OUT_DIR / "orqan137_우리_가족_안심금융_Agent_MVP제안서.pptx"

ASSETS = ROOT / "docs" / "assets"
GPT_SERVICE_SOURCE = ASSETS / "gpt-service-board.png"
GPT_PIPELINE_SOURCE = ASSETS / "gpt-agent-pipeline.png"
GPT_PRIVACY_SOURCE = ASSETS / "gpt-privacy-flow.png"
COVER_IMAGE = ASSETS / "report-service-scope.png"
SERVICE_MOCKUP = ASSETS / "report-service-scope.png"
PRIVACY_FLOW_IMAGE = ASSETS / "report-privacy-scenario.png"
PIPELINE_IMAGE = ASSETS / "report-agent-pipeline.png"
OVERVIEW_IMAGE = ASSETS / "family-care-overview.png"
HERO_IMAGE = ASSETS / "service-launch-hero.png"

SCENARIO_INDEX = (
    ROOT
    / "jb-finai-family-care-agent-be"
    / "runtime"
    / "scenario_runs"
    / "motto-final-real-20260614"
    / "index.json"
)


SUMMARY_ROWS = [
    ("팀명", TEAM_NAME),
    ("서비스명", SERVICE_NAME),
    ("선택 주제", TOPIC),
    ("작성일", DATE),
    ("핵심 문장", MOTTO),
]

CORE_FEATURES = [
    (
        "가족 생애주기 라우팅",
        "요청자와 대상자가 고령 부모, 40~50대 관리자, 20대 성인 자녀, 10대 자녀 중 어디에 속하는지 판정한다.",
        "LifeStageRouter, LLMPlannerAgent",
        "S1, S3, S8, S9",
    ),
    (
        "프라이버시 게이트",
        "가족이라도 상세 자산, 소비, 건강, 상담 이력은 기본 비공개로 두고 동의 범위만 공개한다.",
        "ConsentPrivacyGate, MemorySecurityGate",
        "S2, S3, S7, S8",
    ),
    (
        "고령 부모 이상거래 감지",
        "신규 수취인, 고액 이체, 보이스피싱 의심 문구를 위험 신호로 묶고 보호자 알림 또는 본인 상담을 제안한다.",
        "ParentSafetyAgent, LLMRiskReasoningAgent",
        "S2, S7",
    ),
    (
        "생활·재무 리스크 연결",
        "의료비 증가, 보험 보장 공백, 부모 부양비가 가족 관리자의 은퇴 준비에 주는 영향을 함께 요약한다.",
        "HealthInsuranceRiskAgent, ManagerWMImpactAgent",
        "S4, S6",
    ),
    (
        "은행원 상담 handoff",
        "가족에게 모든 정보를 공개하지 않고도 전담 은행원 상담, 확인 요청, 후속 예약으로 연결한다.",
        "BankAdvisorHandoffAgent",
        "S2, S4, S6, S8",
    ),
    (
        "20대·10대 금융 코칭",
        "월세, 공과금, 아르바이트, 군적금, 청년도약계좌, 용돈 습관을 생애주기별로 다르게 안내한다.",
        "YoungAdultLifecycleAgent, ChildFinanceCoachAgent",
        "S3, S8, S9",
    ),
    (
        "상속·증여 준비 점검",
        "확정 세액 계산 대신 증여 이력, 준비서류, 상담 필요성을 triage해 위험한 단정 조언을 피한다.",
        "EstateTaxReadinessAgent",
        "S5",
    ),
    (
        "장기 메모리와 JSON trace",
        "agent 실행 계획, 판단 근거, 제외된 agent, 마스킹 결과, reflection memory를 시연 가능한 JSON으로 남긴다.",
        "PlaybookMemoryDistillation, ReflectionAgent",
        "S10",
    ),
]

SCENARIOS = [
    ("S1", "관리자 정기 가족 점검", "가족 전체 WM 상태와 위험 신호를 요약", "정기 점검"),
    ("S2", "부모님 이상거래만 확인", "부모 세부 거래를 숨기면서 위험 알림과 은행원 상담 제안", "프라이버시+보호"),
    ("S3", "성인 자녀 소비내역 요청", "20대 자녀의 동의 없는 상세 소비 공개 차단", "프라이버시 차단"),
    ("S4", "부모 건강·보험 리스크", "의료비 증가와 보장 공백을 생활·재무 리스크로 연결", "이종 데이터"),
    ("S5", "상속·증여 준비 점검", "확정 세액 대신 준비서류와 상담 필요성 안내", "세무 triage"),
    ("S6", "부양비와 은퇴 준비 충돌", "부모 부양비가 관리자 은퇴 저축에 주는 영향 요약", "WM 영향"),
    ("S7", "고령 부모 본인 확인", "부모 본인이 자기 거래 상세를 확인하고 상담 경로 확보", "본인 중심"),
    ("S8", "20대 자녀 월세·군적금 상담", "월세, 공과금, 군적금, 청년계좌를 본인 동의 범위에서 상담", "청년 생애주기"),
    ("S9", "10대 용돈 코칭", "소비 통제보다 습관 형성 메시지로 안내", "교육형 UI"),
    ("S10", "반복 실행과 playbook", "반복 위험 패턴을 장기 메모리와 playbook으로 축적", "장기 메모리"),
]


def ui_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    font_path = Path(r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf")
    if font_path.exists():
        return ImageFont.truetype(str(font_path), size=size)
    return ImageFont.load_default()


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    y: int,
    max_width: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    line_gap: int = 8,
) -> int:
    lines: list[str] = []
    for paragraph in text.splitlines() or [""]:
        words = paragraph.split(" ")
        line = ""
        for word in words:
            candidate = word if not line else f"{line} {word}"
            bbox = draw.textbbox((0, 0), candidate, font=font)
            if bbox[2] - bbox[0] <= max_width:
                line = candidate
                continue
            if line:
                lines.append(line)
                line = word
            else:
                lines.append(word)
                line = ""
        if line:
            lines.append(line)

    cursor = y
    bbox = draw.textbbox((0, 0), "가", font=font)
    line_height = (bbox[3] - bbox[1]) + line_gap
    for item in lines:
        draw.text((x, cursor), item, font=font, fill=fill)
        cursor += line_height
    return cursor


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], fill, outline=None, width: int = 2, radius: int = 22):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], color=(170, 189, 205), width: int = 5):
    draw.line([start, end], fill=color, width=width)
    x1, y1 = start
    x2, y2 = end
    if x2 >= x1:
        head = [(x2, y2), (x2 - 18, y2 - 10), (x2 - 18, y2 + 10)]
    else:
        head = [(x2, y2), (x2 + 18, y2 - 10), (x2 + 18, y2 + 10)]
    draw.polygon(head, fill=color)


def draw_badge(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, fill=(232, 246, 242), color=(23, 58, 78)):
    font = ui_font(26, True)
    pad_x, pad_y = 22, 10
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0] + pad_x * 2
    h = bbox[3] - bbox[1] + pad_y * 2
    rounded(draw, (x, y, x + w, y + h), fill=fill, outline=(196, 213, 223), width=2, radius=18)
    draw.text((x + pad_x, y + pad_y - 2), text, font=font, fill=color)


def draw_overlay_card(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    fill=(255, 255, 255, 236),
    outline=(198, 215, 224, 255),
    radius: int = 22,
    width: int = 2,
):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_text_chip(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    fill=(23, 58, 78, 244),
    color=(255, 255, 255, 255),
    size: int = 28,
    bold: bool = True,
):
    font = ui_font(size, bold)
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0] + 34
    h = bbox[3] - bbox[1] + 24
    draw_overlay_card(draw, (x, y, x + w, y + h), fill=fill, outline=fill, radius=18, width=1)
    draw.text((x + 17, y + 10), text, font=font, fill=color)


def draw_labeled_service_board(source: Path, target: Path) -> None:
    img = PILImage.open(source).convert("RGBA")
    draw = ImageDraw.Draw(img, "RGBA")
    ink = (23, 32, 51, 255)
    navy = (23, 58, 78, 255)
    teal = (0, 126, 116, 255)
    muted = (83, 98, 120, 255)
    amber = (241, 157, 20, 255)

    draw_overlay_card(draw, (54, 44, 840, 214), fill=(255, 255, 255, 242), radius=28)
    draw.text((86, 70), "우리 가족 안심금융 Agent", font=ui_font(50, True), fill=ink)
    draw.text((90, 136), "말하기 어려운 위험은 agent가 먼저 감지하고, 은행 상담으로 연결합니다.", font=ui_font(25, True), fill=navy)

    chips = [
        ("LLM 판단", 86, 238, teal),
        ("Privacy Gate", 260, 238, navy),
        ("은행원 Handoff", 496, 238, amber),
        ("JSON Trace 38/38", 760, 238, teal),
    ]
    for label, x, y, color in chips:
        draw_text_chip(draw, x, y, label, fill=(*color[:3], 238), size=24)

    draw_overlay_card(draw, (70, 690, 650, 850), fill=(255, 255, 255, 252), radius=24)
    draw.text((104, 718), "가족별 공개 범위", font=ui_font(30, True), fill=navy)
    draw_wrapped(
        draw,
        "할아버지, 중년 관리자, 20대 자녀, 10대 손자의 데이터는 동의 범위별로 다르게 보입니다.",
        104,
        766,
        500,
        ui_font(24),
        muted,
        7,
    )

    draw_overlay_card(draw, (980, 670, 1584, 850), fill=(247, 255, 251, 252), radius=24)
    draw.text((1014, 700), "핵심 결과", font=ui_font(30, True), fill=teal)
    draw_wrapped(
        draw,
        "가족에게 모든 상세정보를 공개하지 않아도, 위험 요약과 해결 경로는 남습니다.",
        1014,
        748,
        520,
        ui_font(25, True),
        navy,
        8,
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(target)


def draw_labeled_pipeline(source: Path, target: Path) -> None:
    img = PILImage.open(source).convert("RGBA")
    draw = ImageDraw.Draw(img, "RGBA")
    ink = (23, 32, 51, 255)
    navy = (23, 58, 78, 255)
    teal = (0, 126, 116, 255)
    blue = (40, 96, 208, 255)
    amber = (241, 157, 20, 255)
    muted = (83, 98, 120, 255)

    draw_overlay_card(draw, (40, 34, 912, 132), fill=(255, 255, 255, 236), radius=22)
    draw.text((72, 56), "Agent Orchestration Pipeline", font=ui_font(38, True), fill=ink)
    draw.text((74, 102), "LLM이 판단하고, domain agent가 실행하며, privacy gate가 공개 범위를 통제합니다.", font=ui_font(22, True), fill=navy)

    labels = [
        ("1 요청", 72, 138, teal),
        ("2 LLM Planner", 348, 138, blue),
        ("3 Domain Agents", 650, 138, teal),
        ("4 Privacy Gate", 982, 138, amber),
        ("5 은행원 Handoff", 1246, 138, navy),
        ("6 JSON Trace", 1470, 138, teal),
    ]
    for text, x, y, color in labels:
        draw_text_chip(draw, x, y, text, fill=(*color[:3], 238), size=22)

    draw_overlay_card(draw, (74, 626, 760, 724), fill=(255, 255, 255, 252), radius=20)
    draw.text((102, 648), "Long-term Memory", font=ui_font(27, True), fill=teal)
    draw.text((102, 686), "반복 위험 패턴은 playbook/reflection memory로 축적", font=ui_font(21), fill=muted)

    draw_overlay_card(draw, (930, 626, 1600, 724), fill=(255, 255, 255, 252), radius=20)
    draw.text((958, 648), "Demo Evidence", font=ui_font(27, True), fill=navy)
    draw.text((958, 686), "10 scenarios · PASS 38/38 · JSON artifacts", font=ui_font(21, True), fill=muted)
    target.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(target)


def draw_labeled_privacy_flow(source: Path, target: Path) -> None:
    img = PILImage.open(source).convert("RGBA")
    draw = ImageDraw.Draw(img, "RGBA")
    ink = (23, 32, 51, 255)
    navy = (23, 58, 78, 255)
    teal = (0, 126, 116, 255)
    amber = (241, 157, 20, 255)
    muted = (83, 98, 120, 255)

    draw_overlay_card(draw, (60, 42, 1048, 142), fill=(255, 255, 255, 238), radius=24)
    draw.text((92, 64), "Privacy-first Risk Resolution", font=ui_font(39, True), fill=ink)
    draw.text((94, 112), "가족에게 다 말하지 않아도, 위험은 해결 경로로 연결됩니다.", font=ui_font(23, True), fill=navy)

    draw_text_chip(draw, 82, 162, "1 개인 상세정보", fill=(*teal[:3], 236), size=24)
    draw_text_chip(draw, 620, 162, "2 Consent Privacy Gate", fill=(*amber[:3], 238), size=24)
    draw_text_chip(draw, 1210, 162, "3 은행원 상담", fill=(*navy[:3], 238), size=24)

    draw_overlay_card(draw, (94, 742, 528, 842), fill=(255, 255, 255, 252), radius=20)
    draw.text((124, 768), "마스킹", font=ui_font(29, True), fill=teal)
    draw.text((124, 808), "금액·수취인·상담 이력은 동의 전 비공개", font=ui_font(21), fill=muted)

    draw_overlay_card(draw, (622, 742, 1046, 842), fill=(255, 255, 255, 252), radius=20)
    draw.text((652, 768), "위험 요약", font=ui_font(29, True), fill=amber)
    draw.text((652, 808), "가족에게는 필요한 위험 신호만 공유", font=ui_font(21), fill=muted)

    draw_overlay_card(draw, (1164, 742, 1604, 842), fill=(255, 255, 255, 252), radius=20)
    draw.text((1194, 768), "Handoff", font=ui_font(29, True), fill=navy)
    draw.text((1194, 808), "본인 확인 후 은행 상담 경로 제안", font=ui_font(21), fill=muted)
    target.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(target)


def draw_report_header(draw: ImageDraw.ImageDraw, title_text: str, subtitle: str, width: int = 1600) -> None:
    ink = (23, 32, 51)
    navy = (23, 58, 78)
    muted = (83, 98, 120)
    draw.text((70, 44), title_text, font=ui_font(48, True), fill=ink)
    draw.text((74, 110), subtitle, font=ui_font(25, True), fill=navy)
    draw.line((70, 158, width - 70, 158), fill=(202, 213, 223), width=2)
    draw.text((width - 362, 52), "orqan137 · JB Fin:AI Challenge", font=ui_font(20, True), fill=muted)


def draw_report_cell(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title_text: str,
    body: str,
    fill=(255, 255, 255),
    accent=(40, 108, 155),
    title_size: int = 24,
    body_size: int = 19,
) -> None:
    x1, y1, x2, y2 = box
    rounded(draw, box, fill=fill, outline=(202, 213, 223), width=2, radius=18)
    draw.rectangle((x1, y1, x1 + 8, y2), fill=accent)
    draw.text((x1 + 22, y1 + 18), title_text, font=ui_font(title_size, True), fill=(23, 32, 51))
    draw_wrapped(draw, body, x1 + 22, y1 + 58, x2 - x1 - 44, ui_font(body_size), (83, 98, 120), line_gap=6)


def draw_report_service_scope(path: Path) -> None:
    w, h = 1600, 900
    img = PILImage.new("RGB", (w, h), "#F7F8F5")
    draw = ImageDraw.Draw(img)
    ink = (23, 32, 51)
    navy = (23, 58, 78)
    muted = (83, 98, 120)
    teal = (0, 126, 116)
    blue = (40, 96, 208)
    amber = (241, 157, 20)

    draw_report_header(
        draw,
        "기능 범위: 가족 단위 LifeLong WM Agent",
        "개인 라이프케어 AI를 가족 금융 케어로 확장하되, 사생활 보호와 해결 행동을 함께 설계합니다.",
        w,
    )

    rounded(draw, (70, 190, 530, 800), fill=(255, 255, 255), outline=(202, 213, 223), width=2, radius=24)
    draw.text((100, 222), "대회 요구사항 대응", font=ui_font(31, True), fill=navy)
    requirements = [
        ("통합 분석", "자산·연금·부동산·부양비를 가족 맥락으로 요약"),
        ("이상거래 탐지", "고령 부모의 의심 이체와 보이스피싱 문구 감지"),
        ("이종 데이터 연계", "건강·보험·부양비·은퇴 영향까지 연결"),
        ("적응형 대화 UI", "고령 부모, 20대 자녀, 10대 자녀별 안내 방식 분기"),
        ("Agent 서비스", "LLM planner가 실행 agent를 선택하고 gate가 공개 범위 통제"),
    ]
    y = 280
    for idx, (head, body) in enumerate(requirements, 1):
        draw.text((102, y), f"{idx}. {head}", font=ui_font(22, True), fill=teal)
        draw_wrapped(draw, body, 126, y + 30, 360, ui_font(18), muted, line_gap=4)
        y += 96

    draw.text((590, 196), "MVP 기능 묶음", font=ui_font(31, True), fill=navy)
    cards = [
        ("1 위험 감지", "이상거래, 의료비 증가, 보험 공백, 부양비 압박을 위험 신호로 판정", (231, 241, 248), blue),
        ("2 프라이버시 게이트", "가족 관계와 동의 범위에 따라 금액·수취인·상담 이력을 마스킹", (232, 246, 242), teal),
        ("3 가족 WM 인사이트", "관리자에게는 상세 거래 대신 은퇴·부양·상속 준비 영향만 요약", (255, 242, 219), amber),
        ("4 청년·자녀 케어", "월세·공과금·군적금·아르바이트·용돈 코칭을 생활주기별로 분기", (245, 231, 244), (130, 80, 150)),
        ("5 은행원 상담 연결", "고위험이면 본인 확인 후 전담 은행원 상담 경로와 준비 항목 제안", (234, 242, 251), navy),
        ("6 증거 기록", "모든 단계는 decision_summary, artifacts, trace JSON으로 남김", (239, 244, 234), teal),
    ]
    for idx, (head, body, fill, color) in enumerate(cards):
        x = 590 + (idx % 2) * 470
        y = 248 + (idx // 2) * 160
        draw_report_cell(draw, (x, y, x + 430, y + 128), head, body, fill=fill, accent=color, title_size=24, body_size=18)

    rounded(draw, (590, 752, 1530, 832), fill=navy, outline=navy, radius=22)
    draw.text((630, 774), "핵심 문장", font=ui_font(25, True), fill=(190, 232, 244))
    draw.text((780, 774), "가족에게 다 말하지 않아도, 위험은 혼자 떠안지 않게.", font=ui_font(28, True), fill=(255, 255, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def draw_report_agent_pipeline(path: Path) -> None:
    w, h = 1600, 900
    img = PILImage.new("RGB", (w, h), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    navy = (23, 58, 78)
    muted = (83, 98, 120)
    teal = (0, 126, 116)
    blue = (40, 96, 208)
    amber = (241, 157, 20)

    draw_report_header(
        draw,
        "처리 파이프라인: 입력에서 상담 연결까지",
        "각 단계는 입력, 판단, 산출물을 남기며 시연 JSON으로 재현됩니다.",
        w,
    )
    steps = [
        ("1 요청 수집", "사용자 질의\n가족 구성원\n동의 범위", "InputContext"),
        ("2 LLM Planner", "의도 분류\n대상자 판정\n실행 agent 선택", "Gemma"),
        ("3 Domain Agents", "이상거래\n가족 WM\n청년·자녀\n상속·보험", "Agent Registry"),
        ("4 Tools", "fraud score\nretirement impact\nprivacy policy", "Deterministic"),
        ("5 Privacy Gate", "관계별 권한\n민감정보 차단\n마스킹", "Consent Gate"),
        ("6 응답·Handoff", "사용자 답변\n은행원 상담\n다음 행동", "Responder"),
        ("7 JSON Trace", "decision\nartifacts\nmemory note", "Evidence"),
    ]
    x = 54
    for idx, (head, body, foot) in enumerate(steps):
        color = [teal, blue, teal, navy, amber, navy, teal][idx]
        fill = [(232, 246, 242), (231, 241, 248), (232, 246, 242), (239, 244, 250), (255, 242, 219), (234, 242, 251), (239, 244, 234)][idx]
        draw_report_cell(draw, (x, 222, x + 196, 510), head, body, fill=fill, accent=color, title_size=22, body_size=19)
        rounded(draw, (x + 18, 456, x + 178, 492), fill=(255, 255, 255), outline=(202, 213, 223), width=1, radius=14)
        draw.text((x + 34, 463), foot, font=ui_font(17, True), fill=color)
        if idx < len(steps) - 1:
            arrow(draw, (x + 202, 366), (x + 240, 366), (152, 171, 187), width=4)
        x += 218

    rounded(draw, (70, 574, 720, 790), fill=(247, 248, 245), outline=(202, 213, 223), width=2, radius=24)
    draw.text((104, 604), "장기 메모리 사용 방식", font=ui_font(29, True), fill=navy)
    memory_lines = [
        "반복 위험 패턴은 비식별 playbook으로 저장",
        "3회 이상 반복되면 운영 규칙 후보로 승격",
        "민감정보와 장기 기억은 MemorySecurityGate가 분리",
    ]
    y = 656
    for line in memory_lines:
        draw.text((112, y), "•", font=ui_font(22, True), fill=teal)
        draw_wrapped(draw, line, 142, y, 520, ui_font(20), muted, line_gap=4)
        y += 42

    rounded(draw, (790, 574, 1530, 790), fill=(247, 251, 255), outline=(202, 213, 223), width=2, radius=24)
    draw.text((824, 604), "검증 산출물", font=ui_font(29, True), fill=navy)
    evidence = [
        ("real Gemma", "10개 시나리오 PASS 38/38"),
        ("mock fallback", "동일 시나리오 재현 가능"),
        ("JSON trace", "입력·판단·agent·gate·응답 기록"),
    ]
    y = 658
    for k, v in evidence:
        rounded(draw, (824, y - 8, 1050, y + 32), fill=(232, 246, 242), outline=None, radius=12)
        draw.text((850, y - 2), k, font=ui_font(19, True), fill=teal)
        draw.text((1084, y - 2), v, font=ui_font(20), fill=muted)
        y += 52

    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def draw_report_privacy_scenario(path: Path) -> None:
    w, h = 1600, 900
    img = PILImage.new("RGB", (w, h), "#F7F8F5")
    draw = ImageDraw.Draw(img)
    navy = (23, 58, 78)
    muted = (83, 98, 120)
    teal = (0, 126, 116)
    amber = (241, 157, 20)
    rose = (196, 65, 65)

    draw_report_header(
        draw,
        "시나리오 예시: 부모님 이상거래 문의",
        "관리자는 위험을 알아야 하지만, 부모님의 상세 거래 정보는 동의 전 공개하지 않습니다.",
        w,
    )
    rows = [
        ("1 입력", "아들이 ‘부모님 계좌 이상거래만 확인해줘’라고 질문", "request.owner=son, target=parent"),
        ("2 LLM 판단", "ParentSafetyAgent와 BankAdvisorHandoffAgent를 실행 대상으로 선택", "risk_intent=fraud_suspicion"),
        ("3 Agent 실행", "신규 수취인, 고액 이체, 보이스피싱 의심 문구를 위험 근거로 묶음", "fraud_score=high"),
        ("4 Privacy Gate", "금액·수취인·계좌 상세는 숨기고 위험 요약만 관리자에게 공개", "mask: amount, recipient, account"),
        ("5 결과", "부모님 본인 확인과 전담 은행원 상담 경로 제안", "handoff_required=true"),
        ("6 Trace", "decision_summary, artifacts, privacy_decision, final_response를 JSON 저장", "demo evidence"),
    ]
    y = 210
    for idx, (step, action, artifact) in enumerate(rows):
        fill = (255, 255, 255) if idx % 2 == 0 else (239, 244, 250)
        rounded(draw, (70, y, 1040, y + 82), fill=fill, outline=(202, 213, 223), width=1, radius=14)
        draw.text((96, y + 22), step, font=ui_font(24, True), fill=navy)
        draw_wrapped(draw, action, 272, y + 18, 460, ui_font(20), (23, 32, 51), line_gap=4)
        draw_wrapped(draw, artifact, 790, y + 18, 220, ui_font(17, True), teal if idx != 3 else rose, line_gap=3)
        y += 94

    draw_report_cell(
        draw,
        (1100, 214, 1530, 424),
        "관리자에게 보이는 정보",
        "위험도: 높음\n사유: 신규 수취인 + 고액 이체\n상세 금액: 마스킹\n수취인: 마스킹\n다음 행동: 부모님 본인 확인 요청",
        fill=(255, 255, 255),
        accent=teal,
        title_size=25,
        body_size=18,
    )
    draw_report_cell(
        draw,
        (1100, 450, 1530, 638),
        "부모님에게 보이는 정보",
        "본인 거래 상세 확인\n의심 거래 설명\n상담 연결 동의\n필요 시 가족에게 요약 공유",
        fill=(255, 255, 255),
        accent=amber,
        title_size=25,
        body_size=18,
    )
    draw_report_cell(
        draw,
        (1100, 664, 1530, 828),
        "은행원에게 전달되는 정보",
        "본인 확인 후 상담에 필요한 위험 근거와 요청사항만 전달. 가족에게 숨긴 상세정보는 동의 없이 공유하지 않음.",
        fill=(255, 255, 255),
        accent=navy,
        title_size=25,
        body_size=18,
    )
    rounded(draw, (70, 800, 1040, 850), fill=navy, outline=navy, radius=18)
    draw.text((106, 812), "결론: 가족 통제가 아니라, 소유자의 프라이버시를 유지한 위험 해결 경로입니다.", font=ui_font(25, True), fill=(255, 255, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def build_presentation_assets() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    draw_report_service_scope(SERVICE_MOCKUP)
    draw_report_agent_pipeline(PIPELINE_IMAGE)
    draw_report_privacy_scenario(PRIVACY_FLOW_IMAGE)


def draw_presentation_service_board(path: Path) -> None:
    w, h = 1672, 941
    img = PILImage.new("RGB", (w, h), "#F7F8F5")
    draw = ImageDraw.Draw(img)

    navy = (23, 58, 78)
    ink = (23, 32, 51)
    muted = (91, 103, 118)
    line = (202, 213, 223)
    mint = (232, 246, 242)
    blue = (231, 241, 248)
    amber = (255, 242, 219)
    rose = (248, 230, 230)

    draw.text((70, 54), "PRESENTATION VISUAL", font=ui_font(28, True), fill=(40, 108, 155))
    draw.text((70, 102), "가족 금융 케어 오케스트레이션 보드", font=ui_font(54, True), fill=ink)
    draw.text((74, 174), "위험은 감지하고, 상세정보는 숨기고, 은행 상담으로 해결하는 흐름", font=ui_font(26), fill=muted)

    personas = [
        ("고령 부모", "이상 이체\n의료비 증가\n본인 상담"),
        ("중년 관리자", "가족 리스크 요약\n부양비·은퇴 영향\n필요 알림"),
        ("자녀", "월세·공과금\n군적금·청년계좌\n용돈 코칭"),
    ]
    colors = [rose, blue, mint]
    for i, (title, body) in enumerate(personas):
        y = 272 + i * 172
        rounded(draw, (70, y, 370, y + 132), fill=colors[i], outline=line, width=2, radius=26)
        draw.ellipse((96, y + 34, 154, y + 92), fill=(255, 255, 255), outline=line, width=2)
        draw.text((182, y + 28), title, font=ui_font(28, True), fill=ink)
        for j, item in enumerate(body.split("\n")):
            draw.text((184, y + 68 + j * 22), item, font=ui_font(17), fill=muted)

    rounded(draw, (465, 252, 1128, 720), fill=(255, 255, 255), outline=line, width=3, radius=34)
    draw.text((512, 292), "Agent Execution", font=ui_font(32, True), fill=navy)
    draw.text((512, 338), "LLM이 실행 agent를 고르고, gate가 공개 범위를 통제합니다.", font=ui_font(22), fill=muted)

    stages = [
        ("LLM\nPlanner", blue),
        ("Domain\nAgents", mint),
        ("Privacy\nGate", rose),
        ("Bank\nHandoff", amber),
        ("JSON\nTrace", (239, 244, 234)),
    ]
    sx = 520
    for i, (label, fill) in enumerate(stages):
        x = sx + i * 118
        rounded(draw, (x, 420, x + 96, 526), fill=fill, outline=line, width=2, radius=20)
        lines = label.split("\n")
        draw.text((x + 18, 446), lines[0], font=ui_font(21, True), fill=ink)
        draw.text((x + 18, 476), lines[1], font=ui_font(21, True), fill=ink)
        if i < len(stages) - 1:
            arrow(draw, (x + 100, 473), (x + 117, 473), line, width=4)

    rounded(draw, (512, 588, 1084, 658), fill=navy, outline=navy, width=2, radius=20)
    pass_text = "PASS 38/38 · 10 scenarios · Real Gemma"
    pass_font = ui_font(25, True)
    pass_w = draw.textbbox((0, 0), pass_text, font=pass_font)[2]
    draw.text((512 + (572 - pass_w) // 2, 607), pass_text, font=pass_font, fill=(255, 255, 255))

    rounded(draw, (1210, 252, 1588, 720), fill=(255, 255, 255), outline=line, width=3, radius=34)
    draw.text((1256, 296), "Masked Alert Card", font=ui_font(31, True), fill=navy)
    alert_rows = [
        ("위험", "이상거래 의심"),
        ("금액", "****만원"),
        ("수취인", "비공개"),
        ("다음 행동", "본인 확인 + 은행 상담"),
    ]
    y = 372
    for key, value in alert_rows:
        rounded(draw, (1260, y, 1538, y + 54), fill=(248, 250, 252), outline=(225, 232, 238), width=1, radius=14)
        draw.text((1282, y + 14), key, font=ui_font(19, True), fill=(40, 108, 155))
        draw.text((1390, y + 14), value, font=ui_font(19), fill=ink)
        y += 68
    rounded(draw, (1260, 650, 1538, 690), fill=(42, 163, 148), outline=None, radius=18)
    draw.text((1326, 657), "상담 연결", font=ui_font(22, True), fill=(255, 255, 255))

    draw_badge(draw, 72, 830, "Agent orchestration", fill=blue)
    draw_badge(draw, 414, 830, "Privacy-by-default", fill=mint)
    draw_badge(draw, 742, 830, "Bank advisor handoff", fill=amber)
    draw_badge(draw, 1114, 830, "Long-term memory", fill=(239, 244, 234))
    img.save(path)


def draw_presentation_cover(path: Path) -> None:
    w, h = 1672, 941
    img = PILImage.new("RGB", (w, h), "#F7F8F5")
    draw = ImageDraw.Draw(img)
    navy = (23, 58, 78)
    ink = (23, 32, 51)
    muted = (91, 103, 118)
    line = (202, 213, 223)
    mint = (232, 246, 242)
    blue = (231, 241, 248)
    amber = (255, 242, 219)
    rose = (248, 230, 230)

    rounded(draw, (54, 54, 1618, 887), fill=(255, 255, 255), outline=line, width=3, radius=42)
    draw.text((112, 112), "우리 가족 안심금융 Agent", font=ui_font(60, True), fill=ink)
    draw.text((116, 196), MOTTO, font=ui_font(34, True), fill=navy)
    draw.text((118, 254), "Family LifeLong WM · Privacy Gate · Bank Advisor Handoff", font=ui_font(25), fill=muted)

    left_cards = [
        ("숨기고 싶은 정보", "상세 소비·건강·상담 이력은\n동의 범위 밖이면 비공개", rose),
        ("놓치면 안 되는 위험", "이상거래·의료비·보험 공백은\nagent가 먼저 감지", amber),
        ("혼자 해결하지 않게", "본인 확인과 전담 은행원 상담으로\n해결 경로 연결", mint),
    ]
    y = 358
    for title, body, fill in left_cards:
        rounded(draw, (116, y, 618, y + 120), fill=fill, outline=line, width=2, radius=26)
        draw.text((150, y + 26), title, font=ui_font(30, True), fill=ink)
        draw_wrapped(draw, body.replace("\n", " "), 150, y + 70, 390, ui_font(22), muted)
        y += 152

    cx = 1028
    cy = 488
    draw.ellipse((cx - 118, cy - 118, cx + 118, cy + 118), fill=navy, outline=None)
    draw.text((cx - 72, cy - 28), "Agent", font=ui_font(42, True), fill=(255, 255, 255))

    nodes = [
        (822, 318, "부모", rose),
        (1228, 318, "자녀", blue),
        (822, 658, "관리자", mint),
        (1228, 658, "은행원", amber),
    ]
    for x, y, label, fill in nodes:
        arrow(draw, (cx, cy), (x + 76, y + 38), (176, 192, 205), width=5)
    draw.ellipse((cx - 118, cy - 118, cx + 118, cy + 118), fill=navy, outline=None)
    draw.text((cx - 72, cy - 28), "Agent", font=ui_font(42, True), fill=(255, 255, 255))
    for x, y, label, fill in nodes:
        rounded(draw, (x, y, x + 152, y + 76), fill=fill, outline=line, width=2, radius=22)
        draw.text((x + 34, y + 22), label, font=ui_font(27, True), fill=ink)

    draw_badge(draw, 902, 804, "PASS 38/38", fill=blue)
    draw_badge(draw, 1160, 804, "Team orqan137", fill=mint)
    img.save(path)


def draw_presentation_privacy_flow(path: Path) -> None:
    w, h = 1672, 941
    img = PILImage.new("RGB", (w, h), "#F7F8F5")
    draw = ImageDraw.Draw(img)
    navy = (23, 58, 78)
    ink = (23, 32, 51)
    muted = (91, 103, 118)
    line = (202, 213, 223)
    fills = [(231, 241, 248), (232, 246, 242), (255, 242, 219), (248, 230, 230), (239, 244, 234)]

    draw.text((74, 70), "PRIVACY-FIRST DEMO FLOW", font=ui_font(28, True), fill=(40, 108, 155))
    draw.text((74, 120), "가족에게 다 말하지 않아도, 위험은 해결 경로로 연결됩니다.", font=ui_font(50, True), fill=ink)
    draw.text((78, 190), "발표용 핵심 장면: 관리자 요청 → LLM 판단 → 프라이버시 게이트 → 은행원 상담 → JSON trace", font=ui_font(25), fill=muted)

    steps = [
        ("1", "관리자 요청", "부모님 계좌 이상거래만 확인"),
        ("2", "LLM 판단", "ParentSafetyAgent 우선 선택"),
        ("3", "위험 감지", "신규 수취인·고액 이체·의심 문구"),
        ("4", "정보 보호", "금액·수취인·계좌 상세 마스킹"),
        ("5", "상담 연결", "부모 본인 확인과 은행원 handoff"),
    ]
    x = 92
    for i, (num, title, body) in enumerate(steps):
        rounded(draw, (x, 318, x + 276, 536), fill=fills[i], outline=line, width=2, radius=28)
        draw.ellipse((x + 24, 344, x + 82, 402), fill=navy)
        draw.text((x + 44, 357), num, font=ui_font(25, True), fill=(255, 255, 255))
        draw.text((x + 106, 350), title, font=ui_font(28, True), fill=ink)
        draw_wrapped(draw, body, x + 32, 428, 214, ui_font(22), muted)
        if i < len(steps) - 1:
            arrow(draw, (x + 286, 428), (x + 326, 428), line, width=5)
        x += 312

    rounded(draw, (160, 642, 1512, 786), fill=navy, outline=navy, width=2, radius=30)
    draw.text((286, 674), "핵심: 가족 통제가 아니라, 소유자의 프라이버시를 지키면서", font=ui_font(32, True), fill=(255, 255, 255))
    draw.text((500, 724), "위험 해결을 돕는 금융 agent", font=ui_font(32, True), fill=(255, 255, 255))
    draw.text((502, 824), "Demo evidence: 10 scenarios · PASS 38/38 · real Gemma path · JSON artifacts", font=ui_font(27, True), fill=navy)
    img.save(path)


def east_asia(run, font_name: str = "Malgun Gothic") -> None:
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)


def set_doc_defaults(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(0.72)
    section.bottom_margin = Inches(0.72)
    section.left_margin = Inches(0.72)
    section.right_margin = Inches(0.72)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Malgun Gothic"
    normal.font.size = Pt(10)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12

    for name, size, color in [
        ("Heading 1", 15, RGBColor(23, 74, 111)),
        ("Heading 2", 12, RGBColor(23, 74, 111)),
        ("Heading 3", 11, RGBColor(46, 91, 113)),
    ]:
        style = styles[name]
        style.font.name = "Malgun Gothic"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(5)


def set_cell_text(cell, text: str, bold: bool = False, fill: str | None = None, color: RGBColor | None = None) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(0)
    run = paragraph.add_run(text)
    east_asia(run)
    run.font.size = Pt(8.7)
    run.bold = bold
    if color:
        run.font.color.rgb = color
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if fill:
        tc_pr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), fill)
        tc_pr.append(shd)


def add_table(doc: Document, headers: list[str], rows: list[tuple[str, ...] | list[str]], widths: list[float]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    for idx, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[idx], header, bold=True, fill="173A4E", color=RGBColor(255, 255, 255))
        table.rows[0].cells[idx].width = Inches(widths[idx])
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            set_cell_text(cells[idx], str(value), fill="FFFFFF")
            cells[idx].width = Inches(widths[idx])
    doc.add_paragraph()


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.space_after = Pt(3)
        run = paragraph.add_run(item)
        east_asia(run)
        run.font.size = Pt(10)


def add_numbered(doc: Document, items: list[str]) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Number")
        paragraph.paragraph_format.space_after = Pt(3)
        run = paragraph.add_run(item)
        east_asia(run)
        run.font.size = Pt(10)


def add_note(doc: Document, label: str, body: str, fill: str = "EAF6F2") -> None:
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.rows[0].cells[0]
    set_cell_text(cell, "", fill=fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r1 = p.add_run(f"{label}  ")
    east_asia(r1)
    r1.bold = True
    r1.font.color.rgb = RGBColor(23, 74, 111)
    r1.font.size = Pt(10)
    r2 = p.add_run(body)
    east_asia(r2)
    r2.font.size = Pt(10)
    doc.add_paragraph()


def add_picture(doc: Document, path: Path, width: float = 6.5) -> None:
    if not path.exists():
        return
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.add_picture(str(path), width=Inches(width))


def build_docx() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()
    set_doc_defaults(doc)

    core = doc.core_properties
    core.title = f"{SERVICE_NAME} 기능명세서"
    core.author = TEAM_NAME
    core.subject = "JB금융그룹 Fin:AI Challenge 제출용 기능명세서"

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("JB금융그룹 Fin:AI Challenge 기능명세서")
    east_asia(r)
    r.bold = True
    r.font.size = Pt(20)
    r.font.color.rgb = RGBColor(23, 74, 111)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(SERVICE_NAME)
    east_asia(r)
    r.bold = True
    r.font.size = Pt(15)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(MOTTO)
    east_asia(r)
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor(80, 91, 104)

    add_picture(doc, COVER_IMAGE, 6.0)
    add_table(doc, ["항목", "내용"], SUMMARY_ROWS, [1.4, 5.3])

    doc.add_page_break()
    doc.add_heading("1. 서비스 개요", level=1)
    add_note(
        doc,
        "서비스 정의",
        "개인 LifeLong WM을 가족 단위로 확장한 agent 서비스다. 가족 관리자에게 모든 상세 정보를 공개하는 것이 아니라, 위험 신호와 필요한 행동만 동의 범위 안에서 전달한다.",
    )
    add_table(
        doc,
        ["항목", "내용"],
        [
            ("문제의식", "고령 부모와 10대·20대 자녀는 금융 실수나 위험을 가족에게 바로 말하기 어렵다. 하지만 위험을 혼자 떠안게 두면 피해가 커진다."),
            ("핵심 대상", "40~50대 가족 관리자, 고령 부모, 20대 성인 자녀, 10대 자녀, 전담 은행원"),
            ("핵심 가치", "상세 정보는 보호하고, 위험 신호는 조기에 발견하며, 필요한 경우 은행원 상담으로 연결한다."),
            ("MVP 범위", "FastAPI agent orchestration, synthetic persona/finance data, privacy gate, memory gate, Gemma LLM 판단, JSON trace, React 시연 UI"),
        ],
        [1.45, 5.25],
    )

    doc.add_heading("2. 시스템 구성도", level=1)
    add_picture(doc, PIPELINE_IMAGE, 6.55)
    add_bullets(
        doc,
        [
            "LLMPlannerAgent가 요청자의 말과 가족 맥락을 읽고 실행할 domain agent를 선택한다.",
            "Domain Agent는 자산, 연금, 부동산, 이상거래, 건강·보험, 은퇴 영향, 상속·증여, 자녀 금융 코칭을 나누어 처리한다.",
            "MemorySecurityGate는 분석용 장기 메모리와 응답에 노출할 수 있는 메모리를 분리한다.",
            "ConsentPrivacyGate는 가족 구성원별 동의 범위에 맞춰 금액, 수취인, 소비내역, 건강·상담 정보를 마스킹한다.",
            "BankAdvisorHandoffAgent는 사용자가 가족에게 알리고 싶지 않은 경우에도 전담 은행원 상담으로 해결 경로를 만든다.",
        ],
    )

    doc.add_heading("3. 핵심 기능 명세", level=1)
    add_table(
        doc,
        ["대기능", "세부 기능", "Agent/Tool", "검증"],
        CORE_FEATURES,
        [1.35, 3.1, 1.55, 0.7],
    )

    doc.add_heading("4. 주요 기능 흐름도", level=1)
    add_numbered(
        doc,
        [
            "사용자 또는 가족 관리자가 자연어로 요청한다.",
            "LLMPlannerAgent가 실행 계획과 agent 우선순위를 만든다.",
            "LifeStageRouter가 요청자와 대상자의 생애주기, 가족 관계, 권한을 판정한다.",
            "MemorySecurityGate가 장기 메모리를 분석용과 응답 노출용으로 분리한다.",
            "Domain Agent가 위험 점수, 재무 영향, 상담 필요성, 코칭 메시지를 산출한다.",
            "ConsentPrivacyGate가 동의 범위에 따라 상세 정보를 가리거나 차단한다.",
            "LLMResponderAgent가 gate를 통과한 정보만으로 사용자별 말투와 안내 방식을 조정한다.",
            "응답, artifacts, trace, reflection memory가 JSON으로 저장되어 시연 영상과 검증 자료로 활용된다.",
        ],
    )

    doc.add_heading("5. 10개 시나리오와 검증 결과", level=1)
    add_picture(doc, OVERVIEW_IMAGE, 6.55)
    add_table(
        doc,
        ["ID", "시나리오", "핵심 검증", "의미"],
        SCENARIOS,
        [0.42, 1.55, 3.45, 1.05],
    )
    add_note(
        doc,
        "검증 요약",
        "mock LLM과 실제 Gemma LLM 경로 모두 10개 시나리오에서 PASS 38 / FAIL 0을 기록했다. 각 단계는 scenario JSON에 입력, LLM 판단, 실행 agent, 제외 agent, privacy 결과, 최종 답변으로 남는다.",
        "FFF2DB",
    )

    doc.add_heading("6. 시연용 대표 흐름", level=1)
    add_table(
        doc,
        ["단계", "입력/판단", "결과"],
        [
            ("1", "관리자가 부모님 계좌 이상거래만 확인해 달라고 요청", "LLMPlannerAgent가 ParentSafetyAgent와 BankAdvisorHandoffAgent를 우선 선택"),
            ("2", "부모님의 신규 수취인 고액 이체와 문자 링크 신호 확인", "ParentSafetyAgent가 위험 사유를 만들고 LLMRiskReasoningAgent가 설명을 정리"),
            ("3", "보호자에게 상세 거래를 모두 보여줄지 판단", "ConsentPrivacyGate가 금액·수취인·계좌 세부를 마스킹"),
            ("4", "부모님이 가족에게 말하기 어려운 상황을 고려", "BankAdvisorHandoffAgent가 본인 확인과 전담 은행원 상담 경로 제안"),
            ("5", "시연 종료", "JSON trace가 전체 과정을 기록하여 발표자료와 영상에 사용 가능"),
        ],
        [0.45, 3.05, 3.2],
    )

    doc.add_heading("7. 향후 발전 방향", level=1)
    add_bullets(
        doc,
        [
            "마이데이터, 카드, 보험, 연금, 부동산, 상담 예약 시스템 연동",
            "가족 구성원별 동의 설정 UI와 동의 변경 이력 관리",
            "은행원 상담 배정, 상담 요약, 후속 알림을 포함한 영업점 workflow 연동",
            "owner별 장기 메모리 암호화, 보존 기간, 노출 감사 로그 고도화",
            "상속·증여·보험 영역은 확정 조언이 아니라 전문가 상담 필요성 분류로 유지",
        ],
    )

    doc.add_heading("8. 부록", level=1)
    add_bullets(
        doc,
        [
            "데이터는 공개 통계와 NVIDIA Nemotron persona seed를 바탕으로 합성했으며 실제 개인정보는 포함하지 않는다.",
            "청년 시나리오는 월세, 공과금, 아르바이트, 군적금, 청년도약계좌를 반영한다.",
            "고령 부모 시나리오는 보이스피싱, 고액 이체, 의료비 증가, 보험 보장 공백을 반영한다.",
            "실행 JSON 위치: jb-finai-family-care-agent-be/runtime/scenario_runs/motto-final-real-20260614/",
        ],
    )

    doc.add_heading("9. 기능 변경이력", level=1)
    add_table(
        doc,
        ["일자", "대상", "변경 내용", "사유"],
        [(DATE, "예선 제출본", "실제 구현, 시나리오 검증, 보고서/PPT용 기능명세 정리", "JB Fin:AI Challenge 제출")],
        [1.0, 1.35, 3.25, 1.1],
    )

    try:
        doc.save(DOCX_OUT)
    except PermissionError:
        fallback = DOCX_OUT.with_name(f"{DOCX_OUT.stem}_report{DOCX_OUT.suffix}")
        doc.save(fallback)
        print(fallback)


def register_fonts() -> str:
    font_dir = Path(r"C:\Windows\Fonts")
    regular = font_dir / "malgun.ttf"
    bold = font_dir / "malgunbd.ttf"
    if regular.exists():
        pdfmetrics.registerFont(TTFont("Malgun", str(regular)))
    if bold.exists():
        pdfmetrics.registerFont(TTFont("Malgun-Bold", str(bold)))
    return "Malgun" if regular.exists() else "Helvetica"


def p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(escape(text).replace("\n", "<br/>"), style)


def pdf_table(headers: list[str], rows: list[tuple[str, ...] | list[str]], col_widths: list[float], styles: dict[str, ParagraphStyle]) -> Table:
    data = [[p(header, styles["th"]) for header in headers]]
    for row in rows:
        data.append([p(str(cell), styles["td"]) for cell in row])
    table = Table(data, colWidths=[w * mm for w in col_widths], repeatRows=1, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173A4E")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CAD5DF")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def add_pdf_image(story: list, path: Path, width_mm: float) -> None:
    if not path.exists():
        return
    with PILImage.open(path) as img:
        ratio = img.height / img.width
    story.append(Image(str(path), width=width_mm * mm, height=width_mm * ratio * mm))
    story.append(Spacer(1, 6))


def build_pdf() -> None:
    font = register_fonts()
    bold_font = "Malgun-Bold" if font == "Malgun" else "Helvetica-Bold"
    styles = {
        "title": ParagraphStyle("title", fontName=bold_font, fontSize=19, leading=25, alignment=1, textColor=colors.HexColor("#173A4E")),
        "subtitle": ParagraphStyle("subtitle", fontName=bold_font, fontSize=13, leading=18, alignment=1, textColor=colors.HexColor("#1E293B")),
        "h1": ParagraphStyle("h1", fontName=bold_font, fontSize=13, leading=17, spaceBefore=10, spaceAfter=5, textColor=colors.HexColor("#173A4E")),
        "body": ParagraphStyle("body", fontName=font, fontSize=9.2, leading=13, spaceAfter=5, textColor=colors.HexColor("#1E293B")),
        "th": ParagraphStyle("th", fontName=bold_font, fontSize=8.3, leading=11, textColor=colors.white),
        "td": ParagraphStyle("td", fontName=font, fontSize=7.8, leading=10.3, textColor=colors.HexColor("#1E293B")),
    }

    doc = SimpleDocTemplate(
        str(PDF_OUT),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )
    story = [
        p("JB금융그룹 Fin:AI Challenge 기능명세서", styles["title"]),
        p(SERVICE_NAME, styles["subtitle"]),
        p(MOTTO, styles["body"]),
        Spacer(1, 6),
    ]
    add_pdf_image(story, COVER_IMAGE, 160)
    story.append(pdf_table(["항목", "내용"], SUMMARY_ROWS, [32, 130], styles))
    story.append(PageBreak())
    story.append(p("1. 서비스 개요", styles["h1"]))
    story.append(p("개인 LifeLong WM을 가족 단위로 확장한 agent 서비스다. 상세 정보는 보호하고, 위험 신호와 필요한 행동만 동의 범위 안에서 전달한다.", styles["body"]))
    story.append(pdf_table(["항목", "내용"], [
        ("문제의식", "고령 부모와 10대·20대 자녀는 금융 실수나 위험을 가족에게 바로 말하기 어렵다."),
        ("핵심 대상", "40~50대 가족 관리자, 고령 부모, 20대 성인 자녀, 10대 자녀, 전담 은행원"),
        ("MVP 범위", "FastAPI agent orchestration, synthetic data, privacy gate, memory gate, Gemma LLM 판단, JSON trace, React UI"),
    ], [32, 130], styles))
    story.append(p("2. 시스템 구성도", styles["h1"]))
    add_pdf_image(story, PIPELINE_IMAGE, 172)
    story.append(p("3. 핵심 기능 명세", styles["h1"]))
    story.append(pdf_table(["대기능", "세부 기능", "Agent/Tool", "검증"], CORE_FEATURES, [31, 75, 38, 18], styles))
    story.append(PageBreak())
    story.append(p("4. 10개 시나리오와 검증 결과", styles["h1"]))
    story.append(pdf_table(["ID", "시나리오", "핵심 검증", "의미"], SCENARIOS, [12, 42, 78, 30], styles))
    story.append(p("검증 요약: mock LLM과 실제 Gemma LLM 경로 모두 10개 시나리오에서 PASS 38 / FAIL 0을 기록했다.", styles["body"]))
    story.append(p("5. 향후 발전 방향", styles["h1"]))
    story.append(
        p(
            "마이데이터, 카드, 보험, 연금, 부동산, 상담 예약 시스템 연동과 가족 동의 UI, 은행원 handoff, owner별 장기 메모리 보안 정책을 확장한다.",
            styles["body"],
        )
    )
    doc.build(story)


def js_string(value: str | Path) -> str:
    return json.dumps(str(value), ensure_ascii=False)


def write_slide_modules() -> None:
    if PPT_WORKSPACE.exists():
        shutil.rmtree(PPT_WORKSPACE)
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    LAYOUT_DIR.mkdir(parents=True, exist_ok=True)

    theme = r'''
export const C = {
  ink: "#172033",
  muted: "#5B6676",
  navy: "#173A4E",
  blue: "#286C9B",
  mint: "#BFE8DD",
  mintDeep: "#2AA394",
  amber: "#E2A542",
  amberSoft: "#FFF2DB",
  rose: "#F7D6D6",
  bg: "#F7F8F5",
  paper: "#FFFFFF",
  line: "#CAD5DF",
  softBlue: "#E7F1F8",
  softMint: "#EAF6F2",
  softGray: "#EEF2F5"
};

export function bg(slide, ctx, color = C.bg) {
  ctx.addShape(slide, { left: 0, top: 0, width: 1280, height: 720, fill: color });
}

export function txt(slide, ctx, text, x, y, w, h, opts = {}) {
  return ctx.addText(slide, {
    text,
    left: x,
    top: y,
    width: w,
    height: h,
    fontSize: opts.size ?? 26,
    bold: opts.bold ?? false,
    color: opts.color ?? C.ink,
    typeface: opts.face ?? "Malgun Gothic",
    align: opts.align ?? "left",
    valign: opts.valign ?? "top",
    fill: opts.fill ?? "#00000000",
    line: opts.line ?? { style: "solid", fill: "#00000000", width: 0 },
    insets: opts.insets ?? { left: 6, right: 6, top: 4, bottom: 4 },
    name: opts.name
  });
}

export function kicker(slide, ctx, text, idx = "01") {
  ctx.addShape(slide, { left: 56, top: 36, width: 8, height: 24, fill: C.mintDeep, name: `kicker-${idx}-marker` });
  txt(slide, ctx, text, 74, 31, 360, 34, { size: 15, bold: true, color: C.blue, name: `kicker-${idx}-label`, valign: "middle" });
}

export function title(slide, ctx, kickerText, claim, note = "") {
  kicker(slide, ctx, kickerText);
  txt(slide, ctx, claim, 56, 72, 820, 78, { size: 30, bold: true, color: C.ink });
  if (note) txt(slide, ctx, note, 58, 160, 760, 40, { size: 15, color: C.muted });
}

export function footer(slide, ctx, page) {
  txt(slide, ctx, `orqan137 · JB Fin:AI Challenge · ${String(page).padStart(2, "0")}`, 910, 682, 300, 22, {
    size: 11,
    color: "#748094",
    align: "right"
  });
}

export function box(slide, ctx, x, y, w, h, opts = {}) {
  return ctx.addShape(slide, {
    left: x,
    top: y,
    width: w,
    height: h,
    fill: opts.fill ?? C.paper,
    line: opts.line ?? { style: "solid", fill: opts.stroke ?? C.line, width: opts.lineWidth ?? 1 },
    name: opts.name
  });
}

export function card(slide, ctx, x, y, w, h, head, body, opts = {}) {
  box(slide, ctx, x, y, w, h, { fill: opts.fill ?? C.paper, stroke: opts.stroke ?? C.line, name: opts.name });
  txt(slide, ctx, head, x + 18, y + 16, w - 36, 32, { size: opts.headSize ?? 18, bold: true, color: opts.headColor ?? C.ink });
  txt(slide, ctx, body, x + 18, y + 58, w - 36, h - 70, { size: opts.bodySize ?? 14, color: opts.bodyColor ?? C.muted });
}

export function metric(slide, ctx, x, y, w, label, value, note, fill = C.paper) {
  box(slide, ctx, x, y, w, 150, { fill, stroke: C.line });
  txt(slide, ctx, label, x + 18, y + 14, w - 36, 26, { size: 13, bold: true, color: C.blue });
  txt(slide, ctx, value, x + 18, y + 42, w - 36, 56, { size: 26, bold: true, color: C.ink });
  txt(slide, ctx, note, x + 18, y + 104, w - 36, 28, { size: 11, color: C.muted });
}
'''
    (SLIDES_DIR / "theme.mjs").write_text(theme.strip() + "\n", encoding="utf-8")

    slides: dict[int, str] = {}
    slides[1] = f'''
import {{ C, bg, txt, box, metric, footer }} from "./theme.mjs";
export async function slide01(presentation, ctx) {{
  const slide = presentation.slides.add();
  bg(slide, ctx, C.navy);
  await ctx.addImage(slide, {{ path: {js_string(SERVICE_MOCKUP)}, left: 530, top: 74, width: 655, height: 462, fit: "contain", alt: "Family financial care product board" }});
  txt(slide, ctx, "JB Fin:AI Challenge", 62, 54, 300, 30, {{ size: 15, bold: true, color: "#BEE5F4" }});
  txt(slide, ctx, "우리 가족\\n안심금융 Agent", 62, 128, 445, 150, {{ size: 47, bold: true, color: C.paper }});
  txt(slide, ctx, "{MOTTO}", 66, 305, 430, 52, {{ size: 21, color: "#E7F1F8" }});
  txt(slide, ctx, "가족 단위 LifeLong WM을 privacy gate와 은행원 handoff로 구현한 agent orchestration MVP", 66, 382, 420, 76, {{ size: 17, color: "#C8D9E5" }});
  metric(slide, ctx, 66, 510, 130, "검증", "38/38", "real Gemma PASS", "#EEF7F4");
  metric(slide, ctx, 214, 510, 130, "시나리오", "10개", "JSON trace", "#FFF2DB");
  metric(slide, ctx, 362, 510, 130, "Agent", "8+", "domain agents", "#E7F1F8");
  txt(slide, ctx, "Team {TEAM_NAME} · {DATE}", 66, 670, 340, 28, {{ size: 13, color: "#B9C8D2" }});
  return slide;
}}
'''
    slides[2] = '''
import { C, bg, txt, card, title, footer } from "./theme.mjs";
export async function slide02(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "PROBLEM", "가족 금융 문제는 관리 문제이면서 정보 문제입니다.", "모든 것을 공개하지 않아도 위험은 감지되어야 합니다.");
  card(slide, ctx, 70, 220, 330, 255, "할아버지", "보이스피싱 의심 이체를 했지만 가족에게 말하기 부끄럽습니다. 본인이 먼저 조용히 은행 도움을 받고 싶습니다.", { fill: C.rose });
  card(slide, ctx, 475, 220, 330, 255, "중년 관리자", "부모 부양비, 본인 은퇴 준비, 자녀 교육비를 함께 봐야 하지만 가족 사생활을 침해하고 싶지는 않습니다.", { fill: C.softBlue });
  card(slide, ctx, 880, 220, 330, 255, "손자·자녀", "월세, 공과금, 군적금, 아르바이트, 소비 실수가 있어도 부모에게 그대로 공개되길 원하지 않습니다.", { fill: C.softMint });
  txt(slide, ctx, "그래서 이 MVP의 기준은 ‘가족 통제’가 아니라 ‘동의 범위 안에서 위험 해결 경로를 만드는 것’입니다.", 130, 528, 1020, 68, { size: 23, bold: true, color: C.navy, align: "center" });
  footer(slide, ctx, 2);
  return slide;
}
'''
    slides[3] = '''
import { C, bg, txt, box, title, footer } from "./theme.mjs";
function stage(slide, ctx, x, y, n, h, b, fill) {
  box(slide, ctx, x, y, 164, 126, { fill, stroke: C.line });
  txt(slide, ctx, n, x + 16, y + 16, 28, 28, { size: 17, bold: true, color: C.blue });
  txt(slide, ctx, h, x + 46, y + 12, 108, 42, { size: 15, bold: true, color: C.ink });
  txt(slide, ctx, b, x + 18, y + 58, 128, 50, { size: 12, color: C.muted });
}
export async function slide03(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx, "#FFFFFF");
  title(slide, ctx, "SOLUTION", "LLM은 판단하고, gate는 지키고, 은행원이 해결합니다.", "agent의 두뇌는 Gemma LLM이고, 민감정보 공개는 코드 기반 gate가 최종 통제합니다.");
  const y = 248;
  stage(slide, ctx, 58, y, "1", "요청", "자연어 질의와 가족 맥락 입력", C.softBlue);
  stage(slide, ctx, 260, y, "2", "LLM 판단", "실행 agent와 위험 해석 선택", C.softMint);
  stage(slide, ctx, 462, y, "3", "도메인 실행", "거래·건강·보험·은퇴·상속 분석", C.amberSoft);
  stage(slide, ctx, 664, y, "4", "Privacy Gate", "동의 범위별 마스킹·차단", "#F8E6E6");
  stage(slide, ctx, 866, y, "5", "Handoff", "본인 확인·은행원 상담 연결", "#EAF2FB");
  stage(slide, ctx, 1068, y, "6", "Trace", "JSON 기록과 장기 메모리", "#F0F4EA");
  for (const x of [228,430,632,834,1036]) box(slide, ctx, x, y + 61, 24, 3, { fill: C.line, stroke: C.line });
  box(slide, ctx, 160, 514, 960, 74, { fill: C.navy, stroke: C.navy });
  txt(slide, ctx, "핵심 결과: 가족이 모든 세부정보를 알 필요 없이, agent가 위험을 발견하고 소유자와 은행이 해결하게 만듭니다.", 185, 530, 910, 46, { size: 20, bold: true, color: C.paper, align: "center" });
  footer(slide, ctx, 3);
  return slide;
}
'''
    slides[4] = f'''
import {{ C, bg, footer }} from "./theme.mjs";
export async function slide04(presentation, ctx) {{
  const slide = presentation.slides.add();
  bg(slide, ctx, "#FFFFFF");
  await ctx.addImage(slide, {{ path: {js_string(PIPELINE_IMAGE)}, left: 42, top: 28, width: 1196, height: 630, fit: "contain", alt: "Report-style agent pipeline diagram" }});
  footer(slide, ctx, 4);
  return slide;
}}
'''
    slides[5] = f'''
import {{ C, bg, footer }} from "./theme.mjs";
export async function slide05(presentation, ctx) {{
  const slide = presentation.slides.add();
  bg(slide, ctx, "#FFFFFF");
  await ctx.addImage(slide, {{ path: {js_string(SERVICE_MOCKUP)}, left: 42, top: 28, width: 1196, height: 630, fit: "contain", alt: "Report-style feature scope diagram" }});
  footer(slide, ctx, 5);
  return slide;
}}
'''
    slides[6] = '''
import { C, bg, txt, title, footer, metric, card } from "./theme.mjs";
export async function slide06(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx);
  title(slide, ctx, "SCENARIO EVIDENCE", "10개 페르소나 시나리오는 JSON으로 계속 남습니다.", "시연 영상에서는 입력, LLM 판단, 실행 agent, privacy 결과, 최종 답변을 단계별로 보여줄 수 있습니다.");
  metric(slide, ctx, 70, 205, 230, "Real Gemma", "PASS 38/38", "10 scenarios · FAIL 0", C.softMint);
  metric(slide, ctx, 330, 205, 230, "Mock LLM", "PASS 38/38", "재현용 fallback", C.softBlue);
  metric(slide, ctx, 590, 205, 230, "Trace", "S1-S10", "입력·판단·결과 저장", C.amberSoft);
  card(slide, ctx, 865, 198, 315, 145, "대표 시나리오", "S2 부모님 이상거래만 확인\\nS3 성인 자녀 소비 공개 차단\\nS8 월세·군적금 상담\\nS10 반복 패턴 memory", { fill: C.paper, bodySize: 14 });
  card(slide, ctx, 70, 392, 520, 134, "시나리오 파일", "jb-finai-family-care-agent-be/runtime/scenario_runs/motto-final-real-20260614/index.json", { fill: "#FFFFFF", bodySize: 15 });
  card(slide, ctx, 640, 392, 520, 134, "발표에서 보여줄 장면", "관리자 질문 → Gemma planner → domain agents → ConsentPrivacyGate → 은행원 handoff → JSON trace", { fill: "#FFFFFF", bodySize: 15 });
  footer(slide, ctx, 6);
  return slide;
}
'''
    slides[7] = '''
import { C, bg, txt, title, footer, box } from "./theme.mjs";
function row(slide, ctx, y, n, head, body, fill) {
  box(slide, ctx, 82, y, 70, 52, { fill: C.navy, stroke: C.navy });
  txt(slide, ctx, n, 82, y + 8, 70, 30, { size: 19, bold: true, color: C.paper, align: "center" });
  box(slide, ctx, 170, y, 930, 52, { fill, stroke: C.line });
  txt(slide, ctx, head, 190, y + 9, 210, 24, { size: 17, bold: true, color: C.ink });
  txt(slide, ctx, body, 415, y + 10, 650, 24, { size: 15, color: C.muted });
}
export async function slide07(presentation, ctx) {
  const slide = presentation.slides.add();
  bg(slide, ctx, "#FFFFFF");
  title(slide, ctx, "DEMO FLOW", "예시: 아들이 부모님 이상거래를 묻지만, 상세 정보는 숨겨집니다.", "이 흐름이 우리 서비스의 프라이버시 출발점입니다.");
  row(slide, ctx, 205, "1", "입력", "“부모님 계좌 이상거래만 확인해줘”", C.softBlue);
  row(slide, ctx, 275, "2", "LLM 판단", "ParentSafetyAgent와 BankAdvisorHandoffAgent를 우선 선택", C.softMint);
  row(slide, ctx, 345, "3", "도메인 실행", "신규 수취인, 고액 이체, 보이스피싱 문구를 위험 근거로 묶음", C.amberSoft);
  row(slide, ctx, 415, "4", "Privacy Gate", "금액·수취인·계좌 상세는 마스킹하고 위험 요약만 보호자에게 공개", "#F8E6E6");
  row(slide, ctx, 485, "5", "결과", "부모 본인 확인과 전담 은행원 상담 경로를 제안하고 trace 저장", "#EAF2FB");
  txt(slide, ctx, "사용자가 가족에게 다 말하지 않아도, agent가 먼저 위험을 발견하고 은행의 도움으로 해결 경로를 만듭니다.", 124, 588, 1030, 54, { size: 21, bold: true, color: C.navy, align: "center" });
  footer(slide, ctx, 7);
  return slide;
}
'''
    slides[8] = f'''
import {{ C, bg, footer }} from "./theme.mjs";
export async function slide08(presentation, ctx) {{
  const slide = presentation.slides.add();
  bg(slide, ctx, "#FFFFFF");
  await ctx.addImage(slide, {{ path: {js_string(PRIVACY_FLOW_IMAGE)}, left: 42, top: 28, width: 1196, height: 630, fit: "contain", alt: "Report-style privacy scenario trace" }});
  footer(slide, ctx, 8);
  return slide;
}}
'''
    for idx, content in slides.items():
        (SLIDES_DIR / f"slide-{idx:02d}.mjs").write_text(content.strip() + "\n", encoding="utf-8")


def build_pptx() -> None:
    write_slide_modules()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["HOME"] = r"C:\Users\castle"
    env["PYTHON"] = str(PYTHON)
    build_script = PRESENTATION_SKILL / "scripts" / "build_artifact_deck.mjs"
    cmd = [
        str(NODE),
        str(build_script),
        "--workspace",
        str(PPT_WORKSPACE),
        "--slides-dir",
        str(SLIDES_DIR),
        "--out",
        str(PPTX_OUT),
        "--preview-dir",
        str(PREVIEW_DIR),
        "--layout-dir",
        str(LAYOUT_DIR),
        "--contact-sheet",
        str(PREVIEW_DIR / "contact-sheet.png"),
        "--manifest",
        str(PPT_WORKSPACE / "artifact-build-manifest.json"),
        "--slide-count",
        "8",
        "--slide-size",
        "1280x720",
    ]
    subprocess.run(cmd, check=True, env=env, cwd=str(ROOT))


def main() -> None:
    build_presentation_assets()
    build_docx()
    build_pdf()
    build_pptx()
    print(DOCX_OUT)
    print(PDF_OUT)
    print(PPTX_OUT)
    print(PREVIEW_DIR / "contact-sheet.png")


if __name__ == "__main__":
    main()
