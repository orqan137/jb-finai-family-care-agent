# JB Fin:AI Challenge 맞춤 Agent 연구 정리

작성일: 2026-06-09  
목적: JB금융그룹 Fin:AI Challenge의 `AI Agent 서비스 MVP` 기획서, 기능명세서, 발표자료에 바로 쓸 수 있는 연구 근거와 설계 방향 정리

## 1. 서브에이전트 토론 요약

이번 조사는 네 역할로 나눠 진행했다.

| 역할 | 담당 관점 | 주요 결론 |
|---|---|---|
| Agent A | Agent 아키텍처 | ReAct + Tool calling + Guardrails가 MVP 기본 골격. Multi-agent는 2-3개 역할만 고정하는 편이 현실적. |
| Agent B | RAG, 검증, 평가 | FinanceBench식 평가셋 + RAGAS 대시보드 + Self-RAG식 재검색/자기검증이 금융 신뢰성을 가장 잘 보여줌. |
| Agent C | 금융, 준법, 리스크 | BIS/NIST/BoE-FCA/FINRA 계열 자료가 금융권 Human-in-the-loop, 책임성, 감사 로그의 근거가 됨. |
| Agent D | 제품 전략 | `LifeLong WM + Compliance Guardrail` 조합이 대회 주제와 평가표에 가장 잘 맞음. |

### 합의된 방향

1. **단순 챗봇은 약하다.** 대회 요구는 `판단 -> 행동 -> 검증/개선` 구조의 Agent다.
2. **금융 서비스는 근거가 기능이다.** 답변보다 중요한 것은 어떤 문서/데이터/규칙에 근거했는지 보여주는 능력이다.
3. **완전 자동 실행보다 반자율이 안전하다.** 금융거래, 상품 권유, 보호자 알림 등은 사람 승인 게이트를 둬야 한다.
4. **MVP는 넓게보다 깊게.** JB 전 계열사 슈퍼앱보다 고령 고객 LifeLong WM 시나리오 하나를 선명하게 보여주는 편이 좋다.

### 토론 끝에 정한 추천 서비스 방향

**고령 고객 안심 라이프케어 WM Agent**

LifeLong WM을 메인 주제로 잡고, 준법/리스크 검토 Agent를 안전장치로 붙인다. 서비스는 은퇴 이후 현금흐름, 연금, 보험 공백, 소비 패턴, 이상거래, 보호자 알림, 쉬운 UI를 하나의 Agent 워크플로로 묶는다.

한 줄 포지셔닝:

> 고령 고객의 돈, 생활, 판단 리스크를 함께 지키는 JB형 Slow Banking AI Agent

## 2. 대회 평가표와 연구 매핑

| 평가항목 | 대응 연구/자료 | 제안서에 넣을 메시지 |
|---|---|---|
| 주제적합성 및 문제정의 | BIS WP 1194, 통계청 고령자 통계, JB 주제 안내 | 금융 AI Agent는 금융업무와 고객경험을 재설계하는 흐름이며, 고령화와 디지털 금융 소외는 LifeLong WM의 명확한 문제다. |
| 금융업무·사업 연계성 및 고객가치 | NIST AI RMF, BoE/FCA AI in UK financial services, 금융소비자보호법 | 금융권 AI는 인간 감독, 기록 보존, 설명 가능성, 준법 검토가 필수다. |
| AI Agent 설계 및 기술적 구현 가능성 | ReAct, Toolformer, CoALA, AutoGen | Agent를 의도 분류, 검색, 계산, 위험 판단, 준법 검토, 답변 생성 역할로 구조화한다. |
| MVP 완성도 및 검증 가능성 | FinanceBench, RAGAS, AgentBench, tau-bench | 데모에 정답률뿐 아니라 근거 정확도, 검색 품질, Tool call 성공률, 재검증 결과를 보여준다. |
| 혁신성·확장성 및 운영 리스크 관리 | Self-RAG, CRAG, NIST GenAI Profile, LegalBench | 근거 부족 시 재검색/거절하고, 준법 리스크는 별도 검토 Agent가 점검한다. |

## 3. 핵심 논문 및 자료

### 3.1 Agent 아키텍처

#### 1. ReAct: Synergizing Reasoning and Acting in Language Models

- 연도: 2022 / ICLR 2023
- 링크: https://arxiv.org/abs/2210.03629
- 로컬 PDF: [react_reasoning_acting_2022.pdf](./pdfs/react_reasoning_acting_2022.pdf)
- 핵심: LLM이 추론과 행동을 번갈아 수행한다. 즉, 질문을 해석하고, 필요한 도구를 호출하고, 관찰 결과를 바탕으로 다음 행동을 정한다.
- 대회 활용: `판단 -> 행동 -> 검증` 구조를 설명하는 가장 좋은 기본 논문이다. 예를 들어 고객 질문을 받으면 Agent가 연금 데이터 조회, 소비 패턴 계산, 사기 위험 점검, 설명 생성으로 이어간다.
- 주의: 내부 추론 과정을 그대로 사용자에게 보여주기보다, `실행 로그`, `근거`, `판단 결과`로 구조화해 보여주는 편이 안전하다.

#### 2. Toolformer: Language Models Can Teach Themselves to Use Tools

- 연도: 2023
- 링크: https://arxiv.org/abs/2302.04761
- 로컬 PDF: [toolformer_2023.pdf](./pdfs/toolformer_2023.pdf)
- 핵심: LLM이 언제 어떤 외부 도구/API를 호출해야 하는지 학습할 수 있음을 보인다.
- 대회 활용: 금리, 환율, 상품 약관, 연금 계산, 이상거래 탐지처럼 최신성/정확성이 중요한 부분은 LLM 내부지식이 아니라 도구로 처리해야 한다는 근거가 된다.
- 주의: 해커톤에서는 논문식 학습을 구현하기보다 function calling, schema validation, tool router로 축약한다.

#### 3. Cognitive Architectures for Language Agents (CoALA)

- 연도: 2023
- 링크: https://arxiv.org/abs/2309.02427
- 로컬 PDF: [coala_cognitive_architectures_2023.pdf](./pdfs/coala_cognitive_architectures_2023.pdf)
- 핵심: 언어 Agent를 메모리, 행동 공간, 의사결정 루프, 내부/외부 행동으로 나눠 설명한다.
- 대회 활용: 기능명세서의 시스템 구성도에 `LLM Planner`, `Memory`, `Tools`, `Policy/Guardrail`, `Observation Log`를 넣는 근거로 좋다.
- 주의: 구현 레시피보다 개념 프레임워크에 가깝다.

#### 4. Reflexion: Language Agents with Verbal Reinforcement Learning

- 연도: 2023
- 링크: https://arxiv.org/abs/2303.11366
- 로컬 PDF: [reflexion_2023.pdf](./pdfs/reflexion_2023.pdf)
- 핵심: Agent가 실패 후 자기 피드백을 텍스트 메모리로 저장하고 다음 시도에 활용한다.
- 대회 활용: `근거 부족`, `계산 오류`, `규정 위반 가능성`을 실패 사유로 기록하고 재시도하는 루프를 만들 수 있다.
- 주의: 자기반성은 사실 검증을 대체하지 못한다. 룰 엔진, 검색 근거, 사람 검토와 함께 써야 한다.

#### 5. AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation

- 연도: 2023
- 링크: https://arxiv.org/abs/2308.08155
- 로컬 PDF: [autogen_multi_agent_2023.pdf](./pdfs/autogen_multi_agent_2023.pdf)
- 핵심: 여러 Agent가 대화하며 도구, 코드 실행, 사람 입력을 조합한다.
- 대회 활용: `상담 Agent`, `금융 분석 Agent`, `준법 검토 Agent`, `요약/설명 Agent`로 역할을 나누는 근거가 된다.
- 주의: 멀티 Agent는 비용과 지연이 커질 수 있다. MVP에서는 2-3개 Agent로 제한하고 종료 조건을 명확히 둔다.

### 3.2 RAG, 근거, 검증, 평가

#### 6. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks

- 연도: 2020 / NeurIPS
- 링크: https://arxiv.org/abs/2005.11401
- 로컬 PDF: [rag_knowledge_intensive_2020.pdf](./pdfs/rag_knowledge_intensive_2020.pdf)
- 핵심: LLM의 내부 지식과 외부 검색 메모리를 결합하는 RAG의 원형.
- 대회 활용: 금융 Agent가 약관, 규정, 상품 설명서, 공시, FAQ를 검색해 답해야 하는 이유를 설명한다.
- 주의: 현대적 Agent 평가나 guardrail은 별도 자료로 보강해야 한다.

#### 7. Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection

- 연도: 2023
- 링크: https://arxiv.org/abs/2310.11511
- 로컬 PDF: [self_rag_2023.pdf](./pdfs/self_rag_2023.pdf)
- 핵심: 모델이 검색 필요성, 검색 근거의 충분성, 답변 품질을 스스로 점검한다.
- 대회 활용: 답변 전 `근거 충분성 검사`, `재검색`, `근거 부족 시 거절`을 기능으로 넣을 수 있다.
- 주의: 논문처럼 학습까지 구현하기보다 프롬프트 기반 critic 또는 룰 기반 verifier로 현실화한다.

#### 8. Corrective Retrieval Augmented Generation (CRAG)

- 연도: 2024
- 링크: https://arxiv.org/abs/2401.15884
- 로컬 PDF: [crag_2024.pdf](./pdfs/crag_2024.pdf)
- 핵심: 검색 결과가 부정확하거나 부족할 때 이를 평가하고 보정하는 RAG 구조.
- 대회 활용: 규정/약관 검색에서 엉뚱한 문단을 가져왔을 때 재검색 또는 외부 검색으로 보정하는 로직을 설명할 수 있다.
- 주의: MVP에서는 검색 점수, 문서 타입, 날짜, 출처 신뢰도 같은 단순 기준부터 적용한다.

#### 9. RAGAS: Automated Evaluation of Retrieval Augmented Generation

- 연도: 2023 / EACL 2024 Demo
- 링크: https://arxiv.org/abs/2309.15217
- 로컬 PDF: [ragas_2023.pdf](./pdfs/ragas_2023.pdf)
- 핵심: RAG 시스템을 faithfulness, answer relevancy, context precision/recall 등으로 평가한다.
- 대회 활용: MVP에 `검색 품질`, `답변 근거성`, `맥락 재현율` 대시보드를 붙이면 완성도와 검증 가능성을 강하게 보여줄 수 있다.
- 주의: LLM-as-judge 평가는 보조지표다. 금융 고위험 응답은 샘플 수작업 검토를 병행한다고 명시한다.

#### 10. FinanceBench: A New Benchmark for Financial Question Answering

- 연도: 2023
- 링크: https://arxiv.org/abs/2311.11944
- 로컬 PDF: [financebench_2023.pdf](./pdfs/financebench_2023.pdf)
- 핵심: 공시와 실적자료를 기반으로 금융 질문에 답하고 근거를 제시하는 open-book QA 벤치마크.
- 대회 활용: 우리 MVP도 `합성 마이데이터/상품설명서/약관` 기반의 작은 FinanceBench식 평가셋을 만들 수 있다.
- 주의: 미국 공시 중심이라 한국 은행/자산관리 문서에 맞춘 자체 평가셋이 필요하다.

#### 11. AgentBench and tau-bench

- AgentBench 링크: https://arxiv.org/abs/2308.03688
- tau-bench 링크: https://arxiv.org/abs/2406.12045
- 로컬 PDF: [agentbench_2023.pdf](./pdfs/agentbench_2023.pdf), [tau_bench_2024.pdf](./pdfs/tau_bench_2024.pdf)
- 핵심: Agent를 단발 답변이 아니라 도구 사용, 사용자 상호작용, 정책 준수, 장기 작업 성공률로 평가한다.
- 대회 활용: `상담 요청 -> 도구 호출 -> 위험 판단 -> 사용자 확인 -> 상담 예약` 같은 end-to-end 시나리오 평가에 적합하다.
- 주의: 금융 특화가 아니므로 평가 태스크는 우리가 직접 정의해야 한다.

### 3.3 금융, 준법, 리스크

#### 12. BIS Working Paper No.1194: Intelligent financial system: how AI is transforming finance

- 연도: 2024
- 링크: https://www.bis.org/publ/work1194.htm
- 로컬 PDF: [bis_working_paper_1194_ai_finance_2024.pdf](./pdfs/bis_working_paper_1194_ai_finance_2024.pdf)
- 핵심: AI와 AI agents가 금융 중개, 보험, 자산관리, 결제, 금융안정에 미치는 영향을 정리한다.
- 대회 활용: 금융 AI Agent가 단순 자동화가 아니라 금융 시스템의 정보 처리 방식 변화를 의미한다는 문제정의 근거가 된다.
- 주의: 구현 가이드보다는 정책/전략 레벨 자료다.

#### 13. NIST AI Risk Management Framework and Generative AI Profile

- AI RMF 링크: https://www.nist.gov/itl/ai-risk-management-framework
- GenAI Profile PDF: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
- 로컬 PDF: [nist_genai_profile_2024.pdf](./pdfs/nist_genai_profile_2024.pdf)
- 핵심: AI 리스크를 govern, map, measure, manage 관점으로 운영화한다. GenAI Profile은 생성형 AI 특유의 위험을 다룬다.
- 대회 활용: 금융 Agent에 `감사 로그`, `근거 기록`, `위험 점수`, `사람 승인`, `개인정보 최소화`를 넣는 근거가 된다.
- 주의: 자발적 프레임워크라 국내 법규 준수를 대체하지 않는다.

#### 14. LegalBench: A Collaboratively Built Benchmark for Measuring Legal Reasoning in LLMs

- 연도: 2023 / NeurIPS
- 링크: https://arxiv.org/abs/2308.11462
- 로컬 PDF: [legalbench_2023.pdf](./pdfs/legalbench_2023.pdf)
- 핵심: 법률 전문가가 설계한 법률 추론 평가 과제 모음.
- 대회 활용: 준법 Agent가 어떤 추론을 해야 하는지, 예컨대 규칙 적용, 예외 판단, 조항 매칭을 평가 항목으로 나눌 수 있다.
- 주의: 미국/영미권 법률 중심이다. 한국 금융소비자보호법, 내부 심의 기준은 별도 데이터로 구성해야 한다.

#### 15. FinGPT and BloombergGPT

- FinGPT 링크: https://arxiv.org/abs/2306.06031
- BloombergGPT 링크: https://arxiv.org/abs/2303.17564
- 로컬 PDF: [fingpt_2023.pdf](./pdfs/fingpt_2023.pdf), [bloomberggpt_2023.pdf](./pdfs/bloomberggpt_2023.pdf)
- 핵심: 금융 도메인 언어모델의 필요성과 데이터 구성을 보여준다.
- 대회 활용: 금융 도메인에서는 일반 LLM만으로 부족하고, 도메인 문서와 평가셋이 중요하다는 근거가 된다.
- 주의: 우리 MVP에서 도메인 LLM을 직접 학습할 필요는 낮다. RAG와 평가셋을 잘 만드는 것이 더 현실적이다.

#### 16. FinRobot: An Open-Source AI Agent Platform for Financial Applications using LLMs

- 연도: 2024
- 링크: https://arxiv.org/abs/2405.14767
- 로컬 PDF: [finrobot_2024.pdf](./pdfs/finrobot_2024.pdf)
- 핵심: 금융 애플리케이션용 Agent 플랫폼과 금융 분석 워크플로를 제안한다.
- 대회 활용: 데이터 수집, 분석, 리포트, 검증 Agent로 역할을 분리하는 아키텍처 참고가 된다.
- 주의: 투자 분석 중심이라 고령 고객 WM, 금융사기, 준법 설명에 맞게 재설계해야 한다.

## 4. 추천 MVP 아키텍처

### 구조

```mermaid
flowchart LR
    U["고령 고객 / 보호자 / 직원"] --> UI["Slow Banking UI"]
    UI --> O["Orchestrator Agent"]
    O --> P["Profile & Intent Agent"]
    O --> W["WM Analysis Agent"]
    O --> R["Fraud & Decision Risk Agent"]
    O --> C["Compliance Guardrail Agent"]
    O --> G["Grounded Answer Agent"]

    W --> T1["연금/자산/소비 계산 도구"]
    R --> T2["이상거래 규칙/스코어링"]
    C --> T3["금소법/약관/내부 기준 RAG"]
    G --> T4["근거 문서 검색 + Citation"]

    C --> H["Human Approval Gate"]
    R --> H
    H --> A["상담 예약 / 보호자 알림 / 설명서 생성"]
```

### Agent별 책임

| Agent | 역할 | 구현 포인트 | 참고 연구 |
|---|---|---|---|
| Orchestrator Agent | 요청을 분류하고 다음 Agent 호출 | ReAct 루프, tool router | ReAct, CoALA |
| WM Analysis Agent | 은퇴 현금흐름, 연금, 소비, 보험 공백 분석 | 계산기는 도구로 분리, 수치 검증 | Toolformer, FinanceBench |
| Fraud & Decision Risk Agent | 이상거래/의사결정 리스크 탐지 | 규칙 + LLM 설명, 보호자 알림 제안 | NIST RMF, BIS |
| Compliance Guardrail Agent | 권유성 표현, 설명의무, 부당권유 위험 점검 | 금소법/약관 RAG, 금지표현 룰 | LegalBench, FINRA 원칙 |
| Grounded Answer Agent | 쉬운 말로 설명하고 근거 제시 | Self-RAG, citation, RAGAS 평가 | Self-RAG, RAGAS, ALCE |

## 5. MVP 데모 시나리오

### 사용자

68세 은퇴 예정 고객. 예금과 부동산은 있지만 월 현금흐름이 불안정하고, 최근 낯선 계좌로 큰 금액을 이체하려는 상황.

### 흐름

1. 고객이 “은퇴 후 매달 생활비가 괜찮을까요?”라고 질문한다.
2. Agent가 합성 마이데이터에서 자산, 연금, 대출, 보험료, 소비 패턴을 조회한다.
3. WM Analysis Agent가 10년 현금흐름을 계산하고 부족 구간을 표시한다.
4. Risk Agent가 신규 수취인 고액 이체를 감지하고 “잠깐 멈춤” 경고를 띄운다.
5. Compliance Guardrail Agent가 상품 권유성 문구를 점검하고, 단정적 수익 표현을 제거한다.
6. Grounded Answer Agent가 큰 글씨와 쉬운 말로 설명한다.
7. 위험도가 높으면 보호자 알림 또는 영업점 상담 예약을 사람 승인 후 진행한다.

### 시연에서 보여줄 지표

| 지표 | 의미 | 자료 근거 |
|---|---|---|
| Context precision | 검색한 근거가 질문과 관련 있는가 | RAGAS |
| Faithfulness | 답변이 근거 문서와 일치하는가 | RAGAS, Self-RAG |
| Tool success rate | 계산/조회 도구 호출이 성공했는가 | AgentBench, tau-bench |
| Risk flag accuracy | 위험 거래/표현을 잘 잡았는가 | NIST RMF, LegalBench |
| Human approval coverage | 고위험 액션이 사람 승인 뒤에만 실행되는가 | NIST RMF, BoE/FCA, FINRA 원칙 |

## 6. 제안서 문장 샘플

### 문제 정의

한국은 2025년 65세 이상 인구가 전체 인구의 20%를 넘는 초고령사회에 진입했다. 고령 고객은 자산을 보유하고 있어도 연금, 현금흐름, 보험 공백, 금융사기, 디지털 금융 이용 장벽이 결합되면 실질적인 금융 불안을 겪는다. JB금융그룹의 LifeLong WM 주제는 단순 자산 증식이 아니라 생애 전반의 금융 안정과 쉬운 금융 접근성을 요구한다.

### 솔루션 개요

본 서비스는 ReAct 기반의 Agent orchestration, RAG 기반 근거 검색, Self-RAG식 자기검증, NIST AI RMF 기반 리스크 통제, Human-in-the-loop 승인 구조를 결합한 고령 고객 전용 LifeCare WM Agent다. Agent는 은퇴 현금흐름을 분석하고, 이상거래와 의사결정 리스크를 탐지하며, 쉬운 말로 설명하고, 필요한 경우 보호자 또는 직원 상담으로 연결한다.

### 차별성

기존 자산관리 서비스가 수익률과 상품 추천 중심이라면, 본 서비스는 생활 유지 가능성, 금융사기 예방, 설명 가능성, 준법 검토를 하나의 Agent 흐름으로 통합한다. 따라서 고객가치와 금융회사 운영 리스크 관리를 동시에 달성한다.

## 7. 피해야 할 방향

- 투자수익률 예측 중심: 규제 리스크가 크고 LifeLong WM의 생활 안정 문제와 거리가 있다.
- 일반 GPT 챗봇: Agent 요구사항인 판단, 행동, 검증 구조가 약하다.
- 실제 금융거래 자동 실행: MVP에서는 사람 승인 기반 제안까지만 가야 한다.
- 과도한 의료/건강 데이터 연동: 민감정보 이슈가 커지므로 합성 데이터와 선택 동의 흐름으로 제한한다.
- JB 전체 계열사 슈퍼앱: 범위가 넓어 데모 메시지가 흐려진다.

## 8. 참고 링크

- ReAct: https://arxiv.org/abs/2210.03629
- Toolformer: https://arxiv.org/abs/2302.04761
- Reflexion: https://arxiv.org/abs/2303.11366
- CoALA: https://arxiv.org/abs/2309.02427
- AutoGen: https://arxiv.org/abs/2308.08155
- AgentBench: https://arxiv.org/abs/2308.03688
- tau-bench: https://arxiv.org/abs/2406.12045
- RAG: https://arxiv.org/abs/2005.11401
- Self-RAG: https://arxiv.org/abs/2310.11511
- CRAG: https://arxiv.org/abs/2401.15884
- RAGAS: https://arxiv.org/abs/2309.15217
- FinanceBench: https://arxiv.org/abs/2311.11944
- FinBen: https://arxiv.org/abs/2402.12659
- FinGPT: https://arxiv.org/abs/2306.06031
- BloombergGPT: https://arxiv.org/abs/2303.17564
- LegalBench: https://arxiv.org/abs/2308.11462
- FinRobot: https://arxiv.org/abs/2405.14767
- BIS WP 1194: https://www.bis.org/publ/work1194.htm
- NIST AI RMF: https://www.nist.gov/itl/ai-risk-management-framework
- NIST GenAI Profile: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
- Bank of England/FCA AI in UK financial services 2024: https://www.bankofengland.co.uk/report/2024/artificial-intelligence-in-uk-financial-services-2024
- FINRA Regulatory Notice 24-09: https://www.finra.org/rules-guidance/notices/24-09
- 한국금융소비자보호재단 금소법 설명: https://www.kfcpf.or.kr/front/protect/protection_law.do
- 통계청 2025 고령자 통계 관련 보도: https://imnews.imbc.com/news/2025/society/article/6760907_36718.html
- OpenAI Practical Guide to Building Agents: https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf
