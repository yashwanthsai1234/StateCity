"""Normalize concept nodes to reduce duplication in the knowledge graph."""

import logging
import re
from typing import Dict, List, Tuple

from config.relations import CONCEPT_SYNONYMS

logger = logging.getLogger(__name__)

Triple = Tuple[str, str, str]

# Pre-compiled regex patterns for normalization
_RE_NON_ALNUM = re.compile(r'[^a-z0-9\s_:]')
_RE_WHITESPACE = re.compile(r'\s+')
_RE_MULTI_UNDERSCORE = re.compile(r'_+')


def _to_snake_case(text: str) -> str:
    """Convert arbitrary text to a normalized snake_case concept key."""
    text = text.lower().strip()
    text = _RE_NON_ALNUM.sub('', text)
    text = _RE_WHITESPACE.sub('_', text)
    text = _RE_MULTI_UNDERSCORE.sub('_', text)
    return text.strip('_')


def _apply_synonyms(concept: str, synonym_map: Dict[str, str] = None) -> str:
    """Map concept to its canonical form using synonym list."""
    if synonym_map is None:
        synonym_map = CONCEPT_SYNONYMS
    return synonym_map.get(concept, concept)


def normalize_concept(concept: str) -> str:
    """
    Normalize a single concept string.

    Steps:
    1. Convert to snake_case
    2. Apply domain synonym mapping
    """
    normalized = _to_snake_case(concept)
    canonical = _apply_synonyms(normalized)
    return canonical


def normalize_triples(triples: List[Triple]) -> List[Triple]:
    """
    Normalize all object (concept) values in a list of triples.

    Subject is kept as-is (it's a source ID like SB543_SEC3).
    Relation is kept as-is (already constrained).
    Object is normalized via concept normalization.
    """
    normalized = []
    for subj, rel, obj in triples:
        norm_obj = normalize_concept(obj)
        normalized.append((subj, rel, norm_obj))
    return normalized


def merge_near_duplicates(
    concepts: List[str], threshold: int = 3
) -> Dict[str, str]:
    """
    Merge near-duplicate concepts using edit distance.

    Returns a mapping from duplicate → canonical (shortest string wins).
    Only merges concepts within `threshold` Levenshtein distance.
    """
    try:
        from Levenshtein import distance as lev_distance
    except ImportError:
        logger.warning(
            "Levenshtein not installed — skipping near-duplicate merging. "
            "Install with: pip install Levenshtein"
        )
        return {c: c for c in concepts}

    # Sort by length — shorter is more likely the canonical form
    sorted_concepts = sorted(set(concepts), key=len)
    merge_map: Dict[str, str] = {}

    for i, c1 in enumerate(sorted_concepts):
        if c1 in merge_map:
            continue
        merge_map[c1] = c1
        for c2 in sorted_concepts[i + 1:]:
            if c2 in merge_map:
                continue
            if lev_distance(c1, c2) <= threshold:
                merge_map[c2] = c1

    return merge_map
