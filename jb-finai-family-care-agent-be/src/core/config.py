import os
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
RUNTIME_DIR = ROOT_DIR / "runtime"

DEMO_DATA_PATH = DATA_DIR / "demo_data.json"
RUNTIME_MEMORY_PATH = RUNTIME_DIR / "memory_runtime.json"
PERSONA_SEED_PATH = DATA_DIR / "personas" / "nvidia_persona_family_balanced_seeds.json"

GEMMA_BASE_URL = os.getenv("GEMMA_BASE_URL", "http://113.198.66.78:13127/v1")
GEMMA_MODEL = os.getenv("GEMMA_MODEL", "google/gemma-4-E2B-it")
