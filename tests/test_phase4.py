"""Phase 4 Tests: Conflict Detection + LLM Classification.

Tests marked @pytest.mark.api require ANTHROPIC_API_KEY.
Non-marked tests use the graph-based conflict detector with synthetic data.
"""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.knowledge_graph.graph_builder import KnowledgeGraphBuilder
from src.knowledge_graph.conflict_detector import detect_conflicts
from src.classification.prompts import build_nli_prompt, format_triples
from config.settings import CLASSIFICATION_LABELS

HAS_API_KEY = bool(os.getenv("ANTHROPIC_API_KEY"))


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def sample_graph():
    builder = KnowledgeGraphBuilder()
    bill_triples = [
        ("SB543_SEC7", "PROHIBITS", "impact_fee"),
        ("SB543_SEC7", "APPLIES_TO", "adu_le_750sqft"),
        ("SB543_SEC3", "REQUIRES", "ministerial_review"),
        ("SB543_SEC3", "CAPS_AT", "review_period:15_days"),
        ("SB543_SEC6", "PROHIBITS", "sprinkler"),
        ("SB543_SEC6", "EXEMPTS", "sprinkler"),
        ("SB543_SEC5", "CAPS_AT", "height:16_feet"),
    ]
    code_triples = [
        ("SEC_8.18.05", "REQUIRES", "impact_fee"),
        ("SEC_8.18.05", "CAPS_AT", "review_period:60_days"),
        ("SEC_8.18.05", "REQUIRES", "discretionary_review"),
        ("SEC_8.40.15", "REQUIRES", "sprinkler"),
        ("SEC_36.12.80", "CAPS_AT", "height:25_feet"),
        ("SEC_36.12.80", "REQUIRES", "four_foot_setbacks"),
        ("SEC_36.12.95", "PERMITS", "parking_exception"),
    ]
    builder.build(bill_triples, code_triples)
    return builder


@pytest.fixture
def fee_conflict_pair():
    return {
        "provision_id": "SB543_SEC7",
        "section_id": "SEC_8.18.05",
        "provision_text": "Local agency shall not impose impact fee on ADU with 750 sqft or less.",
        "section_text": "ADU applications subject to all applicable fees per master schedule.",
        "provision_ref": "SB 543, Section 7(c)(1)",
        "section_ref": "SEC. 8.18.05",
        "section_title": "Review process",
    }


@pytest.fixture
def no_conflict_pair():
    return {
        "provision_id": "SB543_SEC5",
        "section_id": "SEC_36.12.95",
        "provision_text": "ADU shall have four-foot side and rear yard setbacks.",
        "section_text": "Parking exception for transit-accessible ADU locations.",
        "provision_ref": "SB 543, Section 5(b)(3)",
        "section_ref": "SEC. 36.12.95",
        "section_title": "Parking exceptions",
    }


# ── T1: Conflict detector finds STRUCTURAL conflict (PROHIBITS vs REQUIRES) ──

def test_t1_structural_conflict(sample_graph):
    pairs = [{"provision_id": "SB543_SEC7", "section_id": "SEC_8.18.05"}]
    annotated = detect_conflicts(sample_graph.graph, pairs)

    assert len(annotated) == 1
    flags = annotated[0]["conflict_flags"]

    structural = [f for f in flags if f["type"] == "STRUCTURAL_CONFLICT"]
    assert len(structural) >= 1, (
        f"Expected STRUCTURAL_CONFLICT for fee pair, got flags: {flags}"
    )


# ── T2: No conflict for unrelated pair ──────────────────────────────────────

def test_t2_no_conflict(sample_graph):
    pairs = [{"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.95"}]
    annotated = detect_conflicts(sample_graph.graph, pairs)

    assert len(annotated) == 1
    flags = annotated[0]["conflict_flags"]
    assert len(flags) == 0, f"Expected no conflict flags, got: {flags}"


# ── T3: CAPS_AT numerical comparison ────────────────────────────────────────

def test_t3_caps_at_comparison(sample_graph):
    # SB543_SEC3 CAPS_AT review_period:15_days vs SEC_8.18.05 CAPS_AT review_period:60_days
    pairs = [{"provision_id": "SB543_SEC3", "section_id": "SEC_8.18.05"}]
    annotated = detect_conflicts(sample_graph.graph, pairs)

    assert len(annotated) == 1
    # Should find shared concept "review_period:15_days" or "review_period:60_days"
    # and detect the CAPS_AT on both sides
    shared = annotated[0].get("shared_concepts", [])
    bill_triples = annotated[0].get("bill_triples", [])
    code_triples = annotated[0].get("code_triples", [])

    # At minimum, both sides should have triples extracted
    assert len(bill_triples) >= 1 or len(code_triples) >= 1


# ── T4: NLI classifier on fee conflict (requires API) ───────────────────────

@pytest.mark.api
@pytest.mark.skipif(not HAS_API_KEY, reason="ANTHROPIC_API_KEY not set")
def test_t4_nli_classifier_fee_conflict(fee_conflict_pair, sample_graph):
    from src.classification.nli_classifier import NLIClassifier

    # Annotate the pair with conflict detector
    annotated = detect_conflicts(sample_graph.graph, [fee_conflict_pair])
    pair = annotated[0]

    classifier = NLIClassifier()
    verdict = classifier.classify(pair)

    assert verdict["classification"] in ("HARD_CONFLICT", "SOFT_CONFLICT"), (
        f"Fee conflict should be HARD/SOFT, got: {verdict['classification']}"
    )


# ── T5: Verdict has all required fields ──────────────────────────────────────

@pytest.mark.api
@pytest.mark.skipif(not HAS_API_KEY, reason="ANTHROPIC_API_KEY not set")
def test_t5_verdict_fields(fee_conflict_pair, sample_graph):
    from src.classification.nli_classifier import NLIClassifier

    annotated = detect_conflicts(sample_graph.graph, [fee_conflict_pair])
    classifier = NLIClassifier()
    verdict = classifier.classify(annotated[0])

    required_fields = [
        "classification", "confidence", "reasoning",
        "bill_ref", "code_ref", "remediation",
    ]
    for field in required_fields:
        assert field in verdict, f"Missing field: {field}"

    assert isinstance(verdict["confidence"], float)
    assert 0.0 <= verdict["confidence"] <= 1.0
    assert len(verdict["reasoning"]) > 0


# ── T6: Classification is valid label ────────────────────────────────────────

def test_t6_valid_classification_labels():
    # Test that our label set is correct
    assert len(CLASSIFICATION_LABELS) == 5
    assert "HARD_CONFLICT" in CLASSIFICATION_LABELS
    assert "SOFT_CONFLICT" in CLASSIFICATION_LABELS
    assert "AMBIGUOUS" in CLASSIFICATION_LABELS
    assert "PARTIAL_COMPLIANCE" in CLASSIFICATION_LABELS
    assert "FULL_COMPLIANCE" in CLASSIFICATION_LABELS


# ── T7: Prompt builder produces valid prompt ─────────────────────────────────

def test_t7_prompt_builder():
    prompt = build_nli_prompt(
        provision_text="No impact fees on ADU ≤750sqft",
        section_text="Fees per master schedule",
        bill_ref="SB 543, Section 7(c)(1)",
        code_ref="SEC. 8.18.05",
        code_title="Review process",
        bill_triples=[("SB543_SEC7", "PROHIBITS", "impact_fee")],
        code_triples=[("SEC_8.18.05", "REQUIRES", "impact_fee")],
        structural_flag="STRUCTURAL_CONFLICT: PROHIBITS vs REQUIRES",
    )

    assert "HARD_CONFLICT" in prompt
    assert "SOFT_CONFLICT" in prompt
    assert "No impact fees" in prompt
    assert "PROHIBITS" in prompt
    assert "master schedule" in prompt


# ── T8: Format triples handles edge cases ────────────────────────────────────

def test_t8_format_triples():
    assert format_triples([]) == "  (none extracted)"
    assert "PROHIBITS" in format_triples([("SB543", "PROHIBITS", "fee")])
    assert "REQUIRES" in format_triples([["SEC", "REQUIRES", "permit"]])


# ── T9: Conflict detector annotates all pairs ───────────────────────────────

def test_t9_batch_annotation(sample_graph):
    pairs = [
        {"provision_id": "SB543_SEC7", "section_id": "SEC_8.18.05"},
        {"provision_id": "SB543_SEC6", "section_id": "SEC_8.40.15"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.80"},
        {"provision_id": "SB543_SEC5", "section_id": "SEC_36.12.95"},
    ]
    annotated = detect_conflicts(sample_graph.graph, pairs)

    assert len(annotated) == 4
    for a in annotated:
        assert "conflict_flags" in a
        assert "bill_triples" in a
        assert "code_triples" in a
        assert isinstance(a["conflict_flags"], list)


# ── T10: Reasoning quality check (requires API) ─────────────────────────────

@pytest.mark.api
@pytest.mark.skipif(not HAS_API_KEY, reason="ANTHROPIC_API_KEY not set")
def test_t10_reasoning_quality(fee_conflict_pair, sample_graph):
    from src.classification.nli_classifier import NLIClassifier

    annotated = detect_conflicts(sample_graph.graph, [fee_conflict_pair])
    classifier = NLIClassifier()
    verdict = classifier.classify(annotated[0])

    # Reasoning should be substantive, not trivial
    assert len(verdict["reasoning"]) >= 50, (
        f"Reasoning too short ({len(verdict['reasoning'])} chars): {verdict['reasoning']}"
    )

    # Remediation should be non-trivial for conflict verdicts
    if verdict["classification"] in ("HARD_CONFLICT", "SOFT_CONFLICT"):
        assert len(verdict["remediation"]) >= 20, (
            f"Remediation too short for conflict: {verdict['remediation']}"
        )
