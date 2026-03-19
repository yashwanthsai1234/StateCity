"""Phase 5 Tests: Report Generation + Evaluation.

Tests marked @pytest.mark.api require ANTHROPIC_API_KEY.
Non-marked tests use synthetic verdicts and the gold set.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import CLASSIFICATION_LABELS
from src.reporting.report_generator import ReportGenerator
from evaluation.evaluate import (
    load_gold_set,
    match_pairs,
    compute_conflict_detection_metrics,
    compute_classification_metrics,
    build_confusion_matrix,
    trace_failures,
    SEVERITY_INDEX,
)
from evaluation.ablation_runner import run_ablation, format_ablation_table

HAS_API_KEY = bool(os.getenv("ANTHROPIC_API_KEY"))


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def synthetic_verdicts():
    """Synthetic verdicts that mirror expected pipeline output."""
    return [
        {
            "provision_id": "SB543_SEC7",
            "section_id": "SEC_8.18.05",
            "classification": "HARD_CONFLICT",
            "confidence": 0.92,
            "reasoning": "SB 543 Section 7(c)(1) explicitly prohibits impact fees on ADUs of 750 sqft or less. Mountain View SEC 8.18.05 requires all applicable fees per master schedule without any ADU exemption. This is a direct measurable contradiction.",
            "bill_ref": "SB 543, Section 7(c)(1)",
            "code_ref": "SEC. 8.18.05",
            "provision_text": "Local agency shall not impose impact fee on ADU with 750 sqft or less.",
            "section_text": "ADU applications subject to all applicable fees per master schedule.",
            "section_title": "Review process",
            "remediation": "Amend SEC 8.18.05 to exempt ADUs of 750 sqft or less from impact fees per SB 543 Section 7(c)(1).",
            "bill_triples": [["SB543_SEC7", "PROHIBITS", "impact_fee"]],
            "code_triples": [["SEC_8.18.05", "REQUIRES", "impact_fee"]],
            "conflict_flags": [{"type": "STRUCTURAL_CONFLICT", "detail": "PROHIBITS vs REQUIRES"}],
        },
        {
            "provision_id": "SB543_SEC3",
            "section_id": "SEC_8.18.05",
            "classification": "HARD_CONFLICT",
            "confidence": 0.88,
            "reasoning": "SB 543 Section 3 mandates ministerial review within 15 business days. SEC 8.18.05 requires discretionary review with 60-day timeline. Both review type and timeline conflict.",
            "bill_ref": "SB 543, Section 3",
            "code_ref": "SEC. 8.18.05",
            "provision_text": "ADU applications shall be approved ministerially within 15 business days.",
            "section_text": "ADU applications are subject to discretionary review within 60 days.",
            "section_title": "Review process",
            "remediation": "Change SEC 8.18.05 to require ministerial review with 15-day cap.",
            "bill_triples": [["SB543_SEC3", "REQUIRES", "ministerial_review"], ["SB543_SEC3", "CAPS_AT", "review_period:15_days"]],
            "code_triples": [["SEC_8.18.05", "REQUIRES", "discretionary_review"], ["SEC_8.18.05", "CAPS_AT", "review_period:60_days"]],
            "conflict_flags": [{"type": "NUMERICAL_CONFLICT", "detail": "bill=15 vs code=60"}],
        },
        {
            "provision_id": "SB543_SEC6",
            "section_id": "SEC_8.40.15",
            "classification": "HARD_CONFLICT",
            "confidence": 0.90,
            "reasoning": "SB 543 exempts ADUs in existing structures from fire sprinklers. SEC 8.40.15 requires sprinklers for all new dwelling units.",
            "bill_ref": "SB 543, Section 6(d)",
            "code_ref": "SEC. 8.40.15",
            "provision_text": "ADU within existing structure shall not be required to install fire sprinklers.",
            "section_text": "All new dwelling units shall install fire sprinkler systems per CFC.",
            "section_title": "Fire sprinkler requirements",
            "remediation": "Add ADU exemption to SEC 8.40.15 for units within existing structures.",
            "bill_triples": [["SB543_SEC6", "EXEMPTS", "sprinkler"]],
            "code_triples": [["SEC_8.40.15", "REQUIRES", "sprinkler"]],
            "conflict_flags": [{"type": "EXEMPTION_CONFLICT", "detail": "bill exempts what code requires"}],
        },
        {
            "provision_id": "SB543_SEC5",
            "section_id": "SEC_36.12.80",
            "classification": "SOFT_CONFLICT",
            "confidence": 0.72,
            "reasoning": "SB 543 caps height at 16 feet. SEC 36.12.80 allows 25 feet. More permissive but doesn't reflect the new cap.",
            "bill_ref": "SB 543, Section 5",
            "code_ref": "SEC. 36.12.80",
            "provision_text": "Detached ADU shall not exceed 16 feet in height.",
            "section_text": "Maximum building height in residential zones is 25 feet.",
            "section_title": "Height and setback standards",
            "remediation": "Update SEC 36.12.80 to add ADU-specific height cap of 16 feet.",
            "bill_triples": [["SB543_SEC5", "CAPS_AT", "height:16_feet"]],
            "code_triples": [["SEC_36.12.80", "CAPS_AT", "height:25_feet"]],
            "conflict_flags": [],
        },
        {
            "provision_id": "SB543_SEC5",
            "section_id": "SEC_36.12.95",
            "classification": "FULL_COMPLIANCE",
            "confidence": 0.85,
            "reasoning": "SB 543 Section 5 addresses dimensional standards. SEC 36.12.95 addresses parking exceptions. No regulatory overlap.",
            "bill_ref": "SB 543, Section 5",
            "code_ref": "SEC. 36.12.95",
            "provision_text": "ADU shall have four-foot side and rear yard setbacks.",
            "section_text": "Parking exception for transit-accessible ADU locations.",
            "section_title": "Parking exceptions",
            "remediation": "None required",
            "bill_triples": [],
            "code_triples": [],
            "conflict_flags": [],
        },
        {
            "provision_id": "SB543_SEC6",
            "section_id": "SEC_36.12.95",
            "classification": "FULL_COMPLIANCE",
            "confidence": 0.80,
            "reasoning": "SB 543 Section 6 addresses building standards. SEC 36.12.95 addresses parking. No overlap.",
            "bill_ref": "SB 543, Section 6",
            "code_ref": "SEC. 36.12.95",
            "provision_text": "Building standards for ADUs.",
            "section_text": "Parking exception provisions.",
            "section_title": "Parking exceptions",
            "remediation": "None required",
            "bill_triples": [],
            "code_triples": [],
            "conflict_flags": [],
        },
    ]


@pytest.fixture(scope="module")
def tmp_report_path(synthetic_verdicts):
    """Generate a report from synthetic verdicts and return its path."""
    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "compliance_report.json"
        gen = ReportGenerator()
        gen.generate(synthetic_verdicts, output_path=path, total_cost=0.42)
        yield path


@pytest.fixture(scope="module")
def report_data(tmp_report_path):
    with open(tmp_report_path) as f:
        return json.load(f)


# ── T1: Report produces valid JSON ───────────────────────────────────────────

def test_t1_report_valid_json(report_data):
    assert "meta" in report_data
    assert "summary" in report_data
    assert "findings" in report_data


# ── T2: Meta section ─────────────────────────────────────────────────────────

def test_t2_report_meta(report_data):
    meta = report_data["meta"]
    assert meta["bill"] == "SB 543"
    assert meta["municipality"] == "Mountain View, CA"
    assert "analysis_date" in meta
    assert meta["total_cost"] > 0


# ── T3: Summary counts add up ────────────────────────────────────────────────

def test_t3_summary_counts(report_data):
    summary = report_data["summary"]
    counts = summary["counts_by_classification"]

    # All 5 labels present as keys
    for label in CLASSIFICATION_LABELS:
        assert label in counts, f"Missing label key: {label}"

    # Counts sum to total findings
    total = sum(counts.values())
    assert total == len(report_data["findings"])

    # No negative counts
    for label, count in counts.items():
        assert count >= 0, f"Negative count for {label}"


# ── T4: Finding structure ────────────────────────────────────────────────────

def test_t4_finding_structure(report_data):
    for finding in report_data["findings"]:
        # ID format F-XXX
        assert finding["id"].startswith("F-")
        assert len(finding["id"]) == 5  # F-001

        assert finding["classification"] in CLASSIFICATION_LABELS
        assert isinstance(finding["confidence"], (int, float))

        # Nested structures
        bp = finding["bill_provision"]
        assert "ref" in bp
        assert "text" in bp
        assert "type" in bp

        cs = finding["code_section"]
        assert "ref" in cs
        assert "title" in cs
        assert "text" in cs
        assert "url" in cs

        assert "kg_evidence" in finding
        assert "reasoning" in finding
        assert "remediation" in finding


# ── T5: KG evidence structure ────────────────────────────────────────────────

def test_t5_kg_evidence(report_data):
    for finding in report_data["findings"]:
        ev = finding["kg_evidence"]
        assert "bill_triples" in ev
        assert "code_triples" in ev
        assert "structural_flag" in ev

        # Triples should be arrays
        assert isinstance(ev["bill_triples"], list)
        assert isinstance(ev["code_triples"], list)

        # Each triple has exactly 3 elements
        for t in ev["bill_triples"]:
            assert len(t) == 3, f"Triple should have 3 elements: {t}"
        for t in ev["code_triples"]:
            assert len(t) == 3, f"Triple should have 3 elements: {t}"

        # structural_flag is string or None
        assert ev["structural_flag"] is None or isinstance(ev["structural_flag"], str)


# ── T6: Evaluation metrics are valid floats ──────────────────────────────────

def test_t6_evaluation_metrics():
    gold = load_gold_set()
    assert len(gold) >= 10, f"Gold set too small: {len(gold)} entries"

    # Build synthetic findings in the format evaluate expects
    findings = [
        {"provision_id": "SB543_SEC7", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC3", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_8.40.15", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.80", "classification": "SOFT_CONFLICT"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
    ]

    metrics = compute_conflict_detection_metrics(gold, findings)
    assert isinstance(metrics["precision"], float)
    assert isinstance(metrics["recall"], float)
    assert isinstance(metrics["f1"], float)
    assert 0.0 <= metrics["precision"] <= 1.0
    assert 0.0 <= metrics["recall"] <= 1.0
    assert 0.0 <= metrics["f1"] <= 1.0


# ── T7: Within-1 match ≥ exact match ────────────────────────────────────────

def test_t7_within_1_match():
    matched = [
        {"gold": {"label": "HARD_CONFLICT"}, "predicted": {"classification": "HARD_CONFLICT"}},
        {"gold": {"label": "SOFT_CONFLICT"}, "predicted": {"classification": "HARD_CONFLICT"}},
        {"gold": {"label": "FULL_COMPLIANCE"}, "predicted": {"classification": "PARTIAL_COMPLIANCE"}},
        {"gold": {"label": "AMBIGUOUS"}, "predicted": {"classification": "HARD_CONFLICT"}},
    ]

    metrics = compute_classification_metrics(matched)
    assert metrics["within_1_match"] >= metrics["exact_match"]
    assert metrics["exact_match"] == 0.25  # only first is exact
    assert metrics["within_1_match"] == 0.75  # first three are within-1


# ── T8: Confusion matrix shape and values ────────────────────────────────────

def test_t8_confusion_matrix():
    matched = [
        {"gold": {"label": "HARD_CONFLICT"}, "predicted": {"classification": "HARD_CONFLICT"}},
        {"gold": {"label": "HARD_CONFLICT"}, "predicted": {"classification": "SOFT_CONFLICT"}},
        {"gold": {"label": "SOFT_CONFLICT"}, "predicted": {"classification": "SOFT_CONFLICT"}},
        {"gold": {"label": "FULL_COMPLIANCE"}, "predicted": {"classification": "FULL_COMPLIANCE"}},
        {"gold": {"label": "AMBIGUOUS"}, "predicted": {"classification": "PARTIAL_COMPLIANCE"}},
    ]

    matrix = build_confusion_matrix(matched)

    # 5×5 structure
    assert len(matrix) == 5
    for label in CLASSIFICATION_LABELS:
        assert label in matrix
        assert len(matrix[label]) == 5
        for pred_label in CLASSIFICATION_LABELS:
            assert pred_label in matrix[label]
            assert isinstance(matrix[label][pred_label], int)
            assert matrix[label][pred_label] >= 0

    # Row sums
    assert sum(matrix["HARD_CONFLICT"].values()) == 2
    assert sum(matrix["SOFT_CONFLICT"].values()) == 1
    assert sum(matrix["FULL_COMPLIANCE"].values()) == 1
    assert sum(matrix["AMBIGUOUS"].values()) == 1
    assert sum(matrix["PARTIAL_COMPLIANCE"].values()) == 0


# ── T9: Failure traces ──────────────────────────────────────────────────────

def test_t9_failure_traces():
    false_positives = [
        {"provision_id": "SB543_SEC99", "section_id": "SEC_99.99", "classification": "HARD_CONFLICT"},
    ]
    false_negatives = [
        {"provision_id": "SB543_SEC1", "section_id": "SEC_1.01", "label": "SOFT_CONFLICT"},
    ]
    matched_misclass = [
        {
            "gold": {"provision_id": "SB543_SEC7", "section_id": "SEC_8.18.05", "label": "HARD_CONFLICT"},
            "predicted": {"classification": "FULL_COMPLIANCE"},
        },
    ]

    traces = trace_failures(false_positives, false_negatives, matched_misclass)
    assert len(traces) == 3  # 1 FP + 1 FN + 1 misclassification

    types = [t["type"] for t in traces]
    assert "FALSE_POSITIVE" in types
    assert "FALSE_NEGATIVE" in types
    assert "MISCLASSIFICATION" in types

    for t in traces:
        assert "likely_stage" in t
        assert "explanation" in t
        assert len(t["explanation"]) > 20


# ── T10: Executive summary (requires API) ───────────────────────────────────

@pytest.mark.api
@pytest.mark.skipif(not HAS_API_KEY, reason="ANTHROPIC_API_KEY not set")
def test_t10_executive_summary(synthetic_verdicts):
    from anthropic import Anthropic
    from config.settings import ANTHROPIC_API_KEY, HAIKU_MODEL

    # Generate a brief executive summary via Haiku
    client = Anthropic(api_key=ANTHROPIC_API_KEY)

    finding_summary = "\n".join(
        f"- {v['classification']}: {v['bill_ref']} vs {v['code_ref']}"
        for v in synthetic_verdicts
    )

    response = client.messages.create(
        model=HAIKU_MODEL,
        max_tokens=512,
        temperature=0.0,
        messages=[{
            "role": "user",
            "content": (
                f"Write a 2-3 sentence executive summary of these compliance findings "
                f"for SB 543 vs Mountain View, CA municipal code:\n\n{finding_summary}\n\n"
                f"Be specific — reference at least one conflict by topic."
            ),
        }],
    )
    summary_text = response.content[0].text.strip()

    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "report_with_summary.json"
        gen = ReportGenerator()
        report = gen.generate(
            synthetic_verdicts,
            output_path=path,
            total_cost=0.42,
            executive_summary=summary_text,
        )

    assert "executive_summary" in report
    assert isinstance(report["executive_summary"], str)
    assert len(report["executive_summary"]) > 50
