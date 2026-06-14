import fs from "node:fs/promises";
import fsSync from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { spawnSync } from "node:child_process";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
process.env.HOME = process.env.HOME || process.env.USERPROFILE || "C:\\Users\\castle";

const SKILL_DIR =
  process.env.PRESENTATION_SKILL ||
  "C:\\Users\\castle\\.codex\\plugins\\cache\\openai-primary-runtime\\presentations\\26.601.10930\\skills\\presentations";

const {
  createSlideContext,
  ensureArtifactToolWorkspace,
  importArtifactTool,
  padSlideNumber,
  saveBlobToFile,
} = await import(pathToFileURL(path.join(SKILL_DIR, "scripts", "artifact_tool_utils.mjs")).href);

const slideSize = { width: 1280, height: 720 };
const workspace = path.join(ROOT, "outputs", "manual-20260614-mvp-ppt", "presentations", "family-care-agent");
const previewDir = path.join(workspace, "preview");
const layoutDir = path.join(workspace, "layout");
const outputDir = path.join(ROOT, "submission", "final");
const outputPptx = path.join(outputDir, "orqan137_우리_가족_안심금융_Agent_MVP제안서_GPTIMAGE_fullbleed.pptx");
const manifestPath = path.join(workspace, "artifact-build-manifest.json");
const contentPath = path.join(outputDir, "orqan137_MVP제안서_1-7_문안.md");
const contactSheetPath = path.join(previewDir, "contact-sheet.png");

const assets = {
  hero: path.join(ROOT, "docs", "assets", "gpt-ppt-family-care-hero.png"),
  gptCover: path.join(ROOT, "docs", "assets", "gpt-family-care-cover.png"),
  gptServiceBoard: path.join(ROOT, "docs", "assets", "gpt-service-board.png"),
  gptServiceMockup: path.join(ROOT, "docs", "assets", "gpt-service-mockup.png"),
  gptAgentPipeline: path.join(ROOT, "docs", "assets", "gpt-agent-pipeline.png"),
  gptPrivacyFlow: path.join(ROOT, "docs", "assets", "gpt-privacy-flow.png"),
  architecture: path.join(ROOT, "docs", "assets", "spec-system-architecture.png"),
  flow: path.join(ROOT, "docs", "assets", "spec-main-feature-flow.png"),
  scenario: path.join(ROOT, "docs", "assets", "report-privacy-scenario.png"),
};

const C = {
  ink: "#172033",
  muted: "#566170",
  navy: "#15374C",
  blue: "#246C97",
  teal: "#139A8E",
  mint: "#E8F6F2",
  amber: "#E4A53D",
  amberSoft: "#FFF2DB",
  rose: "#F7D6D6",
  paper: "#FFFFFF",
  bg: "#F6F8F5",
  line: "#CAD6DF",
  softBlue: "#E7F1F8",
  softGray: "#EEF2F5",
};

const serviceName = "우리 가족 안심금융 Agent";
const motto = "가족에게 다 말하지 않아도, 위험은 혼자 떠안지 않게.";

function shape(slide, ctx, x, y, w, h, fill = C.paper, line = "#00000000") {
  return ctx.addShape(slide, {
    left: x,
    top: y,
    width: w,
    height: h,
    fill,
    line: { style: "solid", fill: line, width: line === "#00000000" ? 0 : 1 },
  });
}

function text(slide, ctx, value, x, y, w, h, opts = {}) {
  return ctx.addText(slide, {
    text: value,
    left: x,
    top: y,
    width: w,
    height: h,
    fontSize: opts.size ?? 20,
    bold: opts.bold ?? false,
    color: opts.color ?? C.ink,
    typeface: opts.face ?? "Malgun Gothic",
    align: opts.align ?? "left",
    valign: opts.valign ?? "top",
    fill: opts.fill ?? "#00000000",
    line: opts.line ?? { style: "solid", fill: "#00000000", width: 0 },
    insets: opts.insets ?? { left: 6, right: 6, top: 4, bottom: 4 },
  });
}

function footer(slide, ctx, page) {
  text(slide, ctx, `orqan137 | JB Fin:AI Challenge | ${String(page).padStart(2, "0")}`, 884, 682, 340, 24, {
    size: 12,
    color: "#728094",
    align: "right",
  });
}

function sectionTitle(slide, ctx, section, claim, note = "") {
  shape(slide, ctx, 56, 36, 8, 24, C.teal);
  text(slide, ctx, section, 76, 31, 420, 34, { size: 15, bold: true, color: C.blue, valign: "middle" });
  text(slide, ctx, claim, 56, 72, 910, 74, { size: 30, bold: true, color: C.ink });
  if (note) text(slide, ctx, note, 58, 154, 880, 38, { size: 15, color: C.muted });
}

function card(slide, ctx, x, y, w, h, head, body, accent = C.teal, fill = C.paper) {
  shape(slide, ctx, x, y, w, h, fill, C.line);
  shape(slide, ctx, x, y, 7, h, accent);
  text(slide, ctx, head, x + 18, y + 14, w - 34, 28, { size: 17, bold: true, color: C.ink });
  text(slide, ctx, body, x + 18, y + 50, w - 34, h - 60, { size: 13.5, color: C.muted });
}

function metric(slide, ctx, x, y, w, label, value, note, fill = C.paper, accent = C.blue) {
  shape(slide, ctx, x, y, w, 126, fill, C.line);
  text(slide, ctx, label, x + 16, y + 14, w - 32, 22, { size: 12.5, bold: true, color: accent });
  text(slide, ctx, value, x + 16, y + 40, w - 32, 40, { size: 25, bold: true, color: C.ink });
  text(slide, ctx, note, x + 16, y + 86, w - 32, 26, { size: 11.5, color: C.muted });
}

function pill(slide, ctx, x, y, w, label, fill = C.softBlue, color = C.blue) {
  shape(slide, ctx, x, y, w, 34, fill, C.line);
  text(slide, ctx, label, x, y + 5, w, 22, { size: 12.5, bold: true, color, align: "center" });
}

function bg(slide, ctx, color = C.bg) {
  shape(slide, ctx, 0, 0, slideSize.width, slideSize.height, color);
}

async function imageBg(slide, ctx, imagePath, overlay = "#F6F8F5DD") {
  if (fsSync.existsSync(imagePath)) {
    await ctx.addImage(slide, {
      path: imagePath,
      left: 0,
      top: 0,
      width: slideSize.width,
      height: slideSize.height,
      fit: "cover",
      alt: "Full-bleed GPT image slide background",
    });
    shape(slide, ctx, 0, 0, slideSize.width, slideSize.height, overlay);
    return;
  }
  bg(slide, ctx);
}

async function slideCover(presentation, ctx) {
  const slide = presentation.slides.add();
  if (fsSync.existsSync(assets.hero)) {
    await ctx.addImage(slide, {
      path: assets.hero,
      left: 0,
      top: 0,
      width: 1280,
      height: 720,
      fit: "cover",
      alt: "GPT-image product visual for family financial care agent",
    });
    shape(slide, ctx, 0, 0, 1280, 720, "#0A223899");
  } else {
    bg(slide, ctx, C.navy);
  }
  shape(slide, ctx, 42, 42, 500, 628, "#15374CE8", "#15374C");
  text(slide, ctx, "JB 금융그룹 Fin:AI Challenge", 64, 52, 380, 28, { size: 15, bold: true, color: "#BEE5F4" });
  text(slide, ctx, serviceName, 62, 126, 470, 122, { size: 45, bold: true, color: C.paper });
  text(slide, ctx, motto, 66, 288, 430, 60, { size: 22, color: "#E7F1F8" });
  text(
    slide,
    ctx,
    "가족 단위 LifeLong WM을 프라이버시 게이트와 은행원 handoff로 확장한 Agent orchestration MVP",
    66,
    376,
    430,
    72,
    { size: 17, color: "#C8D9E5" },
  );
  metric(slide, ctx, 66, 506, 132, "핵심", "가족 WM", "부모-자녀-관리자", "#EEF7F4", C.teal);
  metric(slide, ctx, 216, 506, 132, "구현", "Agent", "판단-행동-검증", "#FFF2DB", C.amber);
  metric(slide, ctx, 366, 506, 132, "시연", "JSON", "흐름 전 단계 기록", "#E7F1F8", C.blue);
  text(slide, ctx, "Team orqan137 | 2026.06.14", 66, 672, 360, 26, { size: 13, color: "#B9C8D2" });
  return slide;
}

async function slideSummary(presentation, ctx) {
  const slide = presentation.slides.add();
  await imageBg(slide, ctx, assets.gptServiceBoard, "#F6F8F5B8");
  sectionTitle(slide, ctx, "1. Summary", "프라이버시를 침해하지 않고 가족 금융 위험을 먼저 발견하는 Agent");
  const rows = [
    ["팀명", "orqan137"],
    ["서비스명", serviceName],
    ["선택 주제", "지정주제 1. LifeLong WM AI Agent"],
    ["한줄소개", "가족에게 모든 금융정보를 공개하지 않아도, AI Agent가 위험을 감지하고 은행 상담까지 연결합니다."],
    ["MVP 범위", "가족 권한 관리, LLM 판단, 위험 감지, 마스킹 알림, 은행원 handoff, JSON 시연 로그"],
  ];
  let y = 206;
  for (const [k, v] of rows) {
    shape(slide, ctx, 62, y, 160, 58, C.softBlue, C.line);
    text(slide, ctx, k, 80, y + 18, 122, 24, { size: 15, bold: true, color: C.blue });
    shape(slide, ctx, 222, y, 574, 58, C.paper, C.line);
    text(slide, ctx, v, 240, y + 13, 528, 34, { size: k === "한줄소개" || k === "MVP 범위" ? 14 : 16, color: C.ink });
    y += 62;
  }
  metric(slide, ctx, 846, 214, 135, "판단", "LLM", "위험과 공개 범위", C.paper, C.teal);
  metric(slide, ctx, 1002, 214, 135, "행동", "상담", "알림과 연결", C.paper, C.amber);
  metric(slide, ctx, 846, 368, 135, "검증", "Trace", "근거 저장", C.paper, C.blue);
  metric(slide, ctx, 1002, 368, 135, "확장", "DB", "본선 고도화", C.paper, "#8B5CF6");
  text(slide, ctx, "제출 포인트: 주제 1을 개인이 아닌 가족 생애주기 WM으로 확장하되, 정보 공개는 동의와 필요 최소 원칙으로 통제합니다.", 846, 542, 302, 76, {
    size: 14,
    color: C.muted,
  });
  footer(slide, ctx, 2);
  return slide;
}

async function slideProblem(presentation, ctx) {
  const slide = presentation.slides.add();
  await imageBg(slide, ctx, assets.gptPrivacyFlow, "#F6F8F5C2");
  sectionTitle(
    slide,
    ctx,
    "2. 문제 정의",
    "가족 금융관리의 진짜 병목은 '정보 부족'과 '말하기 어려움'이 동시에 생긴다는 점입니다.",
    "고령 부모, 40-50대 관리자, 10-20대 자녀는 각기 다른 금융 위험과 사생활 부담을 가집니다.",
  );
  card(
    slide,
    ctx,
    60,
    214,
    352,
    186,
    "고령 부모",
    "보이스피싱, 고액 이체, 의료비 증가가 생겨도 자녀에게 실수나 민감한 내역을 말하기 어렵습니다. 은행 도움은 필요하지만 먼저 연결되기 어렵습니다.",
    C.amber,
    C.amberSoft,
  );
  card(
    slide,
    ctx,
    464,
    214,
    352,
    186,
    "40-50대 가족 관리자",
    "부모와 자녀를 함께 챙겨야 하지만, 모든 계좌와 소비를 직접 볼 수도 없고 봐서도 안 됩니다. 위험 요약과 실행 경로가 필요합니다.",
    C.teal,
    C.mint,
  );
  card(
    slide,
    ctx,
    868,
    214,
    352,
    186,
    "10-20대 자녀",
    "월세, 공과금, 군적금, 소비 습관 문제가 생겨도 부모에게 세부 내역을 공개하기 싫을 수 있습니다. 자기주도 상담과 보호 장치가 필요합니다.",
    C.blue,
    C.softBlue,
  );
  shape(slide, ctx, 60, 450, 1160, 102, C.paper, C.line);
  text(slide, ctx, "해결해야 할 질문", 86, 474, 180, 28, { size: 17, bold: true, color: C.ink });
  text(
    slide,
    ctx,
    "가족 구성원의 사생활을 지키면서도, 금융사고와 생애주기 리스크는 놓치지 않게 하려면 무엇을 자동 판단하고 누구에게 어떤 수준으로 알려야 하는가?",
    272,
    470,
    880,
    42,
    { size: 18, bold: true, color: C.navy },
  );
  metric(slide, ctx, 110, 584, 192, "KPI 1", "탐지", "고위험 이벤트 식별률", C.paper, C.teal);
  metric(slide, ctx, 326, 584, 192, "KPI 2", "보호", "민감정보 노출 최소화", C.paper, C.blue);
  metric(slide, ctx, 542, 584, 192, "KPI 3", "전환", "은행원 상담 연결률", C.paper, C.amber);
  metric(slide, ctx, 758, 584, 192, "KPI 4", "검증", "JSON trace 재현성", C.paper, "#8B5CF6");
  footer(slide, ctx, 3);
  return slide;
}

async function slideSolution(presentation, ctx) {
  const slide = presentation.slides.add();
  await imageBg(slide, ctx, assets.gptAgentPipeline, "#F6F8F5BF");
  sectionTitle(slide, ctx, "3. 제안 솔루션 개요", "사용자 요청과 자동 이벤트를 Agent가 해석하고, 권한에 맞는 행동만 실행합니다.");
  text(slide, ctx, "사용자 입력/이벤트 -> FastAPI -> Orchestrator -> LLM Planner -> 전문 기능 -> Privacy Gate -> 알림/상담/JSON Trace", 62, 164, 1080, 34, {
    size: 18,
    bold: true,
    color: C.navy,
  });
  if (fsSync.existsSync(assets.architecture)) {
    await ctx.addImage(slide, {
      path: assets.architecture,
      left: 54,
      top: 218,
      width: 742,
      height: 376,
      fit: "contain",
      alt: "System architecture diagram",
    });
  }
  card(
    slide,
    ctx,
    840,
    226,
    334,
    98,
    "판단",
    "LLM이 요청 의도, 대상 가족, 위험 강도, 공개 가능 범위를 먼저 구조화합니다.",
    C.teal,
    C.mint,
  );
  card(
    slide,
    ctx,
    840,
    344,
    334,
    98,
    "행동",
    "Agent가 추가 질문, 근거 조회, 요약 알림, 은행원 상담 handoff 중 다음 행동을 선택합니다.",
    C.amber,
    C.amberSoft,
  );
  card(
    slide,
    ctx,
    840,
    462,
    334,
    98,
    "검증/개선",
    "마스킹 결과와 실행 근거를 JSON으로 남기고, 반복 위험은 playbook memory로 축적합니다.",
    C.blue,
    C.softBlue,
  );
  text(slide, ctx, "MVP는 실계좌 연동 대신 합성 가족 데이터와 공개 금융 지표로 검증합니다. 본선 확장 시 MyData/은행 API/알림 큐/상담 예약 DB를 연결합니다.", 74, 626, 1000, 40, {
    size: 14,
    color: C.muted,
  });
  footer(slide, ctx, 4);
  return slide;
}

async function slideFeatures(presentation, ctx) {
  const slide = presentation.slides.add();
  await imageBg(slide, ctx, assets.gptServiceMockup, "#F6F8F5BC");
  sectionTitle(slide, ctx, "4. 주요 기능 정의", "기능명은 서비스 관점으로 보이되, 내부는 Agent 판단-행동-검증 구조로 동작합니다.");
  const items = [
    ["가족 권한 관리", "구성원별 공개 범위와 보호자 알림 수준을 분리합니다.", "MVP"],
    ["가족 WM 위험 요약", "자산, 부채, 현금흐름, 부양비 영향을 가족 단위로 요약합니다.", "MVP"],
    ["고령 부모 이상거래 감지", "보이스피싱/고액 이체/새 수취인 위험을 탐지합니다.", "MVP"],
    ["청년 생활금융 코칭", "월세, 공과금, 군적금, 청년계좌, 과소비 위험을 안내합니다.", "MVP"],
    ["은행원 상담 handoff", "민감정보를 가리고 상담 사유와 필요 조치만 은행원에게 넘깁니다.", "MVP"],
    ["상속/보험/건강 리스크 triage", "정밀 세무 계산보다 상담 필요성과 준비자료를 먼저 분류합니다.", "MVP+"],
    ["장기 메모리", "반복 패턴을 reflection/playbook으로 요약합니다.", "MVP"],
    ["시연용 JSON trace", "입력, 판단, 행동, 마스킹, 결과를 단계별로 기록합니다.", "MVP"],
  ];
  const xs = [60, 350, 640, 930];
  const ys = [210, 412];
  items.forEach((item, idx) => {
    const x = xs[idx % 4];
    const y = ys[Math.floor(idx / 4)];
    card(slide, ctx, x, y, 250, 148, item[0], item[1], idx % 3 === 0 ? C.teal : idx % 3 === 1 ? C.blue : C.amber);
    pill(slide, ctx, x + 164, y + 104, 62, item[2], item[2] === "MVP+" ? C.amberSoft : C.mint, item[2] === "MVP+" ? C.amber : C.teal);
  });
  shape(slide, ctx, 60, 586, 1160, 52, C.paper, C.line);
  text(slide, ctx, "알림 구현 범위", 84, 602, 150, 24, { size: 16, bold: true, color: C.ink });
  text(slide, ctx, "현재 MVP는 Agent 실행 결과로 알림/상담 요청 객체를 생성합니다. 실제 푸시, 문자, 예약 시스템은 DB와 notification queue 연결 시 확장합니다.", 242, 600, 880, 28, {
    size: 15,
    color: C.muted,
  });
  footer(slide, ctx, 5);
  return slide;
}

async function slideDataTech(presentation, ctx) {
  const slide = presentation.slides.add();
  await imageBg(slide, ctx, assets.gptServiceBoard, "#F6F8F5C2");
  sectionTitle(slide, ctx, "5. 데이터 및 기술 활용", "공개 금융 지표로 현실감을 보정하고, 합성 페르소나로 프라이버시 안전한 검증 데이터를 만듭니다.");
  card(
    slide,
    ctx,
    60,
    202,
    348,
    300,
    "활용 데이터",
    "- 가족 합성 거래/자산/보험 demo data\n- NVIDIA Nemotron-Personas-Korea 기반 페르소나 seed\n- 가계금융복지조사, 가계동향조사, 고령자 통계\n- 청년 실태조사, 병사 봉급/군적금 공개자료\n- 보이스피싱 공개자료, 한국은행 기준금리",
    C.teal,
    C.mint,
  );
  card(
    slide,
    ctx,
    466,
    202,
    348,
    300,
    "기술 구조",
    "- FastAPI backend: /agent/run\n- React/Vite frontend: 시나리오 선택, 결과 trace 표시\n- Gemma OpenAI-compatible endpoint: LLM 판단\n- Custom lightweight orchestration: planner, domain tools, privacy gate\n- JSON runtime store: demo DB 역할",
    C.blue,
    C.softBlue,
  );
  card(
    slide,
    ctx,
    872,
    202,
    348,
    300,
    "제약 및 대응",
    "- 실계좌/실고객 데이터 미사용: 합성 데이터로 안전 검증\n- 실시간 푸시 미구현: alert object와 handoff packet 생성\n- 세무 정밀 계산 제한: 상담 필요성 triage로 범위 통제\n- 환각 리스크: rule score와 JSON trace로 근거 검증",
    C.amber,
    C.amberSoft,
  );
  shape(slide, ctx, 60, 548, 1160, 74, C.paper, C.line);
  text(slide, ctx, "데이터 링크 부록", 86, 568, 180, 24, { size: 16, bold: true, color: C.ink });
  text(
    slide,
    ctx,
    "Hugging Face: nvidia/Nemotron-Personas-Korea | 공개자료: 한국은행, 통계청, 국무조정실 청년 실태조사, 보이스피싱 대응 공개자료, 병사 봉급/장병내일준비적금 정책자료",
    266,
    564,
    860,
    34,
    { size: 13.5, color: C.muted },
  );
  footer(slide, ctx, 6);
  return slide;
}

async function slideScenario(presentation, ctx) {
  const slide = presentation.slides.add();
  await imageBg(slide, ctx, assets.gptPrivacyFlow, "#F6F8F5BA");
  sectionTitle(slide, ctx, "6. 사용자 시나리오/유즈케이스", "숨기고 싶은 세부정보는 보호하고, 해결이 필요한 위험은 은행 상담까지 이어갑니다.");
  if (fsSync.existsSync(assets.flow)) {
    await ctx.addImage(slide, {
      path: assets.flow,
      left: 50,
      top: 202,
      width: 540,
      height: 330,
      fit: "contain",
      alt: "Main feature flow diagram",
    });
  }
  card(
    slide,
    ctx,
    632,
    206,
    272,
    134,
    "S1. 할아버지 이상거래",
    "새 수취인 고액 이체와 보이스피싱 문구를 감지합니다. 아들에게는 세부 거래내역 대신 위험 요약만 보내고 은행원 상담을 연결합니다.",
    C.amber,
    C.amberSoft,
  );
  card(
    slide,
    ctx,
    934,
    206,
    272,
    134,
    "S2. 손자의 월세/공과금",
    "연체 위험과 군적금 만기 자금을 감지하되, 부모에게 소비내역을 노출하지 않고 본인 상담과 저축/납부 계획을 제안합니다.",
    C.blue,
    C.softBlue,
  );
  card(
    slide,
    ctx,
    632,
    372,
    272,
    134,
    "S3. 중년 관리자 요약",
    "관리자는 가족 전체 위험 순위와 필요한 조치만 봅니다. 구성원이 숨긴 상세 자산과 소비는 Privacy Gate가 차단합니다.",
    C.teal,
    C.mint,
  );
  card(
    slide,
    ctx,
    934,
    372,
    272,
    134,
    "S4. 은행원 배정",
    "Agent는 상담 사유, 긴급도, 필요한 확인 질문, 공개 가능한 정보만 묶어 은행원 handoff packet을 생성합니다.",
    "#8B5CF6",
    C.paper,
  );
  shape(slide, ctx, 72, 584, 1082, 50, C.paper, C.line);
  text(slide, ctx, "시연 흐름", 96, 600, 120, 22, { size: 15, bold: true, color: C.ink });
  text(slide, ctx, "페르소나 선택 -> 사용자 요청/이벤트 입력 -> LLM 판단 -> 전문 기능 실행 -> Privacy Gate -> 알림/상담 결과 -> JSON trace 저장", 220, 597, 860, 26, {
    size: 15,
    bold: true,
    color: C.navy,
  });
  footer(slide, ctx, 7);
  return slide;
}

async function slideImpact(presentation, ctx) {
  const slide = presentation.slides.add();
  await imageBg(slide, ctx, assets.gptCover, "#F6F8F5BC");
  sectionTitle(slide, ctx, "7. 기대 효과 및 향후 확장성", "가족의 안심, 은행의 상담 품질, JB금융의 AX 전환을 동시에 연결합니다.");
  const impacts = [
    ["고객가치", "말하기 어려운 금융 실수와 위험을 혼자 떠안지 않게 합니다."],
    ["업무효율", "은행원은 상담 전 위험 요약, 확인 질문, 공개 가능 정보만 먼저 받습니다."],
    ["리스크 감소", "보이스피싱, 연체, 보험 공백, 부양비 충격을 조기에 triage합니다."],
    ["수익기회", "WM, 연금, 보험, 상속/증여 상담의 가족 단위 접점을 만듭니다."],
  ];
  impacts.forEach((item, idx) => {
    const x = idx < 2 ? 62 : 654;
    const y = idx % 2 === 0 ? 210 : 342;
    card(slide, ctx, x, y, 520, 100, item[0], item[1], idx % 2 === 0 ? C.teal : C.amber, idx % 2 === 0 ? C.mint : C.amberSoft);
  });
  shape(slide, ctx, 62, 502, 1112, 106, C.paper, C.line);
  text(slide, ctx, "고도화 로드맵", 92, 526, 170, 26, { size: 17, bold: true, color: C.ink });
  text(
    slide,
    ctx,
    "1차 MVP: 합성 데이터와 JSON trace로 Agent 동작 검증 | 본선: DB, 알림 큐, 은행원 콘솔, 실제 시연 영상 | 파일럿: JB 계열 영업점 상담, MyData/은행 API, 내부통제 로그, 책임소재 체계",
    264,
    520,
    824,
    46,
    { size: 15, color: C.muted },
  );
  metric(slide, ctx, 96, 632, 190, "평가항목 대응", "5/5", "주제, 사업, 기술, MVP, 리스크", C.paper, C.teal);
  metric(slide, ctx, 318, 632, 190, "시연 영상", "준비 가능", "10개 시나리오 JSON 기록", C.paper, C.blue);
  metric(slide, ctx, 540, 632, 190, "운영 리스크", "통제 설계", "마스킹, 동의, trace", C.paper, C.amber);
  footer(slide, ctx, 8);
  return slide;
}

function buildTextDraft() {
  return `# JB 금융그룹 Fin:AI Challenge MVP 제안서 문안

## 표지
- 팀명: orqan137
- 서비스명: ${serviceName}
- 문장: ${motto}

## 1. Summary
- 팀명: orqan137
- 서비스명: ${serviceName}
- 선택 주제: 지정주제 1. LifeLong WM AI Agent
- 한줄소개: 가족에게 모든 금융정보를 공개하지 않아도, AI Agent가 위험을 감지하고 은행 상담까지 연결합니다.
- MVP 범위: 가족 권한 관리, LLM 판단, 위험 감지, 마스킹 알림, 은행원 handoff, JSON 시연 로그

## 2. 문제 정의
- 고령 부모는 보이스피싱, 고액 이체, 의료비 증가가 생겨도 자녀에게 실수나 민감한 내역을 말하기 어렵습니다.
- 40-50대 가족 관리자는 부모와 자녀를 함께 챙겨야 하지만 모든 계좌와 소비를 직접 볼 수도 없고 봐서도 안 됩니다.
- 10-20대 자녀는 월세, 공과금, 군적금, 소비 습관 문제가 생겨도 부모에게 세부 내역을 공개하기 싫을 수 있습니다.
- 해결 질문: 가족 구성원의 사생활을 지키면서도 금융사고와 생애주기 리스크는 놓치지 않게 하려면 무엇을 자동 판단하고 누구에게 어떤 수준으로 알려야 하는가?

## 3. 제안 솔루션 개요
- 사용자 입력/이벤트 -> FastAPI -> Orchestrator -> LLM Planner -> 전문 기능 -> Privacy Gate -> 알림/상담/JSON Trace
- LLM이 요청 의도, 대상 가족, 위험 강도, 공개 가능 범위를 먼저 구조화합니다.
- Agent가 추가 질문, 근거 조회, 요약 알림, 은행원 상담 handoff 중 다음 행동을 선택합니다.
- 마스킹 결과와 실행 근거를 JSON으로 남기고, 반복 위험은 playbook memory로 축적합니다.

## 4. 주요 기능 정의
- 가족 권한 관리: 구성원별 공개 범위와 보호자 알림 수준을 분리합니다.
- 가족 WM 위험 요약: 자산, 부채, 현금흐름, 부양비 영향을 가족 단위로 요약합니다.
- 고령 부모 이상거래 감지: 보이스피싱/고액 이체/새 수취인 위험을 탐지합니다.
- 청년 생활금융 코칭: 월세, 공과금, 군적금, 청년계좌, 과소비 위험을 안내합니다.
- 은행원 상담 handoff: 민감정보를 가리고 상담 사유와 필요 조치만 은행원에게 넘깁니다.
- 상속/보험/건강 리스크 triage: 정밀 계산보다 상담 필요성과 준비자료를 먼저 분류합니다.
- 장기 메모리: 반복 패턴을 reflection/playbook으로 요약합니다.
- 시연용 JSON trace: 입력, 판단, 행동, 마스킹, 결과를 단계별로 기록합니다.

## 5. 데이터 및 기술 활용
- 데이터: 가족 합성 거래/자산/보험 demo data, NVIDIA Nemotron-Personas-Korea 기반 페르소나 seed, 가계금융복지조사, 가계동향조사, 고령자 통계, 청년 실태조사, 보이스피싱 공개자료, 한국은행 기준금리, 병사 봉급/군적금 공개자료
- 기술: FastAPI backend, React/Vite frontend, Gemma OpenAI-compatible endpoint, custom lightweight orchestration, JSON runtime store
- 제약 대응: 실계좌/실고객 데이터는 사용하지 않고 합성 데이터로 검증하며, 실제 푸시/문자/예약은 본선에서 DB와 notification queue로 확장합니다.

## 6. 사용자 시나리오/유즈케이스
- 할아버지 이상거래: 새 수취인 고액 이체와 보이스피싱 문구를 감지하고, 아들에게는 세부 거래내역 대신 위험 요약만 보내며 은행원 상담을 연결합니다.
- 손자의 월세/공과금: 연체 위험과 군적금 만기 자금을 감지하되, 부모에게 소비내역을 노출하지 않고 본인 상담과 납부/저축 계획을 제안합니다.
- 중년 관리자 요약: 관리자는 가족 전체 위험 순위와 필요한 조치만 보고, 구성원이 숨긴 상세 자산과 소비는 Privacy Gate가 차단합니다.
- 은행원 배정: Agent는 상담 사유, 긴급도, 필요한 확인 질문, 공개 가능한 정보만 묶어 은행원 handoff packet을 생성합니다.

## 7. 기대 효과 및 향후 확장성
- 고객가치: 말하기 어려운 금융 실수와 위험을 혼자 떠안지 않게 합니다.
- 업무효율: 은행원은 상담 전 위험 요약, 확인 질문, 공개 가능 정보만 먼저 받습니다.
- 리스크 감소: 보이스피싱, 연체, 보험 공백, 부양비 충격을 조기에 triage합니다.
- 수익기회: WM, 연금, 보험, 상속/증여 상담의 가족 단위 접점을 만듭니다.
- 고도화: DB, 알림 큐, 은행원 콘솔, 실제 시연 영상, JB 영업점 파일럿, MyData/은행 API, 내부통제 로그로 확장합니다.
`;
}

function runContactSheet(previewPaths) {
  const python = process.env.PYTHON || "python";
  const script = path.join(SKILL_DIR, "scripts", "make_contact_sheet.py");
  const result = spawnSync(python, [script, "--output", contactSheetPath, ...previewPaths], {
    encoding: "utf8",
    maxBuffer: 20 * 1024 * 1024,
  });
  if (result.status !== 0) {
    console.warn(["contact sheet generation failed", result.stdout, result.stderr].filter(Boolean).join("\n"));
    return null;
  }
  return contactSheetPath;
}

async function main() {
  await fs.mkdir(outputDir, { recursive: true });
  await fs.mkdir(previewDir, { recursive: true });
  await fs.mkdir(layoutDir, { recursive: true });
  await fs.writeFile(contentPath, `\uFEFF${buildTextDraft()}`, "utf8");

  await ensureArtifactToolWorkspace(workspace);
  const artifact = await importArtifactTool(workspace);
  const { Presentation, PresentationFile } = artifact;
  const presentation = Presentation.create({ slideSize });
  const ctx = createSlideContext(artifact, {
    slideSize,
    workspaceDir: workspace,
    outputDir,
    assetDir: path.join(workspace, "assets"),
    titleFont: "Malgun Gothic",
    bodyFont: "Malgun Gothic",
  });

  const slides = [
    await slideCover(presentation, ctx),
    await slideSummary(presentation, ctx),
    await slideProblem(presentation, ctx),
    await slideSolution(presentation, ctx),
    await slideFeatures(presentation, ctx),
    await slideDataTech(presentation, ctx),
    await slideScenario(presentation, ctx),
    await slideImpact(presentation, ctx),
  ];

  const previewPaths = [];
  const layoutResults = [];
  for (let i = 0; i < slides.length; i += 1) {
    const previewPath = path.join(previewDir, `slide-${padSlideNumber(i + 1)}.png`);
    const preview = await presentation.export({ slide: slides[i], format: "png", scale: 1 });
    await saveBlobToFile(preview, previewPath);
    previewPaths.push(previewPath);
    try {
      const layout = await presentation.export({ slide: slides[i], format: "layout" });
      const layoutPath = path.join(layoutDir, `slide-${padSlideNumber(i + 1)}.layout.json`);
      await saveBlobToFile(layout, layoutPath);
      layoutResults.push({ layoutPath });
    } catch (error) {
      layoutResults.push({ layoutError: error.message || String(error) });
    }
  }

  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(outputPptx);
  const stat = await fs.stat(outputPptx);
  const contactSheet = runContactSheet(previewPaths);
  const manifest = {
    output: outputPptx,
    outputBytes: stat.size,
    slideCount: slides.length,
    contentPath,
    previewDir,
    previewPaths,
    layoutDir,
    layoutResults,
    contactSheet,
    assets,
  };
  await fs.writeFile(manifestPath, `${JSON.stringify(manifest, null, 2)}\n`, "utf8");
  console.log(JSON.stringify(manifest, null, 2));
}

main().catch((error) => {
  console.error(error.stack || error.message || String(error));
  process.exit(1);
});
