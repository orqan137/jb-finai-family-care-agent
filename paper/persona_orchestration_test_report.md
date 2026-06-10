# 페르소나별 Agent Orchestration 테스트 리포트

실행일: 2026-06-09 KST

## 테스트 명령

```powershell
cd jb-finai-family-care-agent-be
& 'C:\Users\castle\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m unittest tests.test_persona_orchestration
```

결과:

```text
Ran 5 tests
OK
```

## 페르소나별 결과 요약

| requester_id | 페르소나 | trace | 부모 이상거래 scope | 부모 거래 금액 표시 | 성인 자녀 소비 scope | 미성년 자녀 코칭 scope |
| --- | --- | ---: | --- | --- | --- | --- |
| `admin_01` | 40대 가족 관리자 | 11 | `alert_only` | `고액` | `private` | `guardian_summary` |
| `parent_01` | 고령 부모 | 11 | `owner` | `2900000` | `private` | `private` |
| `child_20` | 성인 자녀 | 11 | `private` | `고액` | `owner` | `private` |
| `child_10` | 미성년 자녀 | 11 | `private` | `고액` | `private` | `owner` |

## 검증 의미

- 가족 관리자는 고령 부모의 위험 알림을 받을 수 있지만 상세 금액/수취인은 마스킹된다.
- 고령 부모 본인은 자기 거래 상세를 볼 수 있다.
- 성인 자녀 본인은 자기 소비내역에 접근할 수 있지만, 가족 관리자는 상세 소비내역을 볼 수 없다.
- 미성년 자녀는 본인 용돈 코칭을 받을 수 있다.
- 모든 페르소나에서 `plan -> route -> retrieve -> act -> reflect` trace 구조가 유지된다.

## 결론

현재 MVP는 단일 데모 케이스가 아니라 가족 구성원별 권한 차이를 반영한 Agent orchestration으로 동작한다. 이 결과는 기능명세서의 “핵심 기능 명세”와 시연영상의 “프라이버시 기반 가족 금융 관리” 장면에 그대로 사용할 수 있다.
