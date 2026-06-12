# Playbook Memory 설계 — 반복 이상거래 패턴 학습의 구조적·학술적 근거

## 1. 무엇을 만들었나

`PlaybookDistillAgent`는 실행 중 처리한 이상거래/공격 이벤트를 **비식별 패턴 단위**로
`runtime/playbooks.json`에 누적 저장한다. 같은 패턴이 재발하면 두 가지 방식으로 재사용된다.

1. **탐지 가중치**: `fraud_score` 결과에 결정적(deterministic) 부스트를 더한다.
   관찰 횟수당 +0.05, 상한 +0.15. tool의 검증 가능성을 해치지 않도록 LLM이 아닌 코드가 더한다.
2. **Planner 사전지식**: `LLMPlannerAgent` 컨텍스트에 `known_playbooks`(상위 3개 패턴 요약)를
   주입해, 유사 질의에서 더 빠르고 일관된 실행 계획을 세우게 한다.

패턴 서명 예: `transfer|new_recipient|sms_link_origin|high_amount|mobile`

## 2. 금융 도메인 커스터마이징 (Hermes skill과의 차이)

Hermes의 skill distillation은 "해결한 과업의 절차"를 원문 그대로 저장한다. 금융 도메인에
그대로 적용하면 절차 안에 금액·수취인·계좌가 섞이는 문제가 있다. 우리는 다음 규칙으로 변형했다.

- 저장 단위는 절차 원문이 아니라 **비식별 특징 조합 + 권고 행동**이다.
- 금액은 밴드(high/mid/low), 수취인·메모 원문은 저장 금지. 테스트로 강제한다
  (`test_stored_playbook_has_no_sensitive_fields`).
- 패턴은 비식별이므로 `scope=family_shared`로 두어 가족 보호에 활용하되,
  개인 식별 가능한 기억은 기존 `MemorySecurityGate` 경로에 남긴다.

## 3. 학술적 근거

이 설계는 LLM agent 메모리 연구의 검증된 패턴들을 금융 케어에 맞게 조합한 것이다.

| 구성 요소 | 근거 연구 | 차용한 아이디어 |
| --- | --- | --- |
| 플레이북 라이브러리 | Voyager (Wang et al., 2023) | 검증된 해결 절차를 재사용 가능한 skill library로 누적 |
| 실행 후 경험 증류 | Reflexion (Shinn et al., 2023) | 에피소드 결과를 언어적 기억으로 남겨 다음 에피소드 개선 |
| 인사이트 추출 | ExpeL (Zhao et al., 2024) | 파인튜닝 없이 경험에서 규칙/인사이트를 뽑아 프롬프트로 재주입 |
| 기억 중요도·반추 | Generative Agents (Park et al., 2023) | memory stream + reflection 구조 (기존 ReflectionAgent) |
| 계층적 메모리 관리 | MemGPT (Packer et al., 2023) | 컨텍스트 안/밖 기억 분리 — 우리는 응답 노출/분석용 분리로 변형 |
| 사례 저장→검색→재적용 | 사례기반추론 CBR (Aamodt & Plaza, 1994) | 유사 사례 검색으로 신규 사례 대응. 이상거래 탐지에서 오래 검증된 접근 |

이상거래 탐지 관점에서도, 규칙 기반 점수에 과거 관찰 빈도를 가중하는 방식은
전통적 fraud detection의 빈도 기반 피처(velocity/recurrence feature)와 같은 계열로,
LLM 판단과 분리된 결정적 코드로 두는 것이 감사 가능성(auditability) 측면에서 안전하다.

## 4. 구조적 타당성 점검

- **결정성 보존**: 점수 가중은 코드, 해석은 LLM. "Tool/Gate 검증" 원칙 유지.
- **프라이버시**: 저장물에 원문 민감정보 없음을 단위테스트로 강제.
- **실패 안전**: 플레이북 파일이 없거나 비어도 기존 동작과 동일 (boost=0, 주입 빈 배열).
- **확장성**: 서명 특징을 늘리면(예: 시간대, 수취 국가) 더 세밀한 패턴 학습 가능.
- **한계**: 패턴 서명이 단순 조합이라 신종 수법의 변형(서명 불일치)은 부스트를 못 받는다.
  다음 단계로 LLM 기반 유사도 매칭(서명 임베딩 또는 LLM 판정)을 붙일 수 있다.

## 5. references.bib에 추가할 항목

Wang et al. 2023 (Voyager), Shinn et al. 2023 (Reflexion), Zhao et al. 2024 (ExpeL),
Park et al. 2023 (Generative Agents), Packer et al. 2023 (MemGPT), Aamodt & Plaza 1994 (CBR).
