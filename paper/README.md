# JB Fin:AI Challenge Research Pack

이 폴더는 JB금융그룹 Fin:AI Challenge의 지정주제 1, LifeLong WM AI Agent를 위한 조사 자료입니다.

현재 최종 방향은 **우리 가족 안심금융 Agent**입니다. 40~50대 가족 관리자를 중심으로 고령 부모와 10~20대 자녀의 금융 위험을 함께 관리하되, 가족이라도 자산 상세는 기본 비공개로 두고 동의된 범위 안에서만 요약/알림/상담 연결을 제공하는 agent orchestration MVP입니다.

## 바로 읽을 문서

- [대회 웹사이트 확인 결과](./live_site_check.md)
- [가족 금융 Agent 컨셉](./family_finance_agent_concept.md)
- [Agent 오케스트레이션/장기기억 설계](./agent_orchestration_family_wm.md)
- [Agent 프레임워크 구조 검토](./agent_framework_fit_review.md)
- [가족 생애주기별 추가 고려사항](./family_lifecycle_considerations.md)
- [MVP 제출 체크리스트](./mvp_submission_checklist.md)
- [HuggingFace Persona 데이터 검토](./huggingface_persona_data_review.md)
- [장기기억/HERMES/persona 데이터 정리](./agent_long_term_memory_and_persona_data.md)
- [구현 가능성 검토](./topic_feasibility_review.md)
- [초기 논문 조사 요약](./JB_FinAI_agent_research_summary.md)
- [BibTeX 참고문헌](./references.bib)
- [PDF 원문 폴더](./pdfs/)

## 핵심 결론

이 프로젝트는 웹 구현이 아니라 Agent 구현입니다. 화면은 시연을 위한 얇은 껍데기만 두고, 점수는 아래 구조에서 나와야 합니다.

```text
FamilyOrchestrator
 -> LifeStageRouter
 -> MemoryRouter
 -> FamilyWMInsightAgent
 -> ParentSafetyAgent
 -> ConsentPrivacyGate
 -> HealthInsuranceRiskAgent
 -> ManagerWMImpactAgent
 -> EstateTaxReadinessAgent
 -> ChildFinanceCoachAgent
 -> ReflectionAgent
```

가장 중요한 차별점은 **가족 단위 통합**이 아니라 **가족이라도 숨겨야 하는 자산 정보를 Agent가 먼저 보호하는 구조**입니다.

## 우선 참고할 자료

| 우선순위 | 자료 | 쓰임 |
| ---: | --- | --- |
| 1 | Hermes Agent docs | persistent memory, skills, long-running agent 구현 참고 |
| 2 | MemGPT | 장기기억 계층화 |
| 3 | Generative Agents | memory stream, reflection, planning |
| 4 | CoALA | agent memory/action/decision 구조 |
| 5 | ReAct | reasoning-action trace |
| 6 | Plan-and-Solve | 작업 분해 및 실행 계획 |
| 7 | Reflexion | 피드백 기반 memory 개선 |
| 8 | Multiagent Debate | 민감한 알림 전 위험/프라이버시 충돌 검토 |
| 9 | NIST AI RMF / GenAI Profile / Privacy Framework | 금융 AI 위험관리, 개인정보 최소화 |
| 10 | BIS WP 1194 | 금융권 AI 리스크와 기회 |

## 2-3일 MVP 범위

반드시 구현:

- 가족 4명 가상 데이터
- 구성원별 공개 범위/동의 설정
- 부모 피싱/이상거래 감지
- 관리자에게 마스킹된 alert 생성
- 성인 자녀 상세 데이터 접근 차단
- 10대 자녀 소비 코칭
- agent trace 출력
- reflection memory 저장

과감히 제외:

- 실제 금융 API 연동
- 실제 알림 발송
- 대규모 vector DB
- AutoGen/MetaGPT 전체 프레임워크
- 복잡한 웹 백엔드

## 추천 코드 구조

```text
jb-finai-family-care-agent-be/
  src/
    app/
    api/
    agents/
    tools/
    core/
  data/
  runtime/
```

루트에는 대회 원본 `data/`와 조사 문서 `paper/`만 두고, 백엔드 코드는 `jb-finai-family-care-agent-be/` 안에서 관리합니다.
