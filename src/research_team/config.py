import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIBRARY = Path(os.getenv("LIBRARY_DIR") or ROOT / "data" / "library")  # any folder of Markdown files
MODELS = Path(os.getenv("MODELS_DIR", ROOT / "models"))

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen3.5:4b")
LLM_TIMEOUT = 300  # seconds
AT_ONCE = int(os.getenv("AT_ONCE", "2"))  # how many researchers may work at the same time

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
TOP_K = 5  # documents that one search returns
MAX_TASKS = 6  # researchers per question
MAX_SEARCHES = 2  # searches per researcher
MAX_ROUNDS = 2  # the lead may send the team out once more
