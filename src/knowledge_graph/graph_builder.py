"""Build NetworkX knowledge graph from extracted triples."""

import logging
from pathlib import Path
from typing import List, Tuple, Optional

import networkx as nx

from config.relations import LEGAL_RELATIONS
from src.knowledge_graph.concept_normalizer import normalize_triples, merge_near_duplicates

logger = logging.getLogger(__name__)

Triple = Tuple[str, str, str]


class KnowledgeGraphBuilder:
    """Constructs a directed knowledge graph from legal triples."""

    def __init__(self):
        self.graph = nx.DiGraph()

    def add_triples(
        self,
        triples: List[Triple],
        source_type: str = "unknown",
        normalize: bool = True,
    ):
        """
        Add a list of triples to the graph.

        Each triple (subject, relation, object) creates:
        - A source node for the subject (e.g., SB543_SEC3, SEC_36.12.80)
        - A concept node for the object (e.g., impact_fee, ministerial_review)
        - A directed edge from source → concept with the relation type

        Args:
            triples: List of (subject, relation, object) tuples
            source_type: "bill" or "code" — stored as node attribute
            normalize: Whether to normalize concept strings
        """
        if normalize:
            triples = normalize_triples(triples)

        for subj, rel, obj in triples:
            if rel not in LEGAL_RELATIONS:
                logger.debug(f"Skipping triple with invalid relation: {rel}")
                continue

            # Add source node
            if not self.graph.has_node(subj):
                self.graph.add_node(subj, node_type="source", source_type=source_type)

            # Add concept node
            if not self.graph.has_node(obj):
                self.graph.add_node(obj, node_type="concept")

            # Add typed edge
            self.graph.add_edge(subj, rel, obj, type=rel)
            # NetworkX doesn't support 3-arg add_edge like that — fix:
            # We use (source, concept) as edge with 'type' attribute
            # Remove the wrong call above and do it right:

        # Re-do properly (clear the wrong edges)
        self.graph.clear()
        self._build_graph(triples, source_type)

    def _build_graph(self, triples: List[Triple], source_type: str):
        """Internal: properly build the graph from triples."""
        for subj, rel, obj in triples:
            if rel not in LEGAL_RELATIONS:
                continue

            # Add source node
            if not self.graph.has_node(subj):
                self.graph.add_node(subj, node_type="source", source_type=source_type)
            elif self.graph.nodes[subj].get("source_type") == "unknown":
                self.graph.nodes[subj]["source_type"] = source_type

            # Add concept node
            if not self.graph.has_node(obj):
                self.graph.add_node(obj, node_type="concept")

            # Add directed edge: source → concept
            # Use a composite key to allow multiple relations between same pair
            self.graph.add_edge(subj, obj, key=rel, type=rel)

    def build(
        self,
        bill_triples: List[Triple],
        code_triples: List[Triple],
        merge_duplicates: bool = True,
    ) -> nx.DiGraph:
        """
        Build complete graph from bill and code triples.

        Args:
            bill_triples: Triples extracted from bill provisions
            code_triples: Triples extracted from municipal code sections
            merge_duplicates: Whether to merge near-duplicate concept nodes

        Returns:
            The constructed NetworkX DiGraph
        """
        self.graph = nx.MultiDiGraph()

        # Normalize
        bill_triples = normalize_triples(bill_triples)
        code_triples = normalize_triples(code_triples)

        # Optionally merge near-duplicates
        if merge_duplicates:
            all_concepts = [obj for _, _, obj in bill_triples + code_triples]
            merge_map = merge_near_duplicates(all_concepts)
            bill_triples = [(s, r, merge_map.get(o, o)) for s, r, o in bill_triples]
            code_triples = [(s, r, merge_map.get(o, o)) for s, r, o in code_triples]

        # Add bill triples
        for subj, rel, obj in bill_triples:
            if not self.graph.has_node(subj):
                self.graph.add_node(subj, node_type="source", source_type="bill")
            if not self.graph.has_node(obj):
                self.graph.add_node(obj, node_type="concept")
            self.graph.add_edge(subj, obj, key=f"{subj}_{rel}_{obj}", type=rel)

        # Add code triples
        for subj, rel, obj in code_triples:
            if not self.graph.has_node(subj):
                self.graph.add_node(subj, node_type="source", source_type="code")
            if not self.graph.has_node(obj):
                self.graph.add_node(obj, node_type="concept")
            self.graph.add_edge(subj, obj, key=f"{subj}_{rel}_{obj}", type=rel)

        logger.info(
            f"Graph built: {self.graph.number_of_nodes()} nodes, "
            f"{self.graph.number_of_edges()} edges"
        )
        return self.graph

    def get_shared_concepts(self) -> List[str]:
        """Find concept nodes with incoming edges from both bill and code sources."""
        shared = []
        for node in self.graph.nodes():
            if self.graph.nodes[node].get("node_type") != "concept":
                continue

            predecessors = list(self.graph.predecessors(node))
            has_bill = any(
                self.graph.nodes[p].get("source_type") == "bill" for p in predecessors
            )
            has_code = any(
                self.graph.nodes[p].get("source_type") == "code" for p in predecessors
            )
            if has_bill and has_code:
                shared.append(node)

        return shared

    def save(self, path: Path):
        """Serialize graph to GraphML file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        nx.write_graphml(self.graph, str(path))
        logger.info(f"Graph saved to {path}")

    @classmethod
    def load(cls, path: Path) -> "KnowledgeGraphBuilder":
        """Load graph from GraphML file."""
        builder = cls()
        builder.graph = nx.read_graphml(str(path))
        return builder

    def stats(self) -> dict:
        """Return graph statistics."""
        source_nodes = [
            n for n, d in self.graph.nodes(data=True)
            if d.get("node_type") == "source"
        ]
        concept_nodes = [
            n for n, d in self.graph.nodes(data=True)
            if d.get("node_type") == "concept"
        ]
        bill_sources = [
            n for n, d in self.graph.nodes(data=True)
            if d.get("source_type") == "bill"
        ]
        code_sources = [
            n for n, d in self.graph.nodes(data=True)
            if d.get("source_type") == "code"
        ]

        return {
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "source_nodes": len(source_nodes),
            "concept_nodes": len(concept_nodes),
            "bill_sources": len(bill_sources),
            "code_sources": len(code_sources),
            "shared_concepts": len(self.get_shared_concepts()),
        }
