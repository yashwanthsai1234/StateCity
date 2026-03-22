"""Run spaCy + regex triple extraction on the same inputs as the LLM pipeline."""

import json
import logging
import sys
import time
from collections import Counter
from pathlib import Path

# Add project root to path so we can import src.* and config.*
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import BILL_PATH, MUNICIPAL_CODE_PATH, OPERATIVE_TYPES
from src.parsers import parse_bill, parse_municipal_code
from src.knowledge_graph import prefilter_sections, normalize_triples
from experimentation.spacy_extractor import extract_batch

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("spacy_extraction")

OUTPUT_DIR = Path(__file__).resolve().parent / "output"


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # ── Stage 1: Parse inputs ────────────────────────────────────────────
    logger.info("Parsing inputs...")
    sections = parse_municipal_code(MUNICIPAL_CODE_PATH)
    provisions = parse_bill(BILL_PATH)
    operative = [p for p in provisions if p.type in OPERATIVE_TYPES]
    logger.info(
        f"  {len(sections)} municipal sections, "
        f"{len(provisions)} bill provisions ({len(operative)} operative)"
    )

    # ── Stage 2: Pre-filter (same as LLM pipeline) ──────────────────────
    relevant_sections = prefilter_sections(sections)
    logger.info(f"  Pre-filtered to {len(relevant_sections)} relevant sections")

    # ── Stage 3: Extract bill triples ────────────────────────────────────
    logger.info("Extracting bill triples (spaCy + regex)...")
    t0 = time.time()

    bill_texts = [{"text": p.text, "source_id": p.id} for p in operative]
    bill_results = extract_batch(bill_texts)
    bill_triples = []
    for r in bill_results:
        bill_triples.extend(r["triples"])

    bill_time = time.time() - t0
    logger.info(f"  Bill triples: {len(bill_triples)} ({bill_time:.2f}s)")

    # ── Stage 4: Extract code triples ────────────────────────────────────
    logger.info("Extracting code triples (spaCy + regex)...")
    t0 = time.time()

    code_texts = [{"text": s.content, "source_id": s.id} for s in relevant_sections]
    code_results = extract_batch(code_texts)
    code_triples = []
    for r in code_results:
        code_triples.extend(r["triples"])

    code_time = time.time() - t0
    logger.info(f"  Code triples: {len(code_triples)} ({code_time:.2f}s)")

    # ── Stage 5: Normalize ───────────────────────────────────────────────
    bill_triples = normalize_triples(bill_triples)
    code_triples = normalize_triples(code_triples)

    # ── Stage 6: Save ────────────────────────────────────────────────────
    bill_out = OUTPUT_DIR / "bill_triples_spacy.json"
    code_out = OUTPUT_DIR / "code_triples_spacy.json"

    with open(bill_out, "w") as f:
        json.dump([list(t) for t in bill_triples], f, indent=2)
    with open(code_out, "w") as f:
        json.dump([list(t) for t in code_triples], f, indent=2)

    logger.info(f"  Saved: {bill_out}")
    logger.info(f"  Saved: {code_out}")

    # ── Summary ──────────────────────────────────────────────────────────
    all_triples = bill_triples + code_triples
    rel_counts = Counter(t[1] for t in all_triples)

    print("\n" + "=" * 60)
    print("spaCy + Regex Extraction Summary")
    print("=" * 60)
    print(f"  Bill triples:  {len(bill_triples):>6}")
    print(f"  Code triples:  {len(code_triples):>6}")
    print(f"  Total:         {len(all_triples):>6}")
    print(f"  Time (bill):   {bill_time:>6.2f}s")
    print(f"  Time (code):   {code_time:>6.2f}s")
    print(f"\n  Relation distribution:")
    for rel in sorted(rel_counts, key=rel_counts.get, reverse=True):
        print(f"    {rel:<20} {rel_counts[rel]:>5}")
    print("=" * 60)


if __name__ == "__main__":
    main()
