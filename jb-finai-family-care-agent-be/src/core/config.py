import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
RUNTIME_DIR = ROOT_DIR / "runtime"


def _load_env_file(path):
    """의존성 없이 .env를 읽는다. 이미 설정된 환경변수는 덮어쓰지 않는다."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_env_file(ROOT_DIR / ".env")
_load_env_file(ROOT_DIR.parent / ".env")

DEMO_DATA_PATH = DATA_DIR / "demo_data.json"
RUNTIME_MEMORY_PATH = RUNTIME_DIR / "memory_runtime.json"
PLAYBOOK_PATH = RUNTIME_DIR / "playbooks.json"
KNOWLEDGE_DIR = RUNTIME_DIR / "knowledge"  # Hermes식 MEMORY.md / skills/<name>/SKILL.md
PERSONA_SEED_PATH = DATA_DIR / "personas" / "nvidia_persona_family_balanced_seeds.json"

# LLM 연결 설정 (모델 중립). OpenAI 호환 chat/completions 서버면 무엇이든 교체 가능:
#   Gemma(현재 대회 기본) -> DeepSeek, GPT, Qwen 등은 .env의 LLM_* 값만 바꾸면 된다.
# 과거 GEMMA_* 환경변수도 fallback으로 계속 인식한다.
LLM_BASE_URL = os.getenv("LLM_BASE_URL") or os.getenv("GEMMA_BASE_URL", "http://113.198.66.78:13127/v1")
LLM_MODEL = os.getenv("LLM_MODEL") or os.getenv("GEMMA_MODEL", "google/gemma-4-E2B-it")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")  # 비어 있으면 Authorization 헤더 생략 (현재 Gemma 서버는 키 불필요)
