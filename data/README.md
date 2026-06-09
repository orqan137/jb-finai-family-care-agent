# Data Folder

이 폴더는 대회 원본 자료, HuggingFace 수집 데이터, 백엔드 가공용 데이터를 구분해서 보관합니다.

## 구조

```text
data/
  competition/
    downloads/      # 대회에서 받은 양식/PDF
    web_snapshot/   # 대회 웹사이트 로컬 스냅샷
  huggingface/
    manifest.json
    metadata/
      hf_dataset_candidates.json
    personas/
      nvidia_nemotron_personas_korea/
        raw/
          nemotron_personas_korea_sampled_rows.json
        processed/
          family_lifecycle_persona_seeds.json
        legacy/
          이전 소량 샘플
      korean_persona_chat/
        raw/
          korean_persona_chat_samples.json
    finance/
      raw/
        korean_finance_samples.json
  processed/
    family_agent/
```

## Nemotron Persona 수집 결과

수집 대상:

```text
nvidia/Nemotron-Personas-Korea
```

수집 방식:

- `.env`의 `HF_TOKEN` 사용
- HuggingFace datasets-server rows API 호출
- 여러 offset에서 100개씩 샘플링
- 총 3,200명 unique 확보
- 생애주기별 seed 170명 생성

최종 seed:

```text
teen: 20
young_adult: 50
middle_age_manager: 50
elder_parent: 50
```

백엔드 동기화 위치:

```text
jb-hack-be/data/personas/nvidia_persona_family_balanced_seeds.json
```

## 주의

Nemotron persona는 인물 배경 데이터입니다. 자산, 거래, 보험, 건강 이벤트는 포함하지 않으므로 대회 데모에서는 별도 합성 금융 이벤트를 사용합니다.

persona-chat/finance 후보 데이터셋은 메타데이터를 저장했습니다. 재시도 결과 `NLPBada` 계열 persona-chat 2종과 `nmixx-fin/opensource_korean_finance_datasets`는 소량 샘플을 저장했고, 일부 데이터셋은 dataset-server config/서버 오류로 샘플 수집에 실패했습니다. 필요하면 `scripts/fetch_huggingface_data.py`를 나중에 재실행해 보강합니다.
