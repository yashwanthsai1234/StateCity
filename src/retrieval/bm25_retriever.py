"""Sparse retrieval using BM25 over municipal code sections."""

import re
import logging
from typing import List, Tuple

from rank_bm25 import BM25Okapi

from src.parsers.models import MunicipalSection

logger = logging.getLogger(__name__)


def _tokenize(text: str) -> List[str]:
    """Simple whitespace + punctuation tokenizer."""
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    tokens = text.split()
    return [t for t in tokens if len(t) > 1]


class BM25Retriever:
    """BM25-based sparse retrieval over municipal code sections."""

    def __init__(self, sections: List[MunicipalSection]):
        self.sections = sections
        self.section_ids = [s.id for s in sections]

        # Tokenize all section content
        corpus = [_tokenize(s.content) for s in sections]
        self.bm25 = BM25Okapi(corpus)

        logger.info(f"BM25 index built with {len(sections)} documents")

    def query(self, text: str, top_n: int = 50) -> List[Tuple[str, float]]:
        """
        Query the BM25 index.

        Args:
            text: Query text (e.g., a bill provision)
            top_n: Number of results to return

        Returns:
            List of (section_id, score) tuples, sorted by score descending
        """
        tokens = _tokenize(text)
        scores = self.bm25.get_scores(tokens)

        # Pair with section IDs and sort
        scored = list(zip(self.section_ids, scores))
        scored.sort(key=lambda x: x[1], reverse=True)

        return scored[:top_n]
