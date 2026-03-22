"""Hybrid triple extraction: spaCy first-pass, LLM fills gaps.

Strategy:
  1. Run spaCy+regex on every section
  2. Sections where spaCy found 0 triples → send to Claude Haiku
  3. Merge results: spaCy triples + LLM triples (no overlap since they cover disjoint sections)

This gives us spaCy's coverage reliability + LLM's semantic precision where regex fails,
while cutting LLM API calls (and cost) proportionally to spaCy's coverage.
"""

import logging
import time
from typing import List, Tuple, Dict

from experimentation.spacy_extractor import extract_triples as spacy_extract
from src.knowledge_graph import TripleExtractor

logger = logging.getLogger(__name__)

Triple = Tuple[str, str, str]

# Use higher max_tokens to avoid the truncation bug that caused 50% bill section drops
HYBRID_MAX_TOKENS = 2048


class HybridExtractor:
    """Two-pass extractor: spaCy first, LLM for sections where spaCy found nothing."""

    def __init__(self, api_key: str = None):
        self._llm = TripleExtractor(api_key=api_key)
        # Override max_tokens to avoid truncation
        self._orig_max_tokens = None

    def extract_batch(
        self,
        texts: List[Dict],
        rate_limit_rpm: int = 50,
    ) -> Dict:
        """
        Extract triples from a batch of texts using the hybrid approach.

        Args:
            texts: List of {"text": str, "source_id": str}
            rate_limit_rpm: Rate limit for LLM API calls

        Returns:
            Dict with keys:
                "triples": List of all (s, r, o) tuples
                "spacy_triples": triples from spaCy pass
                "llm_triples": triples from LLM pass
                "stats": extraction statistics
        """
        total = len(texts)
        spacy_triples = []
        llm_triples = []
        spacy_covered = 0
        llm_needed = []

        # ── Pass 1: spaCy + regex ────────────────────────────────────────
        logger.info(f"  Pass 1: spaCy on {total} sections...")
        t0 = time.time()

        for item in texts:
            triples = spacy_extract(item["text"], item["source_id"])
            if triples:
                spacy_triples.extend(triples)
                spacy_covered += 1
            else:
                llm_needed.append(item)

        spacy_time = time.time() - t0
        logger.info(
            f"    spaCy: {spacy_covered}/{total} sections covered, "
            f"{len(spacy_triples)} triples, {spacy_time:.1f}s"
        )
        logger.info(f"    {len(llm_needed)} sections need LLM")

        # ── Pass 2: LLM on gaps ─────────────────────────────────────────
        if llm_needed:
            logger.info(f"  Pass 2: LLM on {len(llm_needed)} sections...")
            t0 = time.time()

            # Temporarily increase max_tokens
            from config import settings
            orig = settings.HAIKU_MAX_TOKENS
            settings.HAIKU_MAX_TOKENS = HYBRID_MAX_TOKENS

            delay = 60.0 / rate_limit_rpm
            for i, item in enumerate(llm_needed):
                triples = self._llm.extract(item["text"], item["source_id"])
                llm_triples.extend(triples)
                if i < len(llm_needed) - 1:
                    time.sleep(delay)

            # Restore original setting
            settings.HAIKU_MAX_TOKENS = orig

            llm_time = time.time() - t0
            logger.info(
                f"    LLM: {len(llm_triples)} triples from {len(llm_needed)} sections, "
                f"{llm_time:.1f}s"
            )
        else:
            llm_time = 0.0
            logger.info("  Pass 2: skipped (spaCy covered all sections)")

        all_triples = spacy_triples + llm_triples

        return {
            "triples": all_triples,
            "spacy_triples": spacy_triples,
            "llm_triples": llm_triples,
            "stats": {
                "total_sections": total,
                "spacy_covered": spacy_covered,
                "llm_needed": len(llm_needed),
                "spacy_triple_count": len(spacy_triples),
                "llm_triple_count": len(llm_triples),
                "total_triple_count": len(all_triples),
                "spacy_time": round(spacy_time, 2),
                "llm_time": round(llm_time, 2),
                "llm_calls_saved_pct": round(
                    spacy_covered / total * 100, 1
                ) if total > 0 else 0.0,
            },
        }
