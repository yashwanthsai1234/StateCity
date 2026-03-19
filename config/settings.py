"""Pipeline configuration constants."""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Paths ────────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MUNICIPAL_CODE_PATH = DATA_DIR / "municipal_code" / "MountainViewCACodeofOrdinancesEXPORT20260316.xlsx"
BILL_PATH = DATA_DIR / "bills" / "sb543.txt"
OUTPUT_DIR = DATA_DIR / "output"
TRIPLES_DIR = OUTPUT_DIR / "triples"
GRAPH_DIR = OUTPUT_DIR / "graph"
CANDIDATES_DIR = OUTPUT_DIR / "candidates"
REPORT_DIR = OUTPUT_DIR / "report"

# ── API Keys ─────────────────────────────────────────────────────────────────
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# ── Haiku (Triple Extraction + NLI + Report) ─────────────────────────────────
HAIKU_MODEL = "claude-3-5-haiku-20241022"
HAIKU_MAX_TOKENS = 1024
HAIKU_TEMPERATURE = 0.0
HAIKU_WORKERS = 4
RATE_LIMIT_RPM = 50
CHUNK_SIZE = 10
POLL_INTERVAL_SEC = 2

# ── OpenAI (Embeddings only) ─────────────────────────────────────────────────
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIM = 1536

# ── Retrieval ─────────────────────────────────────────────────────────────────
RRF_K = 60
RRF_TOP_N = 50
RERANK_TOP_K = 12
GRAPH_PROXIMITY_BOOST = 0.1

# ── Cross-Encoder ─────────────────────────────────────────────────────────────
CROSS_ENCODER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# ── Classification Labels ─────────────────────────────────────────────────────
CLASSIFICATION_LABELS = [
    "HARD_CONFLICT",
    "SOFT_CONFLICT",
    "AMBIGUOUS",
    "PARTIAL_COMPLIANCE",
    "FULL_COMPLIANCE",
]

# ── Provision Types ───────────────────────────────────────────────────────────
PROVISION_TYPES = ["MANDATE", "PROHIBITION", "PREEMPTION", "DEFINITION", "FINDING"]
OPERATIVE_TYPES = ["MANDATE", "PROHIBITION", "PREEMPTION"]

# ── Domain Tags ───────────────────────────────────────────────────────────────
CHAPTER_DOMAIN_MAP = {
    "36": "zoning",
    "8": "building_code",
    "43": "fees",
    "47": "fees",
    "14": "fire_code",
}

# ── Pre-filter Keywords (for selecting code sections for triple extraction) ──
PREFILTER_KEYWORDS = [
    "accessory dwelling",
    "adu",
    "jadu",
    "junior accessory",
    "setback",
    "parking",
    "sprinkler",
    "impact fee",
    "development fee",
    "permit",
    "ministerial",
    "height",
    "dwelling unit",
    "lot coverage",
    "floor area ratio",
    "rental",
]
