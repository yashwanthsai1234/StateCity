"""Phase 2 Tests: Triple Extraction + Knowledge Graph.

Tests marked @pytest.mark.api require ANTHROPIC_API_KEY set.
Tests marked @pytest.mark.tmux require tmux installed.
Non-marked tests run with synthetic triples (no API calls).
"""

import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.knowledge_graph.concept_normalizer import (
    normalize_concept,
    normalize_triples,
    merge_near_duplicates,
)
from src.knowledge_graph.graph_builder import KnowledgeGraphBuilder
from src.knowledge_graph.prefilter import prefilter_sections
from src.parsers.municipal_parser import parse_municipal_code
from src.parsers.bill_parser import parse_bill
from src.workers.chunk_manager import split_into_chunks, write_chunks, merge_outputs, check_completion
from config.settings import MUNICIPAL_CODE_PATH, BILL_PATH


HAS_API_KEY = bool(os.getenv("ANTHROPIC_API_KEY"))


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def municipal_sections():
    return parse_municipal_code(MUNICIPAL_CODE_PATH)


@pytest.fixture(scope="module")
def bill_provisions():
    return parse_bill(BILL_PATH)


@pytest.fixture(scope="module")
def sample_bill_triples():
    """Synthetic bill triples for non-API tests."""
    return [
        ("SB543_SEC7", "PROHIBITS", "impact_fees_adu_le_750sqft"),
        ("SB543_SEC7", "CAPS_AT", "impact_fee_threshold:750_sqft"),
        ("SB543_SEC3", "REQUIRES", "ministerial_approval"),
        ("SB543_SEC3", "CAPS_AT", "completeness_review:15_business_days"),
        ("SB543_SEC6", "PROHIBITS", "fire_sprinkler_adu_jadu"),
        ("SB543_SEC6", "REQUIRES", "rental_term:30_days_minimum"),
        ("SB543_SEC5", "CAPS_AT", "max_adu_size:850_sqft"),
        ("SB543_SEC5", "CAPS_AT", "height_detached:16_feet"),
        ("SB543_SEC5", "REQUIRES", "four_foot_setbacks"),
        ("SB543_SEC9", "PROHIBITS", "deny_unpermitted_adu_pre_2020"),
    ]


@pytest.fixture(scope="module")
def sample_code_triples():
    """Synthetic code triples for non-API tests."""
    return [
        ("SEC_8.18.05", "REQUIRES", "permit_fees"),
        ("SEC_8.18.05", "CAPS_AT", "review_period:60_days"),
        ("SEC_8.18.05", "REQUIRES", "discretionary_review"),
        ("SEC_36.12.80", "REQUIRES", "parking_spaces"),
        ("SEC_36.12.80", "CAPS_AT", "max_adu_size:800_sqft"),
        ("SEC_36.12.80", "REQUIRES", "four_foot_setbacks"),
        ("SEC_8.40.15", "REQUIRES", "fire_sprinkler"),
        ("SEC_8.40.15", "APPLIES_TO", "habitable_structures"),
        ("SEC_36.12.95", "PERMITS", "parking_exception_transit"),
        ("SEC_36.12.60", "DEFINES", "adu"),
        ("SEC_36.12.90", "REQUIRES", "jadu_owner_occupancy"),
        ("SEC_36.12.75", "CAPS_AT", "max_units:1_adu_per_lot"),
    ]


@pytest.fixture(scope="module")
def built_graph(sample_bill_triples, sample_code_triples):
    """Build a graph from synthetic triples."""
    builder = KnowledgeGraphBuilder()
    graph = builder.build(sample_bill_triples, sample_code_triples)
    return builder


# ── T1: Triple extractor with real API (SB 543 fee provision) ────────────────

@pytest.mark.api
@pytest.mark.skipif(not HAS_API_KEY, reason="ANTHROPIC_API_KEY not set")
def test_t1_triple_extractor_bill_provision():
    from src.knowledge_graph.triple_extractor import TripleExtractor

    extractor = TripleExtractor()
    text = (
        "Local agency, special district, or water corporation shall not impose "
        "impact fee on ADU with 750 square feet interior livable space or less "
        "or JADU with 500 square feet interior livable space or less."
    )
    triples = extractor.extract(text, "SB543_SEC7_c1")
    assert len(triples) >= 1, f"Expected ≥1 triple, got {len(triples)}"

    # At least one triple should have PROHIBITS or CAPS_AT
    relations = {t[1] for t in triples}
    assert relations & {"PROHIBITS", "CAPS_AT"}, (
        f"Expected PROHIBITS or CAPS_AT, got relations: {relations}"
    )


# ── T2: Triple extractor with real API (code section) ───────────────────────

@pytest.mark.api
@pytest.mark.skipif(not HAS_API_KEY, reason="ANTHROPIC_API_KEY not set")
def test_t2_triple_extractor_code_section():
    from src.knowledge_graph.triple_extractor import TripleExtractor
    from config.relations import LEGAL_RELATIONS

    extractor = TripleExtractor()
    text = (
        "Except as provided in subsection 36.12.95, one off-street parking space "
        "shall be required per accessory dwelling unit. No additional parking shall "
        "be required for a junior accessory dwelling unit."
    )
    triples = extractor.extract(text, "SEC_36.12.80")
    assert len(triples) >= 1, f"Expected ≥1 triple, got {len(triples)}"

    # All relations must be in our vocabulary
    for subj, rel, obj in triples:
        assert rel in LEGAL_RELATIONS, f"Unknown relation '{rel}' in triple ({subj}, {rel}, {obj})"


# ── T3: Concept normalizer merges synonyms ──────────────────────────────────

def test_t3_concept_normalizer():
    assert normalize_concept("impact fee") == "impact_fee"
    assert normalize_concept("development impact fee") == "impact_fee"
    assert normalize_concept("Impact_Fee") == "impact_fee"
    assert normalize_concept("fire sprinklers") == "sprinkler"
    assert normalize_concept("Fire Sprinkler") == "sprinkler"
    assert normalize_concept("ministerial approval") == "ministerial_review"


# ── T4: Graph builder produces valid DiGraph ─────────────────────────────────

def test_t4_graph_structure(built_graph):
    graph = built_graph.graph
    stats = built_graph.stats()

    assert stats["source_nodes"] >= 5, f"Expected ≥5 source nodes, got {stats['source_nodes']}"
    assert stats["concept_nodes"] >= 5, f"Expected ≥5 concept nodes, got {stats['concept_nodes']}"

    # All edges must have a 'type' attribute
    for u, v, data in graph.edges(data=True):
        assert "type" in data, f"Edge ({u}, {v}) missing 'type' attribute"


# ── T5: Graph has shared concept nodes ───────────────────────────────────────

def test_t5_shared_concepts(built_graph):
    shared = built_graph.get_shared_concepts()
    assert len(shared) >= 1, (
        f"Expected ≥1 shared concept node between bill and code, got {len(shared)}"
    )


# ── T6: Chunk manager splits and merges correctly ───────────────────────────

def test_t6_chunk_manager(tmp_path):
    texts = [{"text": f"text_{i}", "source_id": f"src_{i}"} for i in range(20)]
    chunks = split_into_chunks(texts, 4)

    assert len(chunks) == 4
    assert len(chunks[0]) == 5  # 20 / 4
    assert len(chunks[1]) == 5

    # All items present across chunks
    all_ids = []
    for chunk in chunks:
        all_ids.extend(item["source_id"] for item in chunk)
    assert sorted(all_ids) == sorted(item["source_id"] for item in texts)

    # Write chunks
    chunk_dir = tmp_path / "chunks"
    paths = write_chunks(chunks, chunk_dir)
    assert len(paths) == 4
    for p in paths:
        assert p.exists()

    # Simulate worker output and merge
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    for i in range(4):
        data = [{"source_id": f"src_{j}", "triples": []} for j in range(i * 5, (i + 1) * 5)]
        (output_dir / f"output_{i:03d}.json").write_text(json.dumps(data))
        (output_dir / f"worker_{i:03d}.done").write_text("done")

    merged = merge_outputs(output_dir)
    assert len(merged) == 20

    assert check_completion(output_dir, 4) is True
    assert check_completion(output_dir, 5) is False  # 5th sentinel missing


# ── T7: Orchestrator tmux test (skipped if no API key or tmux) ───────────────

@pytest.mark.api
@pytest.mark.tmux
@pytest.mark.skipif(not HAS_API_KEY, reason="ANTHROPIC_API_KEY not set")
def test_t7_orchestrator_tmux():
    """Full tmux lifecycle with real Haiku calls. Expensive test."""
    import shutil
    if not shutil.which("tmux"):
        pytest.skip("tmux not installed")

    from src.workers.orchestrator import run_extraction

    texts = [
        {
            "text": "No impact fees shall be imposed on ADUs with 750 sq ft or less.",
            "source_id": "SB543_SEC7_test",
        },
        {
            "text": "ADU applications subject to all applicable fees per master schedule.",
            "source_id": "SEC_8.18.05_test",
        },
    ]

    chunks_dir = Path("/tmp/legislaide_test_chunks")
    output_dir = Path("/tmp/legislaide_test_output")

    # Clean up any previous test artifacts
    for d in [chunks_dir, output_dir]:
        if d.exists():
            shutil.rmtree(d)

    results = run_extraction(
        texts, chunks_dir, output_dir,
        session_name="test-haiku-workers",
        num_workers=2,
    )
    assert len(results) >= 2


# ── T8: Full graph build + serialize + reload round-trip ─────────────────────

def test_t8_graph_serialization(built_graph, tmp_path):
    path = tmp_path / "test_kg.graphml"
    built_graph.save(path)
    assert path.exists()

    loaded = KnowledgeGraphBuilder.load(path)
    assert loaded.graph.number_of_nodes() == built_graph.graph.number_of_nodes()
    assert loaded.graph.number_of_edges() == built_graph.graph.number_of_edges()


# ── T9: Graph statistics thresholds ──────────────────────────────────────────

def test_t9_graph_stats(built_graph):
    stats = built_graph.stats()
    # With synthetic data: ~10 bill triples + ~12 code triples
    assert stats["total_nodes"] >= 10, f"Expected ≥10 nodes, got {stats['total_nodes']}"
    assert stats["total_edges"] >= 10, f"Expected ≥10 edges, got {stats['total_edges']}"
    assert stats["bill_sources"] >= 1
    assert stats["code_sources"] >= 1


# ── T10: Pre-filter selects ADU sections, excludes unrelated ────────────────

def test_t10_prefilter(municipal_sections):
    filtered = prefilter_sections(municipal_sections)

    filtered_ids = {s.id for s in filtered}

    # ADU sections must be in filtered set
    adu_found = [sid for sid in filtered_ids if "36.12.6" in sid or "36.12.7" in sid
                 or "36.12.8" in sid or "36.12.9" in sid or "36.12.10" in sid]
    assert len(adu_found) >= 5, (
        f"Expected ≥5 ADU sections in filtered set, found {len(adu_found)}: {adu_found}"
    )

    # Should be much smaller than the full set
    assert len(filtered) < len(municipal_sections), (
        f"Filter didn't reduce: {len(filtered)} vs {len(municipal_sections)}"
    )

    # Telecom sections should NOT be in the filtered set (unless they match a keyword)
    telecom = [s for s in filtered if "telecom" in s.title.lower()]
    assert len(telecom) == 0, f"Unexpected telecom sections in filtered set: {telecom}"
