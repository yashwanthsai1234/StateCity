"""Compare LLM-extracted triples vs spaCy+regex triples using set-based metrics."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import TRIPLES_DIR

# Paths
SPACY_DIR = Path(__file__).resolve().parent / "output"
LLM_BILL = TRIPLES_DIR / "bill_triples.json"
LLM_CODE = TRIPLES_DIR / "code_triples.json"
SPACY_BILL = SPACY_DIR / "bill_triples_spacy.json"
SPACY_CODE = SPACY_DIR / "code_triples_spacy.json"
REPORT_OUT = SPACY_DIR / "comparison_report.json"


def load_triples(path: Path):
    """Load triples from JSON file as list of tuples."""
    with open(path) as f:
        data = json.load(f)
    return [tuple(t) for t in data]


def token_jaccard(a: str, b: str) -> float:
    """Compute token-level Jaccard similarity between two strings."""
    tokens_a = set(a.lower().replace("_", " ").split())
    tokens_b = set(b.lower().replace("_", " ").split())
    if not tokens_a and not tokens_b:
        return 1.0
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)


def relation_distribution(triples):
    """Count triples per relation type."""
    return dict(Counter(t[1] for t in triples))


def source_id_coverage(triples):
    """Get set of unique source_ids."""
    return set(t[0] for t in triples)


def compute_aggregate_metrics(llm_triples, spacy_triples):
    """Compute aggregate comparison metrics between two triple sets."""
    llm_set = set(llm_triples)
    spacy_set = set(spacy_triples)

    # Exact triple overlap
    exact_overlap = llm_set & spacy_set
    exact_union = llm_set | spacy_set
    jaccard = len(exact_overlap) / len(exact_union) if exact_union else 0.0

    # Coverage
    llm_sources = source_id_coverage(llm_triples)
    spacy_sources = source_id_coverage(spacy_triples)
    shared_sources = llm_sources & spacy_sources

    # Relation-level matching: (source_id, relation) pairs
    llm_sr = set((t[0], t[1]) for t in llm_triples)
    spacy_sr = set((t[0], t[1]) for t in spacy_triples)

    sr_overlap = llm_sr & spacy_sr
    precision_proxy = len(sr_overlap) / len(spacy_sr) if spacy_sr else 0.0
    recall_proxy = len(sr_overlap) / len(llm_sr) if llm_sr else 0.0
    sr_f1 = (
        2 * precision_proxy * recall_proxy / (precision_proxy + recall_proxy)
        if (precision_proxy + recall_proxy) > 0 else 0.0
    )

    # Relation distributions
    llm_rel = relation_distribution(llm_triples)
    spacy_rel = relation_distribution(spacy_triples)

    return {
        "total_triples": {
            "llm": len(llm_triples),
            "spacy": len(spacy_triples),
            "ratio": round(len(spacy_triples) / len(llm_triples), 4) if llm_triples else 0.0,
        },
        "exact_triple_overlap": {
            "intersection": len(exact_overlap),
            "union": len(exact_union),
            "jaccard": round(jaccard, 4),
        },
        "source_id_coverage": {
            "llm_unique_sources": len(llm_sources),
            "spacy_unique_sources": len(spacy_sources),
            "shared_sources": len(shared_sources),
            "llm_only_sources": len(llm_sources - spacy_sources),
            "spacy_only_sources": len(spacy_sources - llm_sources),
        },
        "relation_level_match": {
            "llm_sr_pairs": len(llm_sr),
            "spacy_sr_pairs": len(spacy_sr),
            "shared_sr_pairs": len(sr_overlap),
            "precision_proxy": round(precision_proxy, 4),
            "recall_proxy": round(recall_proxy, 4),
            "f1_proxy": round(sr_f1, 4),
        },
        "relation_distribution": {
            "llm": llm_rel,
            "spacy": spacy_rel,
        },
    }


def compute_fuzzy_metrics(llm_triples, spacy_triples, threshold=0.5):
    """
    For triples sharing (source_id, relation), compute object similarity.
    A pair is a 'fuzzy match' if token Jaccard > threshold.
    """
    # Group by (source_id, relation)
    llm_by_sr = defaultdict(list)
    for s, r, o in llm_triples:
        llm_by_sr[(s, r)].append(o)

    spacy_by_sr = defaultdict(list)
    for s, r, o in spacy_triples:
        spacy_by_sr[(s, r)].append(o)

    shared_keys = set(llm_by_sr.keys()) & set(spacy_by_sr.keys())

    fuzzy_matches = 0
    total_comparisons = 0
    similarities = []

    for key in shared_keys:
        for llm_obj in llm_by_sr[key]:
            best_sim = 0.0
            for spacy_obj in spacy_by_sr[key]:
                sim = token_jaccard(llm_obj, spacy_obj)
                best_sim = max(best_sim, sim)
            similarities.append(best_sim)
            total_comparisons += 1
            if best_sim >= threshold:
                fuzzy_matches += 1

    avg_sim = sum(similarities) / len(similarities) if similarities else 0.0
    fuzzy_rate = fuzzy_matches / total_comparisons if total_comparisons else 0.0

    return {
        "shared_sr_keys": len(shared_keys),
        "total_comparisons": total_comparisons,
        "fuzzy_matches": fuzzy_matches,
        "fuzzy_match_rate": round(fuzzy_rate, 4),
        "avg_object_similarity": round(avg_sim, 4),
        "threshold": threshold,
    }


def compute_bill_comparison(llm_bill, spacy_bill):
    """Detailed side-by-side comparison for the small bill triple set."""
    # Group by source_id
    llm_by_src = defaultdict(list)
    for s, r, o in llm_bill:
        llm_by_src[s].append((r, o))

    spacy_by_src = defaultdict(list)
    for s, r, o in spacy_bill:
        spacy_by_src[s].append((r, o))

    all_sources = sorted(set(llm_by_src.keys()) | set(spacy_by_src.keys()))

    comparisons = []
    exact_matches = 0
    fuzzy_matches = 0

    for src in all_sources:
        llm_ros = set(llm_by_src.get(src, []))
        spacy_ros = set(spacy_by_src.get(src, []))

        exact = llm_ros & spacy_ros
        exact_matches += len(exact)

        # Fuzzy: same relation, object overlap > 0.5
        llm_only = llm_ros - exact
        spacy_only = spacy_ros - exact
        fuzzy = 0
        for lr, lo in llm_only:
            for sr, so in spacy_only:
                if lr == sr and token_jaccard(lo, so) > 0.5:
                    fuzzy += 1
                    break
        fuzzy_matches += fuzzy

        comparisons.append({
            "source_id": src,
            "llm_triples": [{"relation": r, "object": o} for r, o in sorted(llm_ros)],
            "spacy_triples": [{"relation": r, "object": o} for r, o in sorted(spacy_ros)],
            "exact_matches": len(exact),
            "llm_only": len(llm_ros) - len(exact),
            "spacy_only": len(spacy_ros) - len(exact),
        })

    return {
        "total_llm_bill_triples": len(llm_bill),
        "total_spacy_bill_triples": len(spacy_bill),
        "exact_matches": exact_matches,
        "fuzzy_matches": fuzzy_matches,
        "per_section": comparisons,
    }


def print_report(report):
    """Print a human-readable summary table."""
    agg = report["aggregate"]
    fuzzy = report["fuzzy_metrics"]
    bill = report["bill_comparison"]

    print("\n" + "=" * 70)
    print("  TRIPLE COMPARISON: LLM (Claude Haiku) vs spaCy + Regex")
    print("=" * 70)

    print("\n  AGGREGATE METRICS")
    print("  " + "-" * 50)
    tc = agg["total_triples"]
    print(f"  Total triples (LLM):       {tc['llm']:>7}")
    print(f"  Total triples (spaCy):     {tc['spacy']:>7}")
    print(f"  Ratio (spaCy/LLM):         {tc['ratio']:>7.2f}x")

    eto = agg["exact_triple_overlap"]
    print(f"\n  Exact triple overlap:      {eto['intersection']:>7} / {eto['union']}")
    print(f"  Jaccard similarity:        {eto['jaccard']:>7.4f}")

    cov = agg["source_id_coverage"]
    print(f"\n  Source IDs (LLM):          {cov['llm_unique_sources']:>7}")
    print(f"  Source IDs (spaCy):        {cov['spacy_unique_sources']:>7}")
    print(f"  Shared source IDs:         {cov['shared_sources']:>7}")

    rlm = agg["relation_level_match"]
    print(f"\n  (source, relation) pairs:")
    print(f"    LLM:                     {rlm['llm_sr_pairs']:>7}")
    print(f"    spaCy:                   {rlm['spacy_sr_pairs']:>7}")
    print(f"    Shared:                  {rlm['shared_sr_pairs']:>7}")
    print(f"    Precision proxy:         {rlm['precision_proxy']:>7.4f}")
    print(f"    Recall proxy:            {rlm['recall_proxy']:>7.4f}")
    print(f"    F1 proxy:                {rlm['f1_proxy']:>7.4f}")

    print("\n  RELATION DISTRIBUTION")
    print("  " + "-" * 50)
    all_rels = sorted(
        set(agg["relation_distribution"]["llm"].keys())
        | set(agg["relation_distribution"]["spacy"].keys())
    )
    print(f"  {'Relation':<20} {'LLM':>7} {'spaCy':>7}")
    for rel in all_rels:
        llm_c = agg["relation_distribution"]["llm"].get(rel, 0)
        sp_c = agg["relation_distribution"]["spacy"].get(rel, 0)
        print(f"  {rel:<20} {llm_c:>7} {sp_c:>7}")

    print("\n  FUZZY OBJECT MATCHING")
    print("  " + "-" * 50)
    print(f"  Shared (source, relation) keys:  {fuzzy['shared_sr_keys']}")
    print(f"  Total comparisons:               {fuzzy['total_comparisons']}")
    print(f"  Fuzzy matches (>{fuzzy['threshold']}):        {fuzzy['fuzzy_matches']}")
    print(f"  Fuzzy match rate:                {fuzzy['fuzzy_match_rate']:.4f}")
    print(f"  Avg object similarity:           {fuzzy['avg_object_similarity']:.4f}")

    print("\n  BILL TRIPLES (detailed)")
    print("  " + "-" * 50)
    print(f"  LLM bill triples:     {bill['total_llm_bill_triples']}")
    print(f"  spaCy bill triples:   {bill['total_spacy_bill_triples']}")
    print(f"  Exact matches:        {bill['exact_matches']}")
    print(f"  Fuzzy matches:        {bill['fuzzy_matches']}")

    for sec in bill["per_section"]:
        print(f"\n  {sec['source_id']}:")
        print(f"    LLM:   {len(sec['llm_triples'])} triples")
        for t in sec["llm_triples"]:
            print(f"      {t['relation']:<15} {t['object']}")
        print(f"    spaCy: {len(sec['spacy_triples'])} triples")
        for t in sec["spacy_triples"]:
            print(f"      {t['relation']:<15} {t['object']}")
        print(f"    Exact: {sec['exact_matches']}, LLM-only: {sec['llm_only']}, spaCy-only: {sec['spacy_only']}")

    print("\n" + "=" * 70)


def main():
    # Load all triple datasets
    print("Loading triple datasets...")
    llm_bill = load_triples(LLM_BILL)
    llm_code = load_triples(LLM_CODE)
    spacy_bill = load_triples(SPACY_BILL)
    spacy_code = load_triples(SPACY_CODE)

    llm_all = llm_bill + llm_code
    spacy_all = spacy_bill + spacy_code

    # Compute metrics
    print("Computing metrics...")
    report = {
        "aggregate": compute_aggregate_metrics(llm_all, spacy_all),
        "fuzzy_metrics": compute_fuzzy_metrics(llm_all, spacy_all),
        "bill_comparison": compute_bill_comparison(llm_bill, spacy_bill),
        "bill_aggregate": compute_aggregate_metrics(llm_bill, spacy_bill),
        "code_aggregate": compute_aggregate_metrics(llm_code, spacy_code),
    }

    # Save report
    SPACY_DIR.mkdir(parents=True, exist_ok=True)
    with open(REPORT_OUT, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Report saved to: {REPORT_OUT}")

    # Print summary
    print_report(report)


if __name__ == "__main__":
    main()
