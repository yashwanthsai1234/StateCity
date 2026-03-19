"""Cross-encoder reranking with graph proximity boost."""

import logging
from typing import List, Tuple, Dict, Optional

import networkx as nx

from config.settings import CROSS_ENCODER_MODEL, RERANK_TOP_K, GRAPH_PROXIMITY_BOOST

logger = logging.getLogger(__name__)


class CrossEncoderReranker:
    """Rerank candidate pairs using cross-encoder + KG graph proximity."""

    def __init__(self, graph: Optional[nx.MultiDiGraph] = None):
        from sentence_transformers import CrossEncoder
        self.model = CrossEncoder(CROSS_ENCODER_MODEL)
        self.graph = graph
        logger.info(f"Loaded cross-encoder: {CROSS_ENCODER_MODEL}")

    def _graph_proximity_score(self, provision_id: str, section_id: str) -> float:
        """Count shared concept nodes between provision and section in KG."""
        if self.graph is None:
            return 0.0

        prov_concepts = set()
        if self.graph.has_node(provision_id):
            for _, target in self.graph.edges(provision_id):
                if self.graph.nodes.get(target, {}).get("node_type") == "concept":
                    prov_concepts.add(target)

        sec_concepts = set()
        if self.graph.has_node(section_id):
            for _, target in self.graph.edges(section_id):
                if self.graph.nodes.get(target, {}).get("node_type") == "concept":
                    sec_concepts.add(target)

        shared = len(prov_concepts & sec_concepts)
        return shared * GRAPH_PROXIMITY_BOOST

    def rerank(
        self,
        provision_text: str,
        provision_id: str,
        candidates: List[Tuple[str, str, str]],  # (section_id, section_text, section_title)
        top_k: int = None,
    ) -> List[Dict]:
        """
        Rerank candidate sections for a given provision.

        Args:
            provision_text: Text of the bill provision
            provision_id: ID of the bill provision (for KG lookup)
            candidates: List of (section_id, section_text, section_title)
            top_k: Number of results to return

        Returns:
            List of dicts with section_id, score, cross_encoder_score, graph_boost
        """
        if top_k is None:
            top_k = RERANK_TOP_K

        if not candidates:
            return []

        # Build pairs for cross-encoder
        pairs = [(provision_text, sec_text) for _, sec_text, _ in candidates]
        ce_scores = self.model.predict(pairs)

        results = []
        for i, (sec_id, sec_text, sec_title) in enumerate(candidates):
            ce_score = float(ce_scores[i])
            graph_boost = self._graph_proximity_score(provision_id, sec_id)
            total_score = ce_score + graph_boost

            results.append({
                "section_id": sec_id,
                "section_text": sec_text,
                "section_title": sec_title,
                "cross_encoder_score": ce_score,
                "graph_boost": graph_boost,
                "score": total_score,
            })

        # Sort by total score descending
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]
