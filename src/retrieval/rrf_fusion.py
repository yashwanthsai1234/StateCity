"""Reciprocal Rank Fusion to merge multiple ranked lists."""

import logging
from typing import List, Tuple, Dict

from config.settings import RRF_K, RRF_TOP_N

logger = logging.getLogger(__name__)


def reciprocal_rank_fusion(
    ranked_lists: List[List[Tuple[str, float]]],
    k: int = None,
    top_n: int = None,
) -> List[Tuple[str, float]]:
    """
    Fuse multiple ranked lists using Reciprocal Rank Fusion.

    RRF score = sum over all lists of 1 / (k + rank)

    Items appearing in multiple lists get boosted because they accumulate
    scores from each list.

    Args:
        ranked_lists: List of ranked results, each is [(id, score), ...]
        k: Smoothing constant (default: 60, per original RRF paper)
        top_n: Number of results to return

    Returns:
        Fused list of (id, rrf_score) sorted descending
    """
    if k is None:
        k = RRF_K
    if top_n is None:
        top_n = RRF_TOP_N

    scores: Dict[str, float] = {}

    for ranked_list in ranked_lists:
        for rank, (item_id, _original_score) in enumerate(ranked_list):
            rrf_score = 1.0 / (k + rank + 1)  # rank is 0-indexed
            scores[item_id] = scores.get(item_id, 0.0) + rrf_score

    # Sort by fused score
    fused = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    logger.info(
        f"RRF fused {len(ranked_lists)} lists → {len(fused)} unique items, "
        f"returning top {top_n}"
    )
    return fused[:top_n]
