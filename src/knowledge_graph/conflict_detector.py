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


def _concept_prefix(concept: str) -> str:
    """Extract metric prefix from a concept like 'review_period:15_days' → 'review_period'."""
    if ":" in concept:
        return concept.split(":")[0]
    return concept


def detect_conflicts(
    graph: nx.MultiDiGraph,
    candidate_pairs: List[Dict],
) -> List[Dict]:
    """
    Annotate candidate pairs with structural conflict flags from the KG.

    For each (provision_id, section_id) pair:
    1. Find concept nodes reachable from both
    2. Check for opposing relations (REQUIRES ↔ PROHIBITS)
    3. Check for numerical contradictions (CAPS_AT comparisons across concepts
       sharing the same metric prefix)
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
        prov_concepts = {}  # concept → list of relations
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

            # Check 3: Exemption gap (bill EXEMPTS, code REQUIRES)
            if "EXEMPTS" in bill_rels and "REQUIRES" in code_rels:
                flags.append({
                    "type": "EXEMPTION_CONFLICT",
                    "detail": "bill exempts what code requires",
                    "concept": concept,
                })

        # Check 2: Numerical contradiction — compare CAPS_AT concepts sharing
        # the same metric prefix (e.g., review_period:15_days vs review_period:60_days)
        bill_caps = [c for c, rels in prov_concepts.items() if CAPS_AT in rels]
        code_caps = [c for c, rels in sec_concepts.items() if CAPS_AT in rels]

        for bc in bill_caps:
            bc_prefix = _concept_prefix(bc)
            bill_val = _extract_number(bc)
            if bill_val is None:
                continue
            for cc in code_caps:
                cc_prefix = _concept_prefix(cc)
                if bc_prefix != cc_prefix:
                    continue
                code_val = _extract_number(cc)
                if code_val is None:
                    continue
                if bill_val != code_val:
                    flags.append({
                        "type": "NUMERICAL_CONFLICT",
                        "detail": f"bill={bill_val} vs code={code_val}",
                        "concept": bc_prefix,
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
