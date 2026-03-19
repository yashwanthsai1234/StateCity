"""Knowledge graph-based retrieval via concept neighbor expansion."""

import logging
from typing import List, Tuple

import networkx as nx

logger = logging.getLogger(__name__)


class KGRetriever:
    """Retrieve municipal code sections sharing concept nodes with a bill provision."""

    def __init__(self, graph: nx.MultiDiGraph):
        self.graph = graph

    def query(self, provision_id: str, top_n: int = 50) -> List[Tuple[str, float]]:
        """
        Find code sections sharing concept nodes with the given provision.

        Scoring: number of shared concept nodes (more shared = higher score).

        Args:
            provision_id: Source node ID for a bill provision
            top_n: Max results to return

        Returns:
            List of (section_id, score) sorted by score descending
        """
        if not self.graph.has_node(provision_id):
            logger.debug(f"Provision {provision_id} not in graph")
            return []

        # Find all concept nodes reachable from this provision
        prov_concepts = set()
        for _, target, data in self.graph.edges(provision_id, data=True):
            if self.graph.nodes.get(target, {}).get("node_type") == "concept":
                prov_concepts.add(target)

        if not prov_concepts:
            return []

        # Find code source nodes that also connect to these concepts
        code_scores = {}  # section_id → count of shared concepts
        for concept in prov_concepts:
            # Get all predecessors of this concept node
            for predecessor in self.graph.predecessors(concept):
                node_data = self.graph.nodes.get(predecessor, {})
                if node_data.get("source_type") == "code":
                    code_scores[predecessor] = code_scores.get(predecessor, 0) + 1

        # Sort by score (shared concept count)
        ranked = sorted(code_scores.items(), key=lambda x: x[1], reverse=True)
        return ranked[:top_n]
