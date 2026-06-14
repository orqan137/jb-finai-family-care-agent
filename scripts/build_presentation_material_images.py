from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
OUT = ROOT / "outputs" / "manual-20260614-presentation-material" / "slides"
PREVIEW = ROOT / "outputs" / "manual-20260614-presentation-material" / "preview"

W, H = 1920, 1080

COLORS = {
    "ink": (23, 32, 51),
    "muted": (84, 96, 112),
    "navy": (21, 55, 76),
    "navy2": (10, 34, 56),
    "blue": (36, 108, 151),
    "teal": (19, 154, 142),
    "mint": (232, 246, 242),
    "amber": (228, 165, 61),
    "amber_soft": (255, 242, 219),
    "paper": (255, 255, 255),
    "bg": (246, 248, 245),
    "line": (202, 214, 223),
    "soft_blue": (231, 241, 248),
}

FONT_REG = Path(r"C:\Windows\Fonts\malgun.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\malgunbd.ttf")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold and FONT_BOLD.exists() else FONT_REG
    if path.exists():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def rgba(color, alpha: int = 255):
    return (*color, alpha)


def cover_crop(path: Path) -> Image.Image:
    if not path.exists():
        return Image.new("RGB", (W, H), COLORS["bg"])
    img = Image.open(path).convert("RGB")
    src_w, src_h = img.size
    scale = max(W / src_w, H / src_h)
    new_size = (int(src_w * scale), int(src_h * scale))
    img = img.resize(new_size, Image.Resampling.LANCZOS)
    left = (img.width - W) // 2
    top = (img.height - H) // 2
    return img.crop((left, top, left + W, top + H))


def text_width(draw: ImageDraw.ImageDraw, txt: str, fnt: ImageFont.FreeTypeFont) -> int:
    box = draw.textbbox((0, 0), txt, font=fnt)
    return box[2] - box[0]


def wrap(draw: ImageDraw.ImageDraw, txt: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    result: list[str] = []
    for para in txt.split("\n"):
        if not para:
            result.append("")
            continue
        words = para.split(" ")
        line = ""
        for word in words:
            candidate = word if not line else f"{line} {word}"
            if text_width(draw, candidate, fnt) <= max_w:
                line = candidate
                continue
            if line:
                result.append(line)
                line = ""
            if text_width(draw, word, fnt) <= max_w:
                line = word
            else:
                chunk = ""
                for ch in word:
                    cand = f"{chunk}{ch}"
                    if text_width(draw, cand, fnt) <= max_w:
                        chunk = cand
                    else:
                        if chunk:
                            result.append(chunk)
                        chunk = ch
                line = chunk
        if line:
            result.append(line)
    return result


def draw_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    txt: str,
    size: int,
    fill=COLORS["ink"],
    bold: bool = False,
    max_w: int | None = None,
    line_gap: int = 10,
) -> int:
    fnt = font(size, bold)
    x, y = xy
    lines = wrap(draw, txt, fnt, max_w) if max_w else txt.split("\n")
    line_h = draw.textbbox((0, 0), "가", font=fnt)[3] + line_gap
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_h
    return y


def panel(draw: ImageDraw.ImageDraw, box, fill, outline=None, radius=26, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def full_bg(image_name: str, overlay=(246, 248, 245, 178)) -> Image.Image:
    img = cover_crop(ASSETS / image_name).convert("RGBA")
    layer = Image.new("RGBA", (W, H), overlay)
    img.alpha_composite(layer)
    return img


def footer(draw: ImageDraw.ImageDraw, page: int):
    draw_text(draw, (1430, 1012), f"orqan137 | JB Fin:AI Challenge | {page:02d}", 20, fill=(108, 121, 139), bold=False)


def badge(draw, x, y, label, fill, color=COLORS["ink"]):
    fnt = font(24, True)
    tw = text_width(draw, label, fnt)
    panel(draw, (x, y, x + tw + 48, y + 48), rgba(fill, 242), outline=rgba(COLORS["line"], 255), radius=20)
    draw.text((x + 24, y + 10), label, font=fnt, fill=color)
    return x + tw + 60


def title_block(draw, section, title, subtitle=None, dark=False):
    color = COLORS["paper"] if dark else COLORS["ink"]
    sub = (214, 229, 239) if dark else COLORS["muted"]
    draw.rectangle((88, 72, 100, 112), fill=COLORS["teal"])
    draw_text(draw, (118, 66), section, 26, fill=COLORS["blue"] if not dark else (190, 229, 244), bold=True)
    draw_text(draw, (88, 132), title, 50, fill=color, bold=True, max_w=1320, line_gap=12)
    if subtitle:
        draw_text(draw, (92, 262), subtitle, 26, fill=sub, max_w=1320, line_gap=10)


def arrow(draw, x1, y1, x2, y2, color=COLORS["blue"], width=6):
    draw.line((x1, y1, x2, y2), fill=color, width=width)
    draw.polygon([(x2, y2), (x2 - 18, y2 - 12), (x2 - 18, y2 + 12)], fill=color)


def save(img: Image.Image, name: str):
    OUT.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT / name, quality=95)


def slide01():
    img = cover_crop(ASSETS / "gpt-ppt-family-care-hero.png").convert("RGBA")
    draw = ImageDraw.Draw(img, "RGBA")
    panel(draw, (70, 70, 810, 1010), rgba(COLORS["navy2"], 224), radius=0)
    draw_text(draw, (112, 116), "JB 금융그룹 Fin:AI Challenge", 25, fill=(195, 232, 246), bold=True)
    draw_text(draw, (112, 220), "우리 가족\n안심금융 Agent", 72, fill=COLORS["paper"], bold=True, line_gap=10)
    draw_text(draw, (116, 450), "가족에게 다 말하지 않아도,\n위험은 혼자 떠안지 않게.", 34, fill=(232, 241, 248), line_gap=14)
    draw_text(draw, (116, 610), "가족 단위 LifeLong WM을\n프라이버시 게이트와 은행원 handoff로 확장한\nAI Agent orchestration MVP", 27, fill=(202, 218, 229), max_w=610, line_gap=12)
    x = 116
    for label, value, fill in [("판단", "LLM", COLORS["mint"]), ("행동", "상담", COLORS["amber_soft"]), ("검증", "JSON", COLORS["soft_blue"])]:
        panel(draw, (x, 842, x + 182, 960), rgba(fill, 246), radius=6)
        draw_text(draw, (x + 26, 864), label, 21, fill=COLORS["teal"] if label != "행동" else COLORS["amber"], bold=True)
        draw_text(draw, (x + 26, 900), value, 37, fill=COLORS["ink"], bold=True)
        x += 210
    draw_text(draw, (116, 1000), "Team orqan137 | 2026.06.14", 20, fill=(190, 204, 215))
    save(img, "slide-01-cover.png")


def slide02():
    img = full_bg("gpt-privacy-flow.png", overlay=(246, 248, 245, 168))
    draw = ImageDraw.Draw(img, "RGBA")
    title_block(draw, "1. 문제 정의", "가족 금융관리는 정보 공유와 사생활 보호가 동시에 필요합니다.")
    cards = [
        ("고령 부모", "실수·보이스피싱·고액 이체가 생겨도 자녀에게 말하기 어렵습니다.", COLORS["amber"], COLORS["amber_soft"]),
        ("40-50대 관리자", "부모와 자녀를 모두 챙겨야 하지만 모든 계좌와 소비를 봐서는 안 됩니다.", COLORS["teal"], COLORS["mint"]),
        ("10-20대 자녀", "월세, 공과금, 군적금, 소비 문제를 부모에게 공개하기 싫을 수 있습니다.", COLORS["blue"], COLORS["soft_blue"]),
    ]
    x = 110
    for head, body, accent, fill in cards:
        panel(draw, (x, 370, x + 520, 620), rgba(fill, 246), outline=rgba(COLORS["line"], 255), radius=12)
        draw.rectangle((x, 370, x + 10, 620), fill=accent)
        draw_text(draw, (x + 38, 410), head, 34, bold=True)
        draw_text(draw, (x + 38, 475), body, 27, fill=COLORS["muted"], max_w=440, line_gap=10)
        x += 590
    panel(draw, (180, 720, 1740, 870), rgba(COLORS["paper"], 240), outline=rgba(COLORS["line"], 255), radius=10)
    draw_text(draw, (230, 760), "해결해야 할 질문", 31, bold=True)
    draw_text(
        draw,
        (520, 752),
        "세부정보는 숨겨도, 위험은 놓치지 않게 하려면\nAgent가 무엇을 판단하고 누구에게 어느 수준으로 알려야 하는가?",
        33,
        fill=COLORS["navy"],
        bold=True,
        max_w=1030,
        line_gap=8,
    )
    for i, item in enumerate(["위험 탐지", "정보 보호", "상담 전환", "trace 검증"]):
        badge(draw, 260 + i * 350, 928, item, COLORS["paper"], COLORS["navy"])
    footer(draw, 2)
    save(img, "slide-02-problem.png")


def slide03():
    img = full_bg("gpt-agent-pipeline.png", overlay=(246, 248, 245, 150))
    draw = ImageDraw.Draw(img, "RGBA")
    title_block(draw, "2. 솔루션 개요", "사용자 요청과 자동 이벤트를 Agent가 해석하고, 권한에 맞는 행동만 실행합니다.")
    steps = [
        ("입력/이벤트", "가족 관리자 요청\n고령 부모 이상거래\n청년 생활금융 이벤트"),
        ("Orchestrator", "대상 가족·상황·권한 확인"),
        ("LLM Planner", "위험도·우선순위·다음 행동 판단"),
        ("전문 기능", "WM·이상거래·청년·보험·상속"),
        ("Privacy Gate", "공개 가능 정보만 마스킹"),
        ("상담/알림", "은행원 handoff\n보호자 요약 알림"),
        ("JSON Trace", "판단·행동·결과 저장"),
    ]
    start_x, y, w_box, h_box, gap = 80, 420, 230, 170, 32
    for idx, (head, body) in enumerate(steps):
        x = start_x + idx * (w_box + gap)
        panel(draw, (x, y, x + w_box, y + h_box), rgba(COLORS["paper"], 242), outline=rgba(COLORS["line"], 255), radius=16)
        draw_text(draw, (x + 22, y + 24), head, 27, fill=COLORS["navy"], bold=True, max_w=w_box - 44)
        draw_text(draw, (x + 22, y + 78), body, 21, fill=COLORS["muted"], max_w=w_box - 44, line_gap=8)
        if idx < len(steps) - 1:
            arrow(draw, x + w_box + 6, y + 86, x + w_box + gap - 8, y + 86)
    panel(draw, (110, 720, 1810, 842), rgba(COLORS["navy"], 225), radius=12)
    draw_text(draw, (160, 752), "Agent 공통 요건 대응", 31, fill=COLORS["paper"], bold=True)
    draw_text(draw, (500, 750), "판단: 상태·위험·우선순위 도출   |   행동: 질문·알림·상담 선택   |   검증/개선: JSON trace와 playbook memory", 29, fill=(231, 241, 248), max_w=1220)
    footer(draw, 3)
    save(img, "slide-03-solution.png")


def slide04():
    img = full_bg("gpt-service-mockup.png", overlay=(246, 248, 245, 155))
    draw = ImageDraw.Draw(img, "RGBA")
    title_block(draw, "3. 핵심 기능", "파일명이 아니라 서비스 기능으로 보이게, 내부는 Agent가 판단·행동·검증합니다.")
    items = [
        ("가족 권한 관리", "구성원별 공개 범위와 보호자 알림 수준을 분리"),
        ("가족 WM 위험 요약", "자산·부채·현금흐름·부양비 영향을 가족 단위로 요약"),
        ("고령 부모 이상거래 감지", "보이스피싱, 새 수취인, 고액 이체 위험 탐지"),
        ("청년 생활금융 코칭", "월세·공과금·군적금·청년계좌 관리"),
        ("은행원 상담 handoff", "민감정보를 가리고 상담 사유와 필요 조치 전달"),
        ("장기 메모리/trace", "반복 위험을 playbook으로 축적하고 JSON으로 검증"),
    ]
    for idx, (head, body) in enumerate(items):
        col, row = idx % 3, idx // 3
        x, y = 120 + col * 580, 360 + row * 260
        panel(draw, (x, y, x + 500, y + 190), rgba(COLORS["paper"], 242), outline=rgba(COLORS["line"], 255), radius=18)
        draw.rectangle((x, y, x + 12, y + 190), fill=[COLORS["teal"], COLORS["blue"], COLORS["amber"]][idx % 3])
        draw_text(draw, (x + 40, y + 34), head, 32, bold=True, fill=COLORS["ink"], max_w=420)
        draw_text(draw, (x + 40, y + 94), body, 24, fill=COLORS["muted"], max_w=410, line_gap=8)
    footer(draw, 4)
    save(img, "slide-04-features.png")


def slide05():
    img = full_bg("gpt-ppt-family-care-hero.png", overlay=(246, 248, 245, 135))
    draw = ImageDraw.Draw(img, "RGBA")
    title_block(draw, "4. 실제 시나리오", "할아버지와 손자는 숨기고 싶고, 중년 관리자는 다 알아야만 하는 것은 아닙니다.")
    personas = [
        ("할아버지", "새 수취인 고액 이체\n보이스피싱 의심 문구", "세부 거래내역은 숨김\n은행원 상담 연결"),
        ("중년 관리자", "가족 전체 위험 순위 확인", "위험 요약과 필요한 조치만 확인"),
        ("손자", "월세·공과금 연체 위험\n군적금 만기 자금", "부모에게 소비내역 비공개\n본인 상담 중심"),
    ]
    x = 150
    for idx, (who, issue, result) in enumerate(personas):
        panel(draw, (x, 340, x + 470, 720), rgba(COLORS["paper"], 242), outline=rgba(COLORS["line"], 255), radius=22)
        draw_text(draw, (x + 40, 382), who, 38, bold=True, fill=[COLORS["amber"], COLORS["teal"], COLORS["blue"]][idx])
        draw_text(draw, (x + 40, 468), "감지된 상황", 23, bold=True, fill=COLORS["ink"])
        draw_text(draw, (x + 40, 510), issue, 27, fill=COLORS["muted"], max_w=380, line_gap=8)
        draw_text(draw, (x + 40, 620), "Agent 조치", 23, bold=True, fill=COLORS["ink"])
        draw_text(draw, (x + 40, 660), result, 26, fill=COLORS["navy"], bold=True, max_w=380, line_gap=8)
        if idx < 2:
            arrow(draw, x + 494, 530, x + 570, 530, COLORS["teal"], 8)
        x += 580
    panel(draw, (170, 820, 1750, 920), rgba(COLORS["navy"], 224), radius=12)
    draw_text(draw, (220, 850), "핵심", 29, fill=COLORS["paper"], bold=True)
    draw_text(draw, (360, 846), "가족에게 모두 공개하는 서비스가 아니라, Agent가 위험을 발견하고 필요한 사람·은행원에게 필요한 만큼만 연결하는 서비스입니다.", 31, fill=(231, 241, 248), max_w=1320)
    footer(draw, 5)
    save(img, "slide-05-scenario.png")


def slide06():
    img = full_bg("gpt-service-board.png", overlay=(246, 248, 245, 150))
    draw = ImageDraw.Draw(img, "RGBA")
    title_block(draw, "5. 데이터 및 기술", "공개 금융 지표로 현실감을 보정하고, 합성 페르소나로 안전하게 검증합니다.")
    cards = [
        ("데이터", "NVIDIA Nemotron-Personas-Korea\n가계금융복지조사 / 가계동향조사\n고령자 통계 / 청년 실태조사\n보이스피싱 공개자료 / 군적금 공개자료"),
        ("기술", "FastAPI backend: /agent/run\nReact/Vite frontend: 시연 UI\nGemma endpoint: LLM 판단\nCustom orchestration: planner + tools + privacy gate"),
        ("제약 대응", "실고객 데이터 미사용: 합성 데이터\n실시간 푸시: alert object로 대체\n세무 계산: 정밀 계산보다 상담 triage\n환각 리스크: rule score와 JSON trace"),
    ]
    x = 120
    for idx, (head, body) in enumerate(cards):
        panel(draw, (x, 350, x + 520, 720), rgba([COLORS["mint"], COLORS["soft_blue"], COLORS["amber_soft"]][idx], 246), outline=rgba(COLORS["line"], 255), radius=18)
        draw.rectangle((x, 350, x + 12, 720), fill=[COLORS["teal"], COLORS["blue"], COLORS["amber"]][idx])
        draw_text(draw, (x + 42, 392), head, 36, bold=True)
        draw_text(draw, (x + 42, 470), body, 27, fill=COLORS["muted"], max_w=420, line_gap=9)
        x += 600
    panel(draw, (130, 820, 1790, 910), rgba(COLORS["paper"], 240), outline=rgba(COLORS["line"], 255), radius=10)
    draw_text(draw, (180, 846), "부록 링크", 27, bold=True)
    draw_text(draw, (360, 844), "Hugging Face nvidia/Nemotron-Personas-Korea, 한국은행, 통계청, 청년 실태조사, 보이스피싱 대응 공개자료, 병사 봉급/장병내일준비적금 정책자료", 24, fill=COLORS["muted"], max_w=1280)
    footer(draw, 6)
    save(img, "slide-06-data-tech.png")


def slide07():
    img = full_bg("gpt-agent-pipeline.png", overlay=(246, 248, 245, 145))
    draw = ImageDraw.Draw(img, "RGBA")
    title_block(draw, "6. 시연 및 검증", "10개 시나리오를 실행하고, 판단 과정과 결과를 JSON trace로 남깁니다.")
    panel(draw, (100, 330, 850, 820), rgba(COLORS["paper"], 242), outline=rgba(COLORS["line"], 255), radius=18)
    draw_text(draw, (140, 370), "시연 흐름", 38, bold=True)
    flow = ["페르소나 선택", "사용자 요청/이벤트", "LLM 판단", "전문 기능 실행", "Privacy Gate", "상담/알림 결과", "JSON trace 저장"]
    y = 450
    for idx, item in enumerate(flow):
        panel(draw, (150, y, 760, y + 52), rgba(COLORS["soft_blue"] if idx % 2 else COLORS["mint"], 246), radius=10)
        draw_text(draw, (178, y + 10), f"{idx + 1}. {item}", 25, bold=True, fill=COLORS["navy"])
        if idx < len(flow) - 1:
            draw.line((455, y + 54, 455, y + 72), fill=COLORS["teal"], width=5)
        y += 70
    panel(draw, (940, 330, 1790, 820), rgba(COLORS["navy2"], 228), radius=18)
    draw_text(draw, (990, 372), "JSON trace 예시", 36, fill=COLORS["paper"], bold=True)
    sample = '{\n  "risk": "HIGH",\n  "privacy": "masked",\n  "action": "bank_advisor_handoff",\n  "notify": "summary_only",\n  "evidence": ["new_payee", "large_transfer"]\n}'
    draw_text(draw, (1000, 458), sample, 27, fill=(232, 246, 242), max_w=700, line_gap=8)
    panel(draw, (980, 720, 1700, 780), rgba(COLORS["amber_soft"], 245), radius=10)
    draw_text(draw, (1015, 734), "시연영상에서는 입력 -> 판단 -> 마스킹 -> 상담 연결 결과를 순서대로 보여줍니다.", 24, fill=COLORS["ink"], bold=True)
    footer(draw, 7)
    save(img, "slide-07-demo.png")


def slide08():
    img = full_bg("gpt-family-care-cover.png", overlay=(246, 248, 245, 148))
    draw = ImageDraw.Draw(img, "RGBA")
    title_block(draw, "7. 기대 효과 및 확장성", "가족의 안심, 은행의 상담 품질, JB금융의 AX 전환을 동시에 연결합니다.")
    impacts = [
        ("고객가치", "말하기 어려운 금융 실수와 위험을 혼자 떠안지 않게 합니다."),
        ("업무효율", "은행원은 상담 전 위험 요약과 확인 질문을 먼저 받습니다."),
        ("리스크 감소", "보이스피싱, 연체, 보험 공백, 부양비 충격을 조기에 triage합니다."),
        ("수익기회", "WM, 연금, 보험, 상속/증여 상담의 가족 단위 접점을 만듭니다."),
    ]
    for idx, (head, body) in enumerate(impacts):
        x = 150 + (idx % 2) * 820
        y = 340 + (idx // 2) * 220
        panel(draw, (x, y, x + 720, y + 155), rgba(COLORS["paper"], 242), outline=rgba(COLORS["line"], 255), radius=18)
        draw.rectangle((x, y, x + 12, y + 155), fill=[COLORS["teal"], COLORS["amber"], COLORS["blue"], COLORS["amber"]][idx])
        draw_text(draw, (x + 42, y + 30), head, 31, bold=True)
        draw_text(draw, (x + 42, y + 88), body, 25, fill=COLORS["muted"], max_w=610)
    panel(draw, (150, 820, 1770, 930), rgba(COLORS["navy"], 230), radius=14)
    draw_text(draw, (200, 852), "고도화 로드맵", 31, fill=COLORS["paper"], bold=True)
    draw_text(draw, (480, 848), "DB -> 알림 큐 -> 은행원 콘솔 -> MyData/은행 API -> 내부통제 로그 -> JB 영업점 파일럿", 31, fill=(231, 241, 248), max_w=1180)
    footer(draw, 8)
    save(img, "slide-08-impact.png")


def contact_sheet():
    PREVIEW.mkdir(parents=True, exist_ok=True)
    files = sorted(OUT.glob("slide-*.png"))
    thumb_w, thumb_h = 640, 360
    sheet = Image.new("RGB", (thumb_w * 2, thumb_h * 4), (245, 247, 248))
    for i, path in enumerate(files):
        img = Image.open(path).convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        x = (i % 2) * thumb_w
        y = (i // 2) * thumb_h
        sheet.paste(img, (x, y))
    sheet.save(PREVIEW / "contact-sheet.png", quality=95)


def main():
    slide01()
    slide02()
    slide03()
    slide04()
    slide05()
    slide06()
    slide07()
    slide08()
    contact_sheet()
    print(OUT)


if __name__ == "__main__":
    main()
