"""Legislaide Compliance Detection Engine — Single entry point.

Runs all 8 pipeline stages:
  1. Parse & Structure
  2. Triple Extraction (Haiku)
  3. Knowledge Graph Construction
  4. Hybrid Retrieval (BM25 + Dense + KG)
  5. Cross-Encoder Reranking
  6. Graph-Based Conflict Pre-Detection
  7. LLM NLI Classification (Haiku)
  8. Report Generation

Usage:
    python main.py [OPTIONS]

Options:
    --no-kg-triples      Disable KG triples in NLI prompt
    --no-kg-retrieval    Disable KG-based retrieval channel
    --no-predetection    Disable graph-based conflict pre-detection
    --no-dense           Disable dense (embedding) retrieval
    --no-bm25            Disable BM25 retrieval
    --keyword-only       Keyword filter only (no KG, no embeddings, no reranking)
    --skip-extraction    Skip triple extraction (reuse existing triples)
"""

import argparse
import json
import logging
import sys
import time
from pathlib import Path

from config.settings import (
    BILL_PATH,
    CANDIDATES_DIR,
    GRAPH_DIR,
    MUNICIPAL_CODE_PATH,
    OUTPUT_DIR,
    REPORT_DIR,
    TRIPLES_DIR,
    RERANK_TOP_K,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("legislaide")


def parse_args():
    parser = argparse.ArgumentParser(description="Legislaide Compliance Detection Engine")
    parser.add_argument("--no-kg-triples", action="store_true", help="Remove KG triples from NLI prompt")
    parser.add_argument("--no-kg-retrieval", action="store_true", help="Disable KG retrieval channel")
    parser.add_argument("--no-predetection", action="store_true", help="Disable conflict pre-detection")
    parser.add_argument("--no-dense", action="store_true", help="Disable dense retrieval")
    parser.add_argument("--no-bm25", action="store_true", help="Disable BM25 retrieval")
    parser.add_argument("--keyword-only", action="store_true", help="Keyword filter only mode")
    parser.add_argument("--skip-extraction", action="store_true", help="Reuse existing triples")
    return parser.parse_args()


def run_pipeline(args) -> dict:
    """Run the full 8-stage pipeline and return the report dict."""
    timings = {}

    # ── STAGE 1: Parse & Structure ────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("STAGE 1: Parse & Structure")
    t0 = time.time()

    from src.parsers.municipal_parser import parse_municipal_code
    from src.parsers.bill_parser import parse_bill

    sections = parse_municipal_code(MUNICIPAL_CODE_PATH)
    provisions = parse_bill(BILL_PATH)
    operative = [p for p in provisions if p.is_operative]

    timings["stage_1_parse"] = time.time() - t0
    logger.info(
        f"  Parsed {len(sections)} municipal sections, "
        f"{len(provisions)} bill provisions ({len(operative)} operative)"
    )

    # ── STAGE 2: Triple Extraction ────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("STAGE 2: Triple Extraction")
    t0 = time.time()

    all_triples = []

    if not args.skip_extraction and not args.keyword_only:
        from src.knowledge_graph.triple_extractor import TripleExtractor
        from src.knowledge_graph.prefilter import prefilter_sections
        from src.knowledge_graph.concept_normalizer import normalize_triples

        extractor = TripleExtractor()

        # Pre-filter sections for triple extraction
        relevant_sections = prefilter_sections(sections)
        logger.info(f"  Pre-filtered to {len(relevant_sections)} relevant sections")

        # Extract from bill provisions
        bill_texts = [{"text": p.text, "source_id": p.id} for p in operative]
        bill_results = extractor.extract_batch(bill_texts)
        bill_triples = []
        for r in bill_results:
            bill_triples.extend(r["triples"])

        # Extract from code sections
        code_texts = [{"text": s.content, "source_id": s.id} for s in relevant_sections]
        code_results = extractor.extract_batch(code_texts)
        code_triples = []
        for r in code_results:
            code_triples.extend(r["triples"])

        # Normalize concepts
        bill_triples = normalize_triples(bill_triples)
        code_triples = normalize_triples(code_triples)
        all_triples = bill_triples + code_triples

        # Save triples
        TRIPLES_DIR.mkdir(parents=True, exist_ok=True)
        with open(TRIPLES_DIR / "bill_triples.json", "w") as f:
            json.dump([list(t) for t in bill_triples], f, indent=2)
        with open(TRIPLES_DIR / "code_triples.json", "w") as f:
            json.dump([list(t) for t in code_triples], f, indent=2)

    elif args.skip_extraction:
        # Load existing triples
        bill_file = TRIPLES_DIR / "bill_triples.json"
        code_file = TRIPLES_DIR / "code_triples.json"
        if bill_file.exists() and code_file.exists():
            bill_triples = [tuple(t) for t in json.loads(bill_file.read_text())]
            code_triples = [tuple(t) for t in json.loads(code_file.read_text())]
            all_triples = bill_triples + code_triples
            logger.info(f"  Loaded {len(bill_triples)} bill + {len(code_triples)} code triples from disk")
        else:
            logger.warning("  No existing triples found, proceeding without KG")
            bill_triples = []
            code_triples = []
    else:
        bill_triples = []
        code_triples = []

    timings["stage_2_extraction"] = time.time() - t0
    logger.info(f"  Total triples: {len(all_triples)}")

    # ── STAGE 3: Knowledge Graph Construction ─────────────────────────────
    logger.info("=" * 60)
    logger.info("STAGE 3: Knowledge Graph Construction")
    t0 = time.time()

    graph = None
    if all_triples and not args.keyword_only:
        from src.knowledge_graph.graph_builder import KnowledgeGraphBuilder

        builder = KnowledgeGraphBuilder()
        builder.build(bill_triples, code_triples)
        graph = builder.graph

        # Serialize
        GRAPH_DIR.mkdir(parents=True, exist_ok=True)
        builder.save_graphml(GRAPH_DIR / "kg.graphml")

        logger.info(
            f"  Graph: {graph.number_of_nodes()} nodes, "
            f"{graph.number_of_edges()} edges"
        )
    else:
        logger.info("  Skipped (no triples or keyword-only mode)")

    timings["stage_3_graph"] = time.time() - t0

    # ── STAGE 4: Hybrid Retrieval ─────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("STAGE 4: Hybrid Retrieval")
    t0 = time.time()

    section_map = {s.id: s for s in sections}
    candidate_pairs = []

    if args.keyword_only:
        # Simple keyword-based pairing
        from src.knowledge_graph.prefilter import prefilter_sections

        relevant = prefilter_sections(sections)
        for prov in operative:
            for sec in relevant:
                candidate_pairs.append({
                    "provision_id": prov.id,
                    "section_id": sec.id,
                    "provision_text": prov.text,
                    "section_text": sec.content,
                    "provision_ref": prov.section_ref,
                    "section_ref": sec.id,
                    "section_title": sec.title,
                })
        logger.info(f"  Keyword-only mode: {len(candidate_pairs)} pairs")
    else:
        ranked_lists_per_provision = {}

        # BM25
        if not args.no_bm25:
            from src.retrieval.bm25_retriever import BM25Retriever
            bm25 = BM25Retriever(sections)
            for prov in operative:
                results = bm25.query(prov.text)
                ranked_lists_per_provision.setdefault(prov.id, []).append(results)

        # Dense retrieval
        if not args.no_dense:
            from src.retrieval.dense_retriever import DenseRetriever
            dense = DenseRetriever(
                section_ids=[s.id for s in sections],
                section_texts=[s.content for s in sections],
                cache_dir=OUTPUT_DIR / "embeddings_cache",
            )
            for prov in operative:
                results = dense.query(prov.text)
                ranked_lists_per_provision.setdefault(prov.id, []).append(results)

        # KG retrieval
        if not args.no_kg_retrieval and graph is not None:
            from src.retrieval.kg_retriever import KGRetriever
            kg_ret = KGRetriever(graph)
            for prov in operative:
                results = kg_ret.query(prov.id)
                ranked_lists_per_provision.setdefault(prov.id, []).append(results)

        # RRF Fusion
        from src.retrieval.rrf_fusion import reciprocal_rank_fusion

        for prov in operative:
            lists = ranked_lists_per_provision.get(prov.id, [])
            if not lists:
                continue
            fused = reciprocal_rank_fusion(lists)
            for sec_id, score in fused:
                sec = section_map.get(sec_id)
                if sec:
                    candidate_pairs.append({
                        "provision_id": prov.id,
                        "section_id": sec_id,
                        "provision_text": prov.text,
                        "section_text": sec.content,
                        "provision_ref": prov.section_ref,
                        "section_ref": sec_id,
                        "section_title": sec.title,
                        "rrf_score": score,
                    })

    timings["stage_4_retrieval"] = time.time() - t0
    logger.info(f"  Candidate pairs after fusion: {len(candidate_pairs)}")

    # ── STAGE 5: Cross-Encoder Reranking ──────────────────────────────────
    logger.info("=" * 60)
    logger.info("STAGE 5: Cross-Encoder Reranking")
    t0 = time.time()

    if not args.keyword_only and candidate_pairs:
        from src.retrieval.cross_encoder_reranker import CrossEncoderReranker

        reranker = CrossEncoderReranker(graph=graph)

        # Group candidates by provision
        from collections import defaultdict
        by_provision = defaultdict(list)
        for pair in candidate_pairs:
            by_provision[pair["provision_id"]].append(pair)

        reranked_pairs = []
        for prov_id, pairs in by_provision.items():
            prov_text = pairs[0]["provision_text"]
            candidates = [
                (p["section_id"], p["section_text"], p["section_title"])
                for p in pairs
            ]
            ranked = reranker.rerank(prov_text, prov_id, candidates, top_k=RERANK_TOP_K)

            for r in ranked:
                sec = section_map.get(r["section_id"])
                reranked_pairs.append({
                    "provision_id": prov_id,
                    "section_id": r["section_id"],
                    "provision_text": prov_text,
                    "section_text": r["section_text"],
                    "provision_ref": pairs[0]["provision_ref"],
                    "section_ref": r["section_id"],
                    "section_title": r["section_title"],
                    "cross_encoder_score": r["cross_encoder_score"],
                    "graph_boost": r["graph_boost"],
                    "rerank_score": r["score"],
                })

        candidate_pairs = reranked_pairs
        logger.info(f"  After reranking: {len(candidate_pairs)} pairs")
    else:
        logger.info("  Skipped (keyword-only mode)")

    timings["stage_5_rerank"] = time.time() - t0

    # ── STAGE 6: Graph-Based Conflict Pre-Detection ───────────────────────
    logger.info("=" * 60)
    logger.info("STAGE 6: Conflict Pre-Detection")
    t0 = time.time()

    if not args.no_predetection and graph is not None and not args.keyword_only:
        from src.knowledge_graph.conflict_detector import detect_conflicts

        annotated_pairs = detect_conflicts(graph, candidate_pairs)
        conflict_count = sum(1 for p in annotated_pairs if p.get("conflict_flags"))
        logger.info(f"  {conflict_count}/{len(annotated_pairs)} pairs flagged with conflicts")
    else:
        # Pass through without conflict flags
        annotated_pairs = []
        for pair in candidate_pairs:
            annotated_pairs.append({
                **pair,
                "conflict_flags": [],
                "bill_triples": [],
                "code_triples": [],
                "shared_concepts": [],
            })
        logger.info("  Skipped (pre-detection disabled)")

    # Optionally strip KG triples from annotated pairs
    if args.no_kg_triples:
        for pair in annotated_pairs:
            pair["bill_triples"] = []
            pair["code_triples"] = []

    timings["stage_6_predetection"] = time.time() - t0

    # Save candidates
    CANDIDATES_DIR.mkdir(parents=True, exist_ok=True)
    with open(CANDIDATES_DIR / "candidates.json", "w") as f:
        json.dump(annotated_pairs, f, indent=2, default=str)

    # ── STAGE 7: LLM NLI Classification ──────────────────────────────────
    logger.info("=" * 60)
    logger.info("STAGE 7: LLM NLI Classification")
    t0 = time.time()

    from src.classification.nli_classifier import NLIClassifier

    classifier = NLIClassifier()
    verdicts = classifier.classify_batch(annotated_pairs)

    # Save verdicts
    with open(CANDIDATES_DIR / "verdicts.json", "w") as f:
        json.dump(verdicts, f, indent=2, default=str)

    timings["stage_7_classification"] = time.time() - t0
    logger.info(f"  Classified {len(verdicts)} pairs")

    # ── STAGE 8: Report Generation ────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("STAGE 8: Report Generation")
    t0 = time.time()

    from src.reporting.report_generator import ReportGenerator

    generator = ReportGenerator(
        bill_name="SB 543",
        municipality="Mountain View, CA",
        provisions=provisions,
        sections=sections,
    )

    report = generator.generate(
        verdicts=verdicts,
        output_path=REPORT_DIR / "compliance_report.json",
        total_cost=0.0,  # Cost tracking can be added later
    )

    timings["stage_8_report"] = time.time() - t0
    logger.info(f"  Report generated with {len(report['findings'])} findings")

    # ── Summary ──────────────────────────────────────────────────────────
    logger.info("=" * 60)
    total_time = sum(timings.values())
    logger.info(f"PIPELINE COMPLETE in {total_time:.1f}s")
    for stage, t in timings.items():
        logger.info(f"  {stage}: {t:.1f}s")

    summary = report.get("summary", {})
    counts = summary.get("counts_by_classification", {})
    for label, count in counts.items():
        logger.info(f"  {label}: {count}")

    return report


def main():
    args = parse_args()
    try:
        report = run_pipeline(args)
        sys.exit(0)
    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
