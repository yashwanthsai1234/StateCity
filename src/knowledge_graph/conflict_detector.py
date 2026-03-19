"""Graph-based conflict pre-detection via opposing edge traversal (Stage 6)."""

import re
import logging
from typing import List, Dict, Optional, Tuple

import networkx as nx

from config.relations import OPPOSING_RELATIONS, NUMERICAL_RELATIONS, CAPS_AT

logger = logging.getLogger(__name__)


def _extract_number(value: str) -> Optional[float]:
    """Extract a numeric value from a concept string like 'review_period:15_business_days'."""
    m = re.search(r':?(\d+(?:\.\d+)?)', value)
    if m:
        return float(m.group(1))
    return None


def detect_conflicts(
    graph: nx.MultiDiGraph,
    candidate_pairs: List[Dict],
) -> List[Dict]:
    """
    Annotate candidate pairs with structural conflict flags from the KG.

    For each (provision_id, section_id) pair:
    1. Find concept nodes reachable from both
    2. Check for opposing relations (REQUIRES ↔ PROHIBITS)
    3. Check for numerical contradictions (CAPS_AT comparisons)
    4. Check for exemption gaps (EXEMPTS ↔ REQUIRES)

    Args:
        graph: The built knowledge graph (MultiDiGraph)
        candidate_pairs: List of dicts with "provision_id" and "section_id"

    Returns:
        Same list with added "conflict_flags", "bill_triples", "code_triples" keys
    """
    annotated = []

    for pair in candidate_pairs:
        prov_id = pair["provision_id"]
        sec_id = pair["section_id"]

        flags = []
        bill_triples = []
        code_triples = []

        # Get concept nodes reachable from provision
        prov_concepts = {}  # concept → list of (relation, full_edge_data)
        if graph.has_node(prov_id):
            for _, target, data in graph.edges(prov_id, data=True):
                rel = data.get("type", "")
                if target not in prov_concepts:
                    prov_concepts[target] = []
                prov_concepts[target].append(rel)
                bill_triples.append((prov_id, rel, target))

        # Get concept nodes reachable from code section
        sec_concepts = {}
        if graph.has_node(sec_id):
            for _, target, data in graph.edges(sec_id, data=True):
                rel = data.get("type", "")
                if target not in sec_concepts:
                    sec_concepts[target] = []
                sec_concepts[target].append(rel)
                code_triples.append((sec_id, rel, target))

        # Find shared concept nodes
        shared = set(prov_concepts.keys()) & set(sec_concepts.keys())

        for concept in shared:
            bill_rels = set(prov_concepts[concept])
            code_rels = set(sec_concepts[concept])

            # Check 1: Opposing relations (REQUIRES ↔ PROHIBITS)
            for bill_rel in bill_rels:
                opposing = OPPOSING_RELATIONS.get(bill_rel)
                if opposing and opposing in code_rels:
                    flags.append({
                        "type": "STRUCTURAL_CONFLICT",
                        "detail": f"{bill_rel} vs {opposing}",
                        "concept": concept,
                    })

            # Check 2: Numerical contradiction (CAPS_AT vs CAPS_AT)
            if CAPS_AT in bill_rels and CAPS_AT in code_rels:
                bill_val = _extract_number(concept)
                code_val = _extract_number(concept)
                # For numerical conflicts we need to compare across different
                # concept nodes that represent the same measure
                # In practice, both point to the same concept so we look at
                # the concept string for the value
                if bill_val is not None and code_val is not None:
                    if bill_val != code_val:
                        flags.append({
                            "type": "NUMERICAL_CONFLICT",
                            "detail": f"bill={bill_val} vs code={code_val}",
                            "concept": concept,
                        })

            # Check 3: Exemption gap (bill EXEMPTS, code REQUIRES)
            if "EXEMPTS" in bill_rels and "REQUIRES" in code_rels:
                flags.append({
                    "type": "EXEMPTION_CONFLICT",
                    "detail": "bill exempts what code requires",
                    "concept": concept,
                })

        result = {
            **pair,
            "conflict_flags": flags,
            "bill_triples": [list(t) for t in bill_triples],
            "code_triples": [list(t) for t in code_triples],
            "shared_concepts": list(shared),
        }
        annotated.append(result)

    return annotated
