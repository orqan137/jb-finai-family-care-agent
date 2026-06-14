# -*- coding: utf-8 -*-
from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).resolve().parents[1] / "docs" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

FONT = "C:/Windows/Fonts/malgun.ttf"
FONT_BOLD = "C:/Windows/Fonts/malgunbd.ttf"

COLORS = {
    "bg": "#F5F7FB",
    "ink": "#132338",
    "muted": "#64748B",
    "line": "#CBD5E1",
    "navy": "#102F4C",
    "blue": "#1F6F9F",
    "teal": "#14766D",
    "green": "#18745B",
    "amber": "#B16A05",
    "rose": "#9F3B45",
    "violet": "#5B5AA8",
    "slate": "#334155",
    "card": "#FFFFFF",
    "soft": "#EFF6FB",
}


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def draw_wrapped(draw, text, xy, width, fnt, fill, line_gap=8, max_lines=None):
    x, y = xy
    lines = []
    for para in str(text).split("\n"):
        cur = ""
        for word in para.split(" "):
            candidate = word if not cur else cur + " " + word
            if draw.textbbox((0, 0), candidate, font=fnt)[2] <= width:
                cur = candidate
                continue
            if cur:
                lines.append(cur)
            if draw.textbbox((0, 0), word, font=fnt)[2] <= width:
                cur = word
            else:
                piece = ""
                for ch in word:
                    candidate = piece + ch
                    if draw.textbbox((0, 0), candidate, font=fnt)[2] <= width:
                        piece = candidate
                    else:
                        if piece:
                            lines.append(piece)
                        piece = ch
                cur = piece
        if cur:
            lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".") + "..."
    line_height = fnt.size + line_gap
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_height
    return y


def rect(draw, xy, fill, outline=COLORS["line"], radius=22, width=2):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def arrow(draw, start, end, color=COLORS["navy"], width=5):
    x1, y1 = start
    x2, y2 = end
    draw.line((x1, y1, x2, y2), fill=color, width=width)
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 16
    points = [
        (x2, y2),
        (x2 - size * math.cos(angle - 0.45), y2 - size * math.sin(angle - 0.45)),
        (x2 - size * math.cos(angle + 0.45), y2 - size * math.sin(angle + 0.45)),
    ]
    draw.polygon(points, fill=color)


def tag(draw, x, y, text, color):
    fnt = font(22, True)
    text_width = draw.textbbox((0, 0), text, font=fnt)[2]
    rect(draw, (x, y, x + text_width + 34, y + 42), fill=color, outline=color, radius=18, width=1)
    draw.text((x + 17, y + 7), text, font=fnt, fill="white")


def make_architecture():
    width, height = 1800, 1080
    image = Image.new("RGB", (width, height), COLORS["bg"])
    draw = ImageDraw.Draw(image)

    draw.text((80, 52), "우리 가족 안심금융 Agent - 시스템 구성도", font=font(44, True), fill=COLORS["ink"])
    draw.text(
        (82, 112),
        "사용자 요청과 위험 이벤트를 Agent가 해석하고, 프라이버시 Gate를 거쳐 상담/알림과 JSON 기록으로 연결한다.",
        font=font(24),
        fill=COLORS["muted"],
    )

    boxes = [
        (80, 210, 340, 820, "입력 채널", COLORS["blue"], ["가족 관리자 요청", "고령 부모 본인 요청", "20대/10대 자녀 요청", "이상거래·생활 이벤트"]),
        (410, 210, 670, 820, "프론트엔드/UI", COLORS["teal"], ["React/Vite 화면", "요청자·시나리오 선택", "Agent 결과 카드", "JSON Trace 표시"]),
        (740, 210, 1000, 820, "백엔드/API", COLORS["green"], ["FastAPI", "POST /agent/run", "memory/persona API", "응답 스키마 검증"]),
        (
            1070,
            170,
            1410,
            860,
            "Agent Orchestration",
            COLORS["violet"],
            ["FamilyOrchestrator", "LifeStageRouter", "Gemma LLM Planner", "Domain 기능 실행", "Privacy/Memory Gate", "LLM Responder"],
        ),
        (1480, 210, 1720, 820, "저장·외부연동", COLORS["amber"], ["Runtime Store(JSON)", "Reflection Memory", "Playbook Memory", "Gemma LLM API", "은행원 Handoff"]),
    ]

    for x1, y1, x2, y2, title, color, items in boxes:
        rect(draw, (x1, y1, x2, y2), COLORS["card"], outline=COLORS["line"], radius=24, width=2)
        tag(draw, x1 + 24, y1 + 24, title, color)
        item_y = y1 + 96
        for item in items:
            rect(draw, (x1 + 24, item_y, x2 - 24, item_y + 72), COLORS["soft"], outline="#D8E3EE", radius=16, width=1)
            draw_wrapped(draw, item, (x1 + 44, item_y + 18), x2 - x1 - 88, font(22, True), COLORS["ink"], line_gap=4, max_lines=2)
            item_y += 88

    for start_x, end_x in [(340, 410), (670, 740), (1000, 1070), (1410, 1480)]:
        arrow(draw, (start_x + 14, 515), (end_x - 14, 515), COLORS["navy"], 5)

    draw.arc((220, 850, 1580, 1040), 0, 180, fill=COLORS["slate"], width=4)
    arrow(draw, (266, 944), (232, 904), COLORS["slate"], 4)
    draw.text((390, 910), "실행 결과는 다음 상담용 메모리·플레이북으로 축적", font=font(23, True), fill=COLORS["slate"])

    rect(draw, (1070, 885, 1720, 1005), "#FFF8E7", outline="#E3C878", radius=18, width=2)
    draw_wrapped(
        draw,
        "MVP 범위: 실제 금융 API/푸시 발송 대신 합성 데이터와 JSON Runtime Store로 동작을 검증한다.",
        (1100, 912),
        585,
        font(22),
        COLORS["ink"],
        line_gap=6,
    )

    image.save(OUT / "spec-system-architecture.png")


def make_flow():
    width, height = 1800, 1260
    image = Image.new("RGB", (width, height), COLORS["bg"])
    draw = ImageDraw.Draw(image)

    draw.text((80, 52), "우리 가족 안심금융 Agent - 주요 기능 흐름도", font=font(44, True), fill=COLORS["ink"])
    draw.text(
        (82, 112),
        "가족에게 세부정보를 모두 공개하지 않아도, Agent가 위험을 판단하고 은행 상담까지 연결하는 흐름",
        font=font(24),
        fill=COLORS["muted"],
    )

    steps = [
        ("1", "요청·이벤트 수신", "가족 구성원 자연어 요청 또는 이상거래/생활비/상속 준비 이벤트 입력", COLORS["blue"]),
        ("2", "생애주기·권한 확인", "고령 부모, 중년 관리자, 20대 성인 자녀, 10대 자녀별 데이터 요구와 동의 범위 확인", COLORS["teal"]),
        ("3", "LLM Planner 판단", "Gemma가 요청 의도, 위험 초점, 우선 실행 기능을 결정하고 불필요한 기능은 제외", COLORS["violet"]),
        ("4", "전문 기능 실행", "이상거래 보호, 가족 WM 요약, 보험/건강 리스크, 상속/증여 준비, 자녀 코칭, 20대 생애전환 점검", COLORS["green"]),
        ("5", "Privacy Gate 검증", "상세 거래·자산·상담 원문은 차단하고 공개/요약/은행원 전달 범위만 확정", COLORS["amber"]),
        ("6", "상담·알림 생성", "보호자 요약 알림, 본인 확인 안내, 담당 은행원 handoff, 다음 행동 생성", COLORS["rose"]),
        ("7", "응답·기록·개선", "LLM 최종 응답 표시, JSON Trace 저장, Reflection/Playbook Memory로 다음 실행 개선", COLORS["navy"]),
    ]

    x1, x2 = 105, 1695
    y = 190
    box_height = 112
    for index, (num, title, desc, color) in enumerate(steps):
        rect(draw, (x1, y, x2, y + box_height), COLORS["card"], outline=COLORS["line"], radius=24, width=2)
        draw.ellipse((x1 + 28, y + 27, x1 + 88, y + 87), fill=color)
        draw.text((x1 + 48, y + 38), num, font=font(28, True), fill="white")
        draw.text((x1 + 120, y + 24), title, font=font(29, True), fill=COLORS["ink"])
        draw_wrapped(draw, desc, (x1 + 120, y + 63), 1400, font(23), COLORS["muted"], line_gap=5, max_lines=2)
        if index < len(steps) - 1:
            arrow(draw, (900, y + box_height + 8), (900, y + box_height + 44), COLORS["navy"], 4)
        y += 150

    rect(draw, (1160, 950, 1695, 1085), "#EBF7F5", outline="#9DD4CB", radius=22, width=2)
    draw.text((1192, 980), "핵심 원칙", font=font(26, True), fill=COLORS["teal"])
    draw_wrapped(draw, "가족에게 다 말하지 않아도 위험은 혼자 떠안지 않게 한다.", (1192, 1020), 455, font(25, True), COLORS["ink"], line_gap=7)

    image.save(OUT / "spec-main-feature-flow.png")


if __name__ == "__main__":
    make_architecture()
    make_flow()
    print(OUT / "spec-system-architecture.png")
    print(OUT / "spec-main-feature-flow.png")
