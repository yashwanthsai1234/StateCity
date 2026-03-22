"""Evaluation script: compare pipeline output against gold set annotations."""

import json
import logging
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from config.settings import CLASSIFICATION_LABELS, RESULTS_DIR

logger = logging.getLogger(__name__)

EVAL_DIR = Path(__file__).resolve().parent
GOLD_SET_PATH = EVAL_DIR / "gold_set.json"

# Severity ordering for within-1 matching (explicit, not derived from list order)
# HARD_CONFLICT(0) > SOFT_CONFLICT(1) > AMBIGUOUS(2) > PARTIAL_COMPLIANCE(3) > FULL_COMPLIANCE(4)
SEVERITY_INDEX = {
    "HARD_CONFLICT": 0,
    "SOFT_CONFLICT": 1,
    "AMBIGUOUS": 2,
    "PARTIAL_COMPLIANCE": 3,
    "FULL_COMPLIANCE": 4,
}

# Binary conflict grouping: HARD_CONFLICT and SOFT_CONFLICT are "conflict"
CONFLICT_LABELS = {"HARD_CONFLICT", "SOFT_CONFLICT"}


def load_gold_set(path: Optional[Path] = None) -> List[Dict]:
    """Load gold set annotations from JSON."""
    if path is None:
        path = GOLD_SET_PATH
    with open(path) as f:
        data = json.load(f)
    return data["annotations"]


def load_report(path: Optional[Path] = None) -> List[Dict]:
    """Load findings from a compliance report."""
    if path is None:
        path = RESULTS_DIR / "compliance_report.json"
    with open(path) as f:
        data = json.load(f)
    return data["findings"]


def _pair_key(provision_id: str, section_id: str) -> str:
    return f"{provision_id}||{section_id}"


def _extract_ids(finding: Dict) -> tuple:
    """Extract (provision_id, section_id) from a finding dict, handling nested formats."""
    prov_id = finding.get("provision_id", "")
    sec_id = finding.get("section_id", "")
    if not prov_id and "bill_provision" in finding:
        prov_id = finding["bill_provision"].get("ref", "")
    if not sec_id and "code_section" in finding:
        sec_id = finding["code_section"].get("ref", "")
    return prov_id, sec_id


def match_pairs(
    gold: List[Dict], findings: List[Dict]
) -> Tuple[List[Dict], List[Dict], List[Dict]]:
    """
    Match gold annotations to report findings by (provision_id, section_id).

    Returns:
        (matched, false_positives, false_negatives)
        - matched: list of {"gold": ..., "predicted": ...}
        - false_positives: findings with no gold match
        - false_negatives: gold entries with no finding match
    """
    gold_map = {}
    for g in gold:
        key = _pair_key(g["provision_id"], g["section_id"])
        gold_map[key] = g

    finding_map = {}
    for f in findings:
        prov_id, sec_id = _extract_ids(f)
        key = _pair_key(prov_id, sec_id)
        finding_map[key] = f

    matched = []
    false_positives = []
    false_negatives = []

    for key, f in finding_map.items():
        if key in gold_map:
            matched.append({"gold": gold_map[key], "predicted": f})
        else:
            false_positives.append(f)

    for key, g in gold_map.items():
        if key not in finding_map:
            false_negatives.append(g)

    return matched, false_positives, false_negatives


def compute_conflict_detection_metrics(
    gold: List[Dict], findings: List[Dict]
) -> Dict:
    """
    Binary conflict detection: is this pair a conflict (HARD or SOFT) or not?

    Returns precision, recall, F1 for the "conflict" class.
    """
    gold_map = {}
    for g in gold:
        key = _pair_key(g["provision_id"], g["section_id"])
        gold_map[key] = g["label"] in CONFLICT_LABELS

    finding_map = {}
    for f in findings:
        prov_id, sec_id = _extract_ids(f)
        key = _pair_key(prov_id, sec_id)
        classification = f.get("classification", "")
        finding_map[key] = classification in CONFLICT_LABELS

    all_keys = set(gold_map.keys()) | set(finding_map.keys())

    tp = fp = fn = tn = 0
    for key in all_keys:
        gold_conflict = gold_map.get(key, False)
        pred_conflict = finding_map.get(key, False)

        if gold_conflict and pred_conflict:
            tp += 1
        elif not gold_conflict and pred_conflict:
            fp += 1
        elif gold_conflict and not pred_conflict:
            fn += 1
        else:
            tn += 1

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    return {
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "true_negatives": tn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def compute_classification_metrics(matched: List[Dict]) -> Dict:
    """
    For matched pairs, compute exact-match and within-1 accuracy.
    """
    if not matched:
        return {"exact_match": 0.0, "within_1_match": 0.0, "total_matched": 0}

    exact = 0
    within_1 = 0

    for m in matched:
        gold_label = m["gold"]["label"]
        pred_label = m["predicted"].get("classification", "")

        if gold_label == pred_label:
            exact += 1
            within_1 += 1
        else:
            gold_idx = SEVERITY_INDEX.get(gold_label, -1)
            pred_idx = SEVERITY_INDEX.get(pred_label, -1)
            if gold_idx >= 0 and pred_idx >= 0 and abs(gold_idx - pred_idx) <= 1:
                within_1 += 1

    total = len(matched)
    return {
        "exact_match": round(exact / total, 4),
        "within_1_match": round(within_1 / total, 4),
        "total_matched": total,
    }


def build_confusion_matrix(matched: List[Dict]) -> Dict:
    """
    Build a 5x5 confusion matrix (gold label rows × predicted label columns).
    """
    matrix = {
        gold: {pred: 0 for pred in CLASSIFICATION_LABELS}
        for gold in CLASSIFICATION_LABELS
    }

    for m in matched:
        gold_label = m["gold"]["label"]
        pred_label = m["predicted"].get("classification", "")
        if gold_label in matrix and pred_label in matrix[gold_label]:
            matrix[gold_label][pred_label] += 1

    return matrix


def trace_failures(
    false_positives: List[Dict],
    false_negatives: List[Dict],
    matched: List[Dict],
) -> List[Dict]:
    """
    For each FP and FN, produce a failure trace identifying likely failure stage.
    """
    traces = []

    for fp in false_positives:
        traces.append({
            "type": "FALSE_POSITIVE",
            "pair": {
                "provision_id": fp.get("provision_id", ""),
                "section_id": fp.get("section_id", ""),
            },
            "predicted_classification": fp.get("classification", ""),
            "likely_stage": "retrieval",
            "explanation": (
                "Pair was retrieved but is not in gold set — likely a "
                "retrieval false positive (irrelevant section surfaced)."
            ),
        })

    for fn in false_negatives:
        traces.append({
            "type": "FALSE_NEGATIVE",
            "pair": {
                "provision_id": fn.get("provision_id", ""),
                "section_id": fn.get("section_id", ""),
            },
            "gold_label": fn.get("label", ""),
            "likely_stage": "retrieval",
            "explanation": (
                "Pair is in gold set but not in pipeline output — the "
                "relevant section was likely not retrieved or was filtered "
                "during reranking."
            ),
        })

    # Misclassifications in matched pairs
    for m in matched:
        gold_label = m["gold"]["label"]
        pred_label = m["predicted"].get("classification", "")
        if gold_label != pred_label:
            gold_is_conflict = gold_label in CONFLICT_LABELS
            pred_is_conflict = pred_label in CONFLICT_LABELS

            if gold_is_conflict and not pred_is_conflict:
                stage = "classification"
                explanation = (
                    f"Gold={gold_label}, Predicted={pred_label}. "
                    "Pipeline found the pair but underestimated conflict "
                    "severity — classification stage missed the conflict signal."
                )
            elif not gold_is_conflict and pred_is_conflict:
                stage = "classification"
                explanation = (
                    f"Gold={gold_label}, Predicted={pred_label}. "
                    "Pipeline over-classified as conflict — false alarm from "
                    "the NLI classifier."
                )
            else:
                stage = "classification"
                explanation = (
                    f"Gold={gold_label}, Predicted={pred_label}. "
                    "Severity grading mismatch within the same conflict/compliance group."
                )

            traces.append({
                "type": "MISCLASSIFICATION",
                "pair": {
                    "provision_id": m["gold"]["provision_id"],
                    "section_id": m["gold"]["section_id"],
                },
                "gold_label": gold_label,
                "predicted_label": pred_label,
                "likely_stage": stage,
                "explanation": explanation,
            })

    return traces


def evaluate(
    gold_path: Optional[Path] = None,
    report_path: Optional[Path] = None,
) -> Dict:
    """
    Full evaluation: load gold set + report, compute all metrics.

    Returns dict with conflict_detection, classification, confusion_matrix,
    failure_traces.
    """
    gold = load_gold_set(gold_path)
    findings = load_report(report_path)

    matched, fps, fns = match_pairs(gold, findings)

    conflict_metrics = compute_conflict_detection_metrics(gold, findings)
    class_metrics = compute_classification_metrics(matched)
    confusion = build_confusion_matrix(matched)
    traces = trace_failures(fps, fns, matched)

    return {
        "conflict_detection": conflict_metrics,
        "classification": class_metrics,
        "confusion_matrix": confusion,
        "failure_traces": traces,
        "summary": {
            "gold_set_size": len(gold),
            "report_findings": len(findings),
            "matched_pairs": len(matched),
            "false_positives": len(fps),
            "false_negatives": len(fns),
        },
    }
