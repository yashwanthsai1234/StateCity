"""Ablation runner: compare pipeline F1 under different configurations."""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

from evaluation.evaluate import (
    compute_conflict_detection_metrics,
    load_gold_set,
)

logger = logging.getLogger(__name__)


ABLATION_CONFIGS = {
    "full_pipeline": {
        "description": "All components enabled (baseline)",
        "disable": [],
    },
    "no_kg_triples": {
        "description": "KG triples removed from NLI prompt",
        "disable": ["kg_triples"],
    },
    "no_kg_retrieval": {
        "description": "KG-based retrieval channel disabled (BM25 + Dense only)",
        "disable": ["kg_retrieval"],
    },
    "no_predetection": {
        "description": "Graph-based conflict pre-detection disabled",
        "disable": ["predetection"],
    },
    "no_dense": {
        "description": "Dense retrieval disabled (BM25 + KG only)",
        "disable": ["dense"],
    },
    "no_bm25": {
        "description": "BM25 retrieval disabled (Dense + KG only)",
        "disable": ["bm25"],
    },
    "keyword_only": {
        "description": "Keyword filter only — no KG, no embeddings, no reranking",
        "disable": ["kg_triples", "kg_retrieval", "dense", "predetection", "reranking"],
    },
}


def run_ablation(
    findings_by_config: Dict[str, List[Dict]],
    gold_path: Optional[Path] = None,
) -> Dict:
    """
    Given pre-computed findings for each ablation config, compute metrics.

    Args:
        findings_by_config: {config_name: [finding_dicts]}
        gold_path: Path to gold set JSON

    Returns:
        Dict mapping config_name → metrics dict
    """
    gold = load_gold_set(gold_path)
    results = {}

    for config_name, findings in findings_by_config.items():
        metrics = compute_conflict_detection_metrics(gold, findings)
        config_info = ABLATION_CONFIGS.get(config_name, {})
        results[config_name] = {
            "description": config_info.get("description", config_name),
            "disabled_components": config_info.get("disable", []),
            "metrics": metrics,
        }
        logger.info(
            f"Ablation [{config_name}]: F1={metrics['f1']}, "
            f"P={metrics['precision']}, R={metrics['recall']}"
        )

    return results


def format_ablation_table(results: Dict) -> str:
    """Format ablation results as an ASCII table."""
    lines = [
        "┌────────────────────┬───────────┬───────────┬───────────┐",
        "│ Configuration      │ Precision │ Recall    │ F1        │",
        "├────────────────────┼───────────┼───────────┼───────────┤",
    ]

    for config_name, data in results.items():
        m = data["metrics"]
        name = config_name[:18].ljust(18)
        p = f"{m['precision']:.4f}".ljust(9)
        r = f"{m['recall']:.4f}".ljust(9)
        f1 = f"{m['f1']:.4f}".ljust(9)
        lines.append(f"│ {name} │ {p} │ {r} │ {f1} │")

    lines.append("└────────────────────┴───────────┴───────────┴───────────┘")
    return "\n".join(lines)
