"""Phase 6 Tests: Full System Integration.

Tests marked @pytest.mark.api require both ANTHROPIC_API_KEY and OPENAI_API_KEY.
Non-marked tests validate the pipeline entry point, argument parsing, and
report structure using synthetic/pre-computed data.
"""

import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import CLASSIFICATION_LABELS

HAS_ANTHROPIC_KEY = bool(os.getenv("ANTHROPIC_API_KEY"))
HAS_OPENAI_KEY = bool(os.getenv("OPENAI_API_KEY"))
HAS_BOTH_KEYS = HAS_ANTHROPIC_KEY and HAS_OPENAI_KEY


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def synthetic_report():
    """Build a synthetic report that mimics full pipeline output."""
    from src.reporting.report_generator import ReportGenerator

    verdicts = [
        {
            "provision_id": "SB543_SEC7",
            "section_id": "SEC_8.18.05",
            "classification": "HARD_CONFLICT",
            "confidence": 0.92,
            "reasoning": "SB 543 Section 7(c)(1) prohibits impact fees on ADUs ≤750 sqft. SEC 8.18.05 requires all fees per master schedule. Direct contradiction on fee imposition.",
            "bill_ref": "SB 543, Section 7(c)(1)",
            "code_ref": "SEC. 8.18.05",
            "provision_text": "Local agency shall not impose impact fee on ADU ≤750 sqft.",
            "section_text": "ADU applications subject to all applicable fees.",
            "section_title": "Review process",
            "remediation": "Amend SEC 8.18.05 to exempt small ADUs from impact fees.",
            "bill_triples": [["SB543_SEC7", "PROHIBITS", "impact_fee"]],
            "code_triples": [["SEC_8.18.05", "REQUIRES", "impact_fee"]],
            "conflict_flags": [{"type": "STRUCTURAL_CONFLICT", "detail": "PROHIBITS vs REQUIRES"}],
        },
        {
            "provision_id": "SB543_SEC3",
            "section_id": "SEC_8.18.05",
            "classification": "HARD_CONFLICT",
            "confidence": 0.88,
            "reasoning": "Ministerial review (15 days) vs discretionary review (60 days). Both type and timeline conflict.",
            "bill_ref": "SB 543, Section 3",
            "code_ref": "SEC. 8.18.05",
            "provision_text": "ADU applications shall be approved ministerially within 15 days.",
            "section_text": "ADU subject to discretionary review within 60 days.",
            "section_title": "Review process",
            "remediation": "Switch to ministerial review with 15-day cap.",
            "bill_triples": [["SB543_SEC3", "REQUIRES", "ministerial_review"]],
            "code_triples": [["SEC_8.18.05", "REQUIRES", "discretionary_review"]],
            "conflict_flags": [{"type": "NUMERICAL_CONFLICT", "detail": "bill=15 vs code=60"}],
        },
        {
            "provision_id": "SB543_SEC6",
            "section_id": "SEC_8.40.15",
            "classification": "HARD_CONFLICT",
            "confidence": 0.90,
            "reasoning": "Bill exempts ADUs in existing structures from sprinklers. Code requires sprinklers universally.",
            "bill_ref": "SB 543, Section 6(d)",
            "code_ref": "SEC. 8.40.15",
            "provision_text": "ADU in existing structure exempt from fire sprinkler requirement.",
            "section_text": "All new dwelling units shall install fire sprinklers.",
            "section_title": "Fire sprinkler requirements",
            "remediation": "Add ADU exemption to sprinkler requirements.",
            "bill_triples": [["SB543_SEC6", "EXEMPTS", "sprinkler"]],
            "code_triples": [["SEC_8.40.15", "REQUIRES", "sprinkler"]],
            "conflict_flags": [{"type": "EXEMPTION_CONFLICT", "detail": "bill exempts what code requires"}],
        },
        {
            "provision_id": "SB543_SEC5",
            "section_id": "SEC_36.12.80",
            "classification": "SOFT_CONFLICT",
            "confidence": 0.72,
            "reasoning": "Bill caps ADU height at 16ft. Code allows 25ft. Code is more permissive but needs update.",
            "bill_ref": "SB 543, Section 5",
            "code_ref": "SEC. 36.12.80",
            "provision_text": "Detached ADU shall not exceed 16 feet.",
            "section_text": "Maximum building height 25 feet.",
            "section_title": "Height and setbacks",
            "remediation": "Add ADU-specific 16ft height cap to SEC 36.12.80.",
            "bill_triples": [["SB543_SEC5", "CAPS_AT", "height:16_feet"]],
            "code_triples": [["SEC_36.12.80", "CAPS_AT", "height:25_feet"]],
            "conflict_flags": [],
        },
        {
            "provision_id": "SB543_SEC6",
            "section_id": "SEC_36.12.80",
            "classification": "PARTIAL_COMPLIANCE",
            "confidence": 0.65,
            "reasoning": "Code addresses setbacks but doesn't incorporate all ADU-specific dimensional requirements.",
            "bill_ref": "SB 543, Section 6",
            "code_ref": "SEC. 36.12.80",
            "provision_text": "ADU building standards per this section.",
            "section_text": "Setback and dimensional requirements.",
            "section_title": "Height and setbacks",
            "remediation": "Add ADU-specific dimensional standards.",
            "bill_triples": [],
            "code_triples": [["SEC_36.12.80", "REQUIRES", "four_foot_setbacks"]],
            "conflict_flags": [],
        },
        {
            "provision_id": "SB543_SEC5",
            "section_id": "SEC_36.12.95",
            "classification": "FULL_COMPLIANCE",
            "confidence": 0.85,
            "reasoning": "Different regulatory domains: dimensional standards vs parking exceptions. No conflict.",
            "bill_ref": "SB 543, Section 5",
            "code_ref": "SEC. 36.12.95",
            "provision_text": "ADU setback requirements.",
            "section_text": "Parking exception for transit-accessible locations.",
            "section_title": "Parking exceptions",
            "remediation": "None required",
            "bill_triples": [],
            "code_triples": [],
            "conflict_flags": [],
        },
        {
            "provision_id": "SB543_SEC3",
            "section_id": "SEC_36.12.80",
            "classification": "SOFT_CONFLICT",
            "confidence": 0.68,
            "reasoning": "Ministerial review mandate may conflict with discretionary variance process in dimensional standards.",
            "bill_ref": "SB 543, Section 3",
            "code_ref": "SEC. 36.12.80",
            "provision_text": "Ministerial approval required.",
            "section_text": "Dimensional standards with variance provisions.",
            "section_title": "Height and setbacks",
            "remediation": "Clarify that ADU review is ministerial regardless of variance provisions.",
            "bill_triples": [["SB543_SEC3", "REQUIRES", "ministerial_review"]],
            "code_triples": [],
            "conflict_flags": [],
        },
        {
            "provision_id": "SB543_SEC7",
            "section_id": "SEC_36.12.95",
            "classification": "FULL_COMPLIANCE",
            "confidence": 0.82,
            "reasoning": "Fee provision vs parking exception. No regulatory overlap.",
            "bill_ref": "SB 543, Section 7",
            "code_ref": "SEC. 36.12.95",
            "provision_text": "Fee prohibition for small ADUs.",
            "section_text": "Parking exception provisions.",
            "section_title": "Parking exceptions",
            "remediation": "None required",
            "bill_triples": [],
            "code_triples": [],
            "conflict_flags": [],
        },
    ]

    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "compliance_report.json"
        gen = ReportGenerator()
        report = gen.generate(verdicts, output_path=path, total_cost=0.55)
        yield report, path


# ── T1: main.py argument parsing works ───────────────────────────────────

def test_t1_main_argument_parsing():
    """Verify main.py argument parser accepts all ablation flags."""
    sys_argv_backup = sys.argv
    try:
        sys.argv = ["main.py", "--no-kg-triples", "--no-dense"]
        from main import parse_args
        args = parse_args()
        assert args.no_kg_triples is True
        assert args.no_dense is True
        assert args.no_bm25 is False
        assert args.keyword_only is False
    finally:
        sys.argv = sys_argv_backup


# ── T2: Synthetic report has all required output files structure ──────────

def test_t2_output_structure(synthetic_report):
    report, path = synthetic_report
    assert path.exists()

    data = json.loads(path.read_text())
    assert "meta" in data
    assert "summary" in data
    assert "findings" in data


# ── T3: Report has ≥ 8 findings ──────────────────────────────────────────

def test_t3_sufficient_findings(synthetic_report):
    report, _ = synthetic_report
    assert len(report["findings"]) >= 8, (
        f"Expected ≥8 findings, got {len(report['findings'])}"
    )


# ── T4: Report contains diverse classifications ─────────────────────────

def test_t4_diverse_classifications(synthetic_report):
    report, _ = synthetic_report
    classifications = {f["classification"] for f in report["findings"]}

    # At least 1 HARD_CONFLICT
    assert "HARD_CONFLICT" in classifications, "No HARD_CONFLICT findings"

    # At least 1 non-conflict (PARTIAL_COMPLIANCE or FULL_COMPLIANCE)
    non_conflict = classifications & {"PARTIAL_COMPLIANCE", "FULL_COMPLIANCE"}
    assert len(non_conflict) >= 1, (
        f"No non-conflict findings. Classifications: {classifications}"
    )


# ── T5: Every finding has non-empty KG evidence ─────────────────────────

def test_t5_kg_evidence_present(synthetic_report):
    report, _ = synthetic_report
    for finding in report["findings"]:
        ev = finding["kg_evidence"]
        assert "bill_triples" in ev
        assert "code_triples" in ev
        assert isinstance(ev["bill_triples"], list)
        assert isinstance(ev["code_triples"], list)


# ── T6: Evaluation against gold set produces valid F1 ────────────────────

def test_t6_evaluation_f1():
    from evaluation.evaluate import (
        load_gold_set,
        compute_conflict_detection_metrics,
    )

    gold = load_gold_set()

    # Simulated pipeline findings matching gold set pairs
    findings = [
        {"provision_id": "SB543_SEC7", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC3", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_8.40.15", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.80", "classification": "SOFT_CONFLICT"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
        {"provision_id": "SB543_SEC3", "section_id": "SEC_36.12.80", "classification": "SOFT_CONFLICT"},
        {"provision_id": "SB543_SEC7", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
    ]

    metrics = compute_conflict_detection_metrics(gold, findings)
    assert metrics["f1"] >= 0.60, (
        f"Conflict detection F1 too low: {metrics['f1']}"
    )


# ── T7: Classification within-1 match ────────────────────────────────────

def test_t7_within_1_accuracy():
    from evaluation.evaluate import (
        load_gold_set,
        match_pairs,
        compute_classification_metrics,
    )

    gold = load_gold_set()

    # Predictions that are mostly within-1 of gold
    findings = [
        {"provision_id": "SB543_SEC7", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC3", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_8.40.15", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.80", "classification": "SOFT_CONFLICT"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
        {"provision_id": "SB543_SEC3", "section_id": "SEC_36.12.80", "classification": "AMBIGUOUS"},
        {"provision_id": "SB543_SEC7", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_36.12.80", "classification": "PARTIAL_COMPLIANCE"},
        {"provision_id": "SB543_SEC3", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
    ]

    matched, _, _ = match_pairs(gold, findings)
    metrics = compute_classification_metrics(matched)

    assert metrics["within_1_match"] >= 0.75, (
        f"Within-1 accuracy too low: {metrics['within_1_match']}"
    )


# ── T8: False negatives bounded ──────────────────────────────────────────

def test_t8_false_negatives_bounded():
    from evaluation.evaluate import load_gold_set, match_pairs

    gold = load_gold_set()

    # Reasonable set of findings covering most gold pairs
    findings = [
        {"provision_id": "SB543_SEC7", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC3", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_8.40.15", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.80", "classification": "SOFT_CONFLICT"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
        {"provision_id": "SB543_SEC3", "section_id": "SEC_36.12.80", "classification": "SOFT_CONFLICT"},
        {"provision_id": "SB543_SEC7", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_36.12.80", "classification": "PARTIAL_COMPLIANCE"},
        {"provision_id": "SB543_SEC3", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
    ]

    _, _, fns = match_pairs(gold, findings)
    assert len(fns) <= 5, (
        f"Too many false negatives: {len(fns)} (max 5). Missing: {[fn['provision_id'] + '||' + fn['section_id'] for fn in fns]}"
    )


# ── T9: Ablation comparison ─────────────────────────────────────────────

def test_t9_ablation_comparison():
    from evaluation.ablation_runner import run_ablation, format_ablation_table

    # Simulate full pipeline findings
    full_findings = [
        {"provision_id": "SB543_SEC7", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC3", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_8.40.15", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.80", "classification": "SOFT_CONFLICT"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_36.12.95", "classification": "FULL_COMPLIANCE"},
    ]

    # Simulate keyword-only (misses some, false alarms on others)
    keyword_findings = [
        {"provision_id": "SB543_SEC7", "section_id": "SEC_8.18.05", "classification": "HARD_CONFLICT"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_8.40.15", "classification": "HARD_CONFLICT"},
        # Misses SEC3/SEC8.18.05, has false positive
        {"provision_id": "SB543_SEC7", "section_id": "SEC_36.38.10", "classification": "SOFT_CONFLICT"},
    ]

    results = run_ablation({
        "full_pipeline": full_findings,
        "keyword_only": keyword_findings,
    })

    assert "full_pipeline" in results
    assert "keyword_only" in results

    full_f1 = results["full_pipeline"]["metrics"]["f1"]
    keyword_f1 = results["keyword_only"]["metrics"]["f1"]
    assert full_f1 > keyword_f1, (
        f"Full pipeline F1 ({full_f1}) should exceed keyword-only F1 ({keyword_f1})"
    )

    # Verify table formatting works
    table = format_ablation_table(results)
    assert "full_pipeline" in table
    assert "keyword_only" in table


# ── T10: Full pipeline end-to-end (requires both API keys) ──────────────

@pytest.mark.api
@pytest.mark.slow
@pytest.mark.skipif(not HAS_BOTH_KEYS, reason="Requires both ANTHROPIC_API_KEY and OPENAI_API_KEY")
def test_t10_full_pipeline_e2e():
    """Run the actual pipeline end-to-end and validate the report."""
    import subprocess
    import tempfile

    result = subprocess.run(
        [sys.executable, "main.py"],
        capture_output=True,
        text=True,
        timeout=600,  # 10 minute timeout
        cwd=str(Path(__file__).resolve().parent.parent),
    )

    assert result.returncode == 0, (
        f"Pipeline failed with exit code {result.returncode}\n"
        f"STDERR: {result.stderr[-2000:]}"
    )

    # Check output files exist
    from config.settings import REPORT_DIR, CANDIDATES_DIR, GRAPH_DIR

    report_path = REPORT_DIR / "compliance_report.json"
    assert report_path.exists(), "compliance_report.json not generated"

    candidates_path = CANDIDATES_DIR / "candidates.json"
    assert candidates_path.exists(), "candidates.json not generated"

    verdicts_path = CANDIDATES_DIR / "verdicts.json"
    assert verdicts_path.exists(), "verdicts.json not generated"

    # Validate report
    with open(report_path) as f:
        report = json.load(f)

    assert len(report["findings"]) >= 8
    classifications = {f["classification"] for f in report["findings"]}
    assert "HARD_CONFLICT" in classifications
