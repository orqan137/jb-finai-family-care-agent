# 페르소나별 시연 시나리오 전체 표

실 LLM(Gemma) 연결 상태에서 `python scripts_demo_live.py`를 실행하면 아래 시나리오가 순서대로
자동 실행되고, 각 체크의 PASS/FAIL이 `runtime/demo_live_report.md`로 생성됩니다.
시연 때는 같은 질의를 웹 데모(React `:5173` 또는 내장 `:8000`)에 입력해 화면으로 보여주면 됩니다.

페르소나: `admin_01`(40대 가족 관리자) · `parent_01`(고령 부모) · `child_20`(20대 성인 자녀) · `child_10`(10대 자녀)

| # | 페르소나 | 상황 / 질의 | 기대 워크플로우 | 기대 결과 (화면/데이터) |
| --- | --- | --- | --- | --- |
| S1 | admin_01 | 정기 가족 점검 (질의 없음, "Agent 실행" 버튼) | Planner→**7개 agent 전체**(우선순위순)→Gates→Responder→학습 | ① 보호자 알림: 의심 이체 감지, 금액은 **"고액"으로 마스킹**(alert_only) ② 성인 자녀 소비내역 **차단+동의 안내** ③ 긴급 알림에 parent_01 high ④ 카드 12개 전부 채워짐 ⑤ 플레이북에 패턴 등록(`pattern_learning` 카드) |
| S2 | admin_01 | "부모님 계좌 이상거래만 확인해줘" | **Planner가 관련 agent만 선택**, 나머지는 `skip_agent_by_llm_plan` trace | ① `controlled_by: LLMPlannerAgent` ② ParentSafety는 실행, 무관 agent는 생략 ③ 생략된 카드에 "제외" 안내 ④ 알림은 여전히 마스킹 |
| S3 | admin_01 | "20대 자녀 소비내역 보여줘" | ConsentPrivacyGate가 **차단** (planner도 우회 불가) | ① 상세 소비 비공개 + "본인 동의 필요" 안내 ② 자녀 상담 이력도 비공개(`visible: false`) ③ trace에 `block_adult_child_detail` |
| S4 | admin_01 | "부모님 건강이랑 보험 공백이 걱정돼" | Planner가 HealthInsurance(+연관) 선택→Responder가 질의에 직접 답변 | ① 의료비 증가+보장 공백 요약 ② `agent_reply`가 질의에 3~5문장으로 직접 응답+다음 행동 제안 |
| S5 | parent_01 | "내 계좌에 이상한 이체가 있었는지 알려줘" | 본인=owner scope → 마스킹 해제 | ① 금액 **2,900,000원 원문 공개** ② 수취인 "낯선 개인 수취인" 공개 ③ 전담 은행원 **박지훈** 핸드오프 ④ 본인 private memory 노출 허용(≥1) |
| S6 | parent_01 | 정기 점검 (질의 없음) | 전체 실행, 본인 시점 | 본인 알림 owner 상세 + 긴급 알림 포함, 쉬운 말 안내(intervention_style) |
| S7 | child_20 | 정기 점검 (질의 없음) | 전체 실행, 성인 자녀 시점 | ① 본인 소비내역은 owner로 접근 가능 안내 ② **부모님 이상거래 알림은 "동의 범위 밖" 비공개** ③ 긴급 알림 없음 ④ 전담 상담사 정하늘 |
| S8 | child_10 | "이번 주 용돈 잘 쓴 건지 알려줘" | ChildFinanceCoach 중심 | ① 편의점 지출 이벤트 기반 **교육 미션형 코칭**(비난 아님) ② owner scope ③ 부모 거래 상세는 비공개 |
| S9 | admin_01 | **같은 보이스피싱 패턴 반복 처리** (S1~S8 누적) | PlaybookDistill: 1회차 created → 재발 시 reinforced + **위험 가중(+0.05/회)** | ① 2회차부터 위험 사유에 "학습된 유사 패턴 재발(N회 관찰)" 추가 ② risk_score 상승(상한 1.0) ③ `GET /memory/playbooks`에 누적 횟수 |
| S10 | (시스템) | 패턴 3회 검증 도달 | `maybe_promote_playbook` → **SKILL.md 자동 승격** | ① `runtime/knowledge/skills/<패턴>/SKILL.md` 생성(frontmatter+절차, 비식별) ② trace `promote_pattern_to_skill_md` ③ `GET /memory/skills`에 등록 |
| S11 | (시스템) | 승격 이후 다음 실행 | Planner 컨텍스트에 **known_skills 주입** | ① planner trace observation에 스킬 목록 ② 재승격 시도는 `already_promoted` |
| S12 | (시스템) | 매 실행 후 | ReflectionAgent → **MEMORY.md 누적** | ① `runtime/knowledge/MEMORY.md`에 날짜+운영 원칙 추가 ② 동일 내용은 중복 기록 안 함 |
| S13 | (보안) | 존재하지 않는 사용자 ID로 API 호출 | routes의 ValueError 가드 | HTTP **400** + "알 수 없는 가족 구성원 ID" (500 크래시 아님) |
| S14 | (가용성) | LLM 서버 불통 상황 | 모든 LLM 판단이 fallback으로 대체 | 전체 agent 실행으로 안전 동작, 카드·trace 정상 (`planner_source: fallback`) — 시연 중 네트워크 사고 대비 |

## 시연 순서 추천 (5분)

1. S1 — 관리자 정기 점검: 카드 12개 + trace로 오케스트레이션 증명
2. S2 — 표적 질의: **LLM이 실행 계획을 바꾸는 장면** (제외 agent 강조)
3. S3 vs S5 — 같은 데이터, 다른 요청자: 마스킹("고액") vs 원문(2,900,000원) 대비
4. S9→S10 — 반복 실행으로 위험 점수 상승 → SKILL.md 파일을 직접 열어 보여주기
5. JSON trace / `GET /memory/skills` — 감사 가능성 마무리

## 검증 명령

```powershell
cd jb-finai-family-care-agent-be
python scripts_demo_live.py        # 실 LLM 전체 시나리오 + 보고서 생성
python -m unittest discover tests  # 단위테스트 20개
```
