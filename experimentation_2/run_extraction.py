"""Run hybrid (spaCy-first + LLM-gap-fill) triple extraction."""

import json
import logging
import sys
import time
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import BILL_PATH, MUNICIPAL_CODE_PATH, OPERATIVE_TYPES, RATE_LIMIT_RPM
from src.parsers import parse_bill, parse_municipal_code
from src.knowledge_graph import prefilter_sections, normalize_triples
from experimentation_2.hybrid_extractor import HybridExtractor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("hybrid_extraction")

OUTPUT_DIR = Path(__file__).resolve().parent / "output"


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # ── Parse inputs ─────────────────────────────────────────────────────
    logger.info("Parsing inputs...")
    sections = parse_municipal_code(MUNICIPAL_CODE_PATH)
    provisions = parse_bill(BILL_PATH)
    operative = [p for p in provisions if p.type in OPERATIVE_TYPES]
    logger.info(
        f"  {len(sections)} municipal sections, "
        f"{len(provisions)} bill provisions ({len(operative)} operative)"
    )

    # ── Pre-filter (same as main pipeline) ───────────────────────────────
    relevant_sections = prefilter_sections(sections)
    logger.info(f"  Pre-filtered to {len(relevant_sections)} relevant sections")

    extractor = HybridExtractor()

    # ── Extract bill triples ─────────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("BILL TRIPLES (hybrid)")
    bill_texts = [{"text": p.text, "source_id": p.id} for p in operative]
    bill_result = extractor.extract_batch(bill_texts, rate_limit_rpm=RATE_LIMIT_RPM)

    bill_triples = bill_result["triples"]
    bill_stats = bill_result["stats"]

    # ── Extract code triples ─────────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("CODE TRIPLES (hybrid)")
    code_texts = [{"text": s.content, "source_id": s.id} for s in relevant_sections]
    code_result = extractor.extract_batch(code_texts, rate_limit_rpm=RATE_LIMIT_RPM)

    code_triples = code_result["triples"]
    code_stats = code_result["stats"]

    # ── Normalize ────────────────────────────────────────────────────────
    bill_triples = normalize_triples(bill_triples)
    code_triples = normalize_triples(code_triples)

    # ── Save triples ─────────────────────────────────────────────────────
    bill_out = OUTPUT_DIR / "bill_triples_hybrid.json"
    code_out = OUTPUT_DIR / "code_triples_hybrid.json"

    with open(bill_out, "w") as f:
        json.dump([list(t) for t in bill_triples], f, indent=2)
    with open(code_out, "w") as f:
        json.dump([list(t) for t in code_triples], f, indent=2)

    # ── Save stats ───────────────────────────────────────────────────────
    stats = {
        "bill": bill_stats,
        "code": code_stats,
        "combined": {
            "total_sections": bill_stats["total_sections"] + code_stats["total_sections"],
            "spacy_covered": bill_stats["spacy_covered"] + code_stats["spacy_covered"],
            "llm_needed": bill_stats["llm_needed"] + code_stats["llm_needed"],
            "total_triples": len(bill_triples) + len(code_triples),
            "spacy_triples": bill_stats["spacy_triple_count"] + code_stats["spacy_triple_count"],
            "llm_triples": bill_stats["llm_triple_count"] + code_stats["llm_triple_count"],
        },
    }
    with open(OUTPUT_DIR / "extraction_stats.json", "w") as f:
        json.dump(stats, f, indent=2)

    logger.info(f"  Saved: {bill_out}")
    logger.info(f"  Saved: {code_out}")

    # ── Summary ──────────────────────────────────────────────────────────
    all_triples = bill_triples + code_triples
    rel_counts = Counter(t[1] for t in all_triples)

    print("\n" + "=" * 60)
    print("Hybrid Extraction Summary")
    print("=" * 60)

    print(f"\n  BILL ({bill_stats['total_sections']} sections)")
    print(f"    spaCy covered:   {bill_stats['spacy_covered']}")
    print(f"    LLM needed:      {bill_stats['llm_needed']}")
    print(f"    spaCy triples:   {bill_stats['spacy_triple_count']}")
    print(f"    LLM triples:     {bill_stats['llm_triple_count']}")
    print(f"    Total:           {len(bill_triples)}")
    print(f"    spaCy time:      {bill_stats['spacy_time']:.1f}s")
    print(f"    LLM time:        {bill_stats['llm_time']:.1f}s")

    print(f"\n  CODE ({code_stats['total_sections']} sections)")
    print(f"    spaCy covered:   {code_stats['spacy_covered']}")
    print(f"    LLM needed:      {code_stats['llm_needed']}")
    print(f"    spaCy triples:   {code_stats['spacy_triple_count']}")
    print(f"    LLM triples:     {code_stats['llm_triple_count']}")
    print(f"    Total:           {len(code_triples)}")
    print(f"    spaCy time:      {code_stats['spacy_time']:.1f}s")
    print(f"    LLM time:        {code_stats['llm_time']:.1f}s")
    print(f"    API calls saved: {code_stats['llm_calls_saved_pct']:.1f}%")

    print(f"\n  COMBINED")
    print(f"    Bill triples:    {len(bill_triples):>6}")
    print(f"    Code triples:    {len(code_triples):>6}")
    print(f"    Total:           {len(all_triples):>6}")

    print(f"\n  Relation distribution:")
    for rel in sorted(rel_counts, key=rel_counts.get, reverse=True):
        print(f"    {rel:<20} {rel_counts[rel]:>5}")
    print("=" * 60)


if __name__ == "__main__":
    main()
