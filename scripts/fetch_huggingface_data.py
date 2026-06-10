import json
import random
import time
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "huggingface"
NEMOTRON_DIR = DATA_DIR / "personas" / "nvidia_nemotron_personas_korea"
METADATA_DIR = DATA_DIR / "metadata"
FINANCE_DIR = DATA_DIR / "finance" / "raw"
CHAT_DIR = DATA_DIR / "personas" / "korean_persona_chat" / "raw"
BACKEND_PERSONA_DIR = ROOT / "jb-finai-family-care-agent-be" / "data" / "personas"

NEMOTRON_DATASET = "nvidia/Nemotron-Personas-Korea"
PERSONA_CHAT_DATASETS = [
    "NLPBada/korean-persona-chat-dataset",
    "NLPBada/korean-persona-chat-dataset-v2",
    "ANTEGRAL/korean-persona-chat-v1",
    "GYPCC2/korean-tutoring-persona-dataset",
]
FINANCE_DATASETS = [
    "nmixx-fin/opensource_korean_finance_datasets",
    "KFTC-MLP/finance_korean_QA_w_rp_text",
]


def load_hf_token():
    env_path = ROOT / ".env"
    if not env_path.exists():
        return None
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip() == "HF_TOKEN":
            return value.strip().strip('"').strip("'")
    return None


def request_json(url, token=None, timeout=40):
    headers = {"User-Agent": "jb-finai-mvp/0.2"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def dataset_meta(dataset_id, token):
    url = "https://huggingface.co/api/datasets/" + dataset_id
    return request_json(url, token=token)


def dataset_rows(dataset_id, offset=0, length=20, token=None):
    url = "https://datasets-server.huggingface.co/rows?" + urllib.parse.urlencode(
        {
            "dataset": dataset_id,
            "config": "default",
            "split": "train",
            "offset": offset,
            "length": length,
        }
    )
    payload = request_json(url, token=token)
    return [item["row"] for item in payload.get("rows", [])]


def life_stage(age):
    age = int(age or 0)
    if age < 20:
        return "teen"
    if age < 35:
        return "young_adult"
    if age < 60:
        return "middle_age_manager"
    return "elder_parent"


def compact_persona(row):
    return {
        "uuid": row.get("uuid"),
        "life_stage": life_stage(row.get("age")),
        "age": row.get("age"),
        "sex": row.get("sex"),
        "province": row.get("province"),
        "district": row.get("district"),
        "occupation": row.get("occupation"),
        "family_type": row.get("family_type"),
        "housing_type": row.get("housing_type"),
        "education_level": row.get("education_level"),
        "family_persona": row.get("family_persona"),
        "persona": row.get("persona"),
    }


def fetch_nemotron(token):
    random.seed(20260609)
    offsets = sorted(set([0, 1000, 5000, 10000, 25000, 50000, 100000, 250000, 500000, 750000, 900000]))
    offsets.extend(random.sample(range(0, 999000), 36))
    offsets = sorted(set(offsets))

    all_rows = []
    errors = []
    for offset in offsets:
        try:
            rows = dataset_rows(NEMOTRON_DATASET, offset=offset, length=100, token=token)
            all_rows.extend(rows)
            print(f"nemotron offset={offset} rows={len(rows)}")
            time.sleep(0.35)
        except Exception as exc:
            errors.append({"offset": offset, "error": str(exc)})
            print(f"nemotron error offset={offset}: {exc}")
            time.sleep(1.5)

    seen = set()
    unique = []
    for row in all_rows:
        uid = row.get("uuid")
        if uid in seen:
            continue
        seen.add(uid)
        unique.append(row)

    buckets = {"teen": [], "young_adult": [], "middle_age_manager": [], "elder_parent": []}
    for row in unique:
        buckets[life_stage(row.get("age"))].append(row)

    limits = {"teen": 20, "young_adult": 50, "middle_age_manager": 50, "elder_parent": 50}
    selected = []
    for key, limit in limits.items():
        selected.extend(buckets[key][:limit])

    raw_payload = {
        "source": NEMOTRON_DATASET,
        "source_url": "https://huggingface.co/datasets/nvidia/Nemotron-Personas-Korea",
        "method": "datasets-server rows API with HF_TOKEN authorization header",
        "offsets": offsets,
        "fetched_unique_count": len(unique),
        "bucket_counts_all_sampled": {k: len(v) for k, v in buckets.items()},
        "selected_count": len(selected),
        "errors": errors,
        "rows": selected,
    }
    seed_rows = [compact_persona(row) for row in selected]
    seed_payload = {
        "source": NEMOTRON_DATASET,
        "note": "Life-stage persona seeds. Financial accounts, transactions, insurance and health events are synthetic demo data.",
        "bucket_counts": {k: len([row for row in seed_rows if row["life_stage"] == k]) for k in buckets},
        "seeds": seed_rows,
    }

    raw_path = NEMOTRON_DIR / "raw" / "nemotron_personas_korea_sampled_rows.json"
    seed_path = NEMOTRON_DIR / "processed" / "family_lifecycle_persona_seeds.json"
    write_json(raw_path, raw_payload)
    write_json(seed_path, seed_payload)

    BACKEND_PERSONA_DIR.mkdir(parents=True, exist_ok=True)
    write_json(BACKEND_PERSONA_DIR / "nvidia_persona_family_balanced_seeds.json", seed_payload)

    return {
        "raw_path": str(raw_path.relative_to(ROOT)),
        "seed_path": str(seed_path.relative_to(ROOT)),
        "backend_seed_path": str((BACKEND_PERSONA_DIR / "nvidia_persona_family_balanced_seeds.json").relative_to(ROOT)),
        "fetched_unique_count": len(unique),
        "bucket_counts_all_sampled": raw_payload["bucket_counts_all_sampled"],
        "bucket_counts_selected": seed_payload["bucket_counts"],
        "errors": errors,
    }


def fetch_candidate_metadata(token):
    datasets = [NEMOTRON_DATASET] + PERSONA_CHAT_DATASETS + FINANCE_DATASETS
    summaries = []
    for dataset_id in datasets:
        try:
            meta = dataset_meta(dataset_id, token)
            card = meta.get("cardData") or {}
            info = card.get("dataset_info") if isinstance(card, dict) else None
            summaries.append(
                {
                    "id": dataset_id,
                    "downloads": meta.get("downloads"),
                    "likes": meta.get("likes"),
                    "license": card.get("license") if isinstance(card, dict) else None,
                    "tags": meta.get("tags", [])[:20],
                    "features": [item.get("name") for item in info.get("features", [])] if isinstance(info, dict) else [],
                    "splits": info.get("splits") if isinstance(info, dict) else [],
                    "siblings": [item.get("rfilename") for item in meta.get("siblings", [])[:12]],
                }
            )
        except Exception as exc:
            summaries.append({"id": dataset_id, "error": str(exc)})
    path = METADATA_DIR / "hf_dataset_candidates.json"
    write_json(path, {"datasets": summaries})
    return str(path.relative_to(ROOT))


def fetch_small_samples(token):
    persona_samples = {}
    for dataset_id in PERSONA_CHAT_DATASETS:
        try:
            persona_samples[dataset_id] = dataset_rows(dataset_id, offset=0, length=10, token=token)
            time.sleep(0.35)
        except Exception as exc:
            persona_samples[dataset_id] = {"error": str(exc)}

    finance_samples = {}
    for dataset_id in FINANCE_DATASETS:
        try:
            finance_samples[dataset_id] = dataset_rows(dataset_id, offset=0, length=10, token=token)
            time.sleep(0.35)
        except Exception as exc:
            finance_samples[dataset_id] = {"error": str(exc)}

    persona_path = CHAT_DIR / "korean_persona_chat_samples.json"
    finance_path = FINANCE_DIR / "korean_finance_samples.json"
    write_json(persona_path, {"samples": persona_samples})
    write_json(finance_path, {"samples": finance_samples})
    return str(persona_path.relative_to(ROOT)), str(finance_path.relative_to(ROOT))


def main():
    token = load_hf_token()
    if not token:
        raise SystemExit("HF_TOKEN not found in .env")

    metadata_path = fetch_candidate_metadata(token)
    nemotron_summary = fetch_nemotron(token)
    persona_path, finance_path = fetch_small_samples(token)

    manifest = {
        "hf_token_used": True,
        "metadata_path": metadata_path,
        "nemotron": nemotron_summary,
        "persona_chat_samples_path": persona_path,
        "finance_samples_path": finance_path,
    }
    write_json(DATA_DIR / "manifest.json", manifest)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
