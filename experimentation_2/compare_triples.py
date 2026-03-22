"""3-way comparison: Pure LLM vs Pure spaCy vs Hybrid (spaCy-first + LLM-gap-fill)."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.settings import TRIPLES_DIR

# ── Paths ────────────────────────────────────────────────────────────────────
SPACY_DIR = PROJECT_ROOT / "experimentation" / "output"
HYBRID_DIR = Path(__file__).resolve().parent / "output"

DATASETS = {
    "llm": {
        "bill": TRIPLES_DIR / "bill_triples.json",
        "code": TRIPLES_DIR / "code_triples.json",
    },
    "spacy": {
        "bill": SPACY_DIR / "bill_triples_spacy.json",
        "code": SPACY_DIR / "code_triples_spacy.json",
    },
    "hybrid": {
        "bill": HYBRID_DIR / "bill_triples_hybrid.json",
        "code": HYBRID_DIR / "code_triples_hybrid.json",
    },
}

REPORT_OUT = HYBRID_DIR / "comparison_report.json"


def load_triples(path: Path):
    with open(path) as f:
        return [tuple(t) for t in json.load(f)]


def token_jaccard(a: str, b: str) -> float:
    tokens_a = set(a.lower().replace("_", " ").split())
    tokens_b = set(b.lower().replace("_", " ").split())
    if not tokens_a and not tokens_b:
        return 1.0
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)


def compute_metrics(triples_a, triples_b, name_a="A", name_b="B"):
    """Compute pairwise comparison metrics between two triple sets."""
    set_a = set(triples_a)
    set_b = set(triples_b)

    # Exact overlap
    exact_inter = set_a & set_b
    exact_union = set_a | set_b
    jaccard = len(exact_inter) / len(exact_union) if exact_union else 0.0

    # Source coverage
    src_a = set(t[0] for t in triples_a)
    src_b = set(t[0] for t in triples_b)

    # (source, relation) level
    sr_a = set((t[0], t[1]) for t in triples_a)
    sr_b = set((t[0], t[1]) for t in triples_b)
    sr_inter = sr_a & sr_b
    precision = len(sr_inter) / len(sr_b) if sr_b else 0.0
    recall = len(sr_inter) / len(sr_a) if sr_a else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

    # Fuzzy object matching on shared (source, relation) keys
    a_by_sr = defaultdict(list)
    for s, r, o in triples_a:
        a_by_sr[(s, r)].append(o)
    b_by_sr = defaultdict(list)
    for s, r, o in triples_b:
        b_by_sr[(s, r)].append(o)

    similarities = []
    fuzzy_matches = 0
    for key in sr_inter:
        for obj_a in a_by_sr[key]:
            best = max((token_jaccard(obj_a, obj_b) for obj_b in b_by_sr[key]), default=0.0)
            similarities.append(best)
            if best >= 0.5:
                fuzzy_matches += 1

    avg_sim = sum(similarities) / len(similarities) if similarities else 0.0

    # Relation distribution
    rel_a = dict(Counter(t[1] for t in triples_a))
    rel_b = dict(Counter(t[1] for t in triples_b))

    return {
        "total": {name_a: len(triples_a), name_b: len(triples_b)},
        "exact_overlap": {
            "intersection": len(exact_inter),
            "union": len(exact_union),
            "jaccard": round(jaccard, 4),
        },
        "source_coverage": {
            name_a: len(src_a),
            name_b: len(src_b),
            "shared": len(src_a & src_b),
            f"{name_a}_only": len(src_a - src_b),
            f"{name_b}_only": len(src_b - src_a),
        },
        "relation_level": {
            f"{name_a}_sr": len(sr_a),
            f"{name_b}_sr": len(sr_b),
            "shared_sr": len(sr_inter),
            f"precision_{name_b}_vs_{name_a}": round(precision, 4),
            f"recall_{name_b}_vs_{name_a}": round(recall, 4),
            "f1": round(f1, 4),
        },
        "fuzzy_object": {
            "comparisons": len(similarities),
            "fuzzy_matches_gt_0.5": fuzzy_matches,
            "fuzzy_rate": round(fuzzy_matches / len(similarities), 4) if similarities else 0.0,
            "avg_similarity": round(avg_sim, 4),
        },
        "relation_dist": {name_a: rel_a, name_b: rel_b},
    }


def bill_section_coverage(triples):
    """Count how many bill sections (SB543_*) have at least 1 triple."""
    bill_srcs = set(t[0] for t in triples if t[0].startswith("SB543_"))
    return bill_srcs


def print_report(report):
    print("\n" + "=" * 72)
    print("  3-WAY TRIPLE COMPARISON: Pure LLM vs Pure spaCy vs Hybrid")
    print("=" * 72)

    # ── Overview table ───────────────────────────────────────────────────
    overview = report["overview"]
    print("\n  OVERVIEW")
    print("  " + "-" * 55)
    print(f"  {'Metric':<30} {'LLM':>8} {'spaCy':>8} {'Hybrid':>8}")
    print(f"  {'Total triples':<30} {overview['llm']['total']:>8} {overview['spacy']['total']:>8} {overview['hybrid']['total']:>8}")
    print(f"  {'Bill triples':<30} {overview['llm']['bill']:>8} {overview['spacy']['bill']:>8} {overview['hybrid']['bill']:>8}")
    print(f"  {'Code triples':<30} {overview['llm']['code']:>8} {overview['spacy']['code']:>8} {overview['hybrid']['code']:>8}")
    print(f"  {'Source IDs covered':<30} {overview['llm']['sources']:>8} {overview['spacy']['sources']:>8} {overview['hybrid']['sources']:>8}")
    print(f"  {'Bill sections (of 10)':<30} {overview['llm']['bill_sections']:>8} {overview['spacy']['bill_sections']:>8} {overview['hybrid']['bill_sections']:>8}")

    # ── Pairwise comparisons ─────────────────────────────────────────────
    pairs = [
        ("hybrid_vs_llm", "Hybrid vs Pure LLM"),
        ("hybrid_vs_spacy", "Hybrid vs Pure spaCy"),
        ("llm_vs_spacy", "Pure LLM vs Pure spaCy"),
    ]
    for key, title in pairs:
        m = report[key]
        print(f"\n  {title}")
        print("  " + "-" * 55)
        names = list(m["total"].keys())
        print(f"  Triples: {names[0]}={m['total'][names[0]]}, {names[1]}={m['total'][names[1]]}")
        print(f"  Exact Jaccard:          {m['exact_overlap']['jaccard']:.4f}")
        rl = m["relation_level"]
        f1_key = "f1"
        print(f"  (src,rel) F1:           {rl[f1_key]:.4f}")
        fo = m["fuzzy_object"]
        print(f"  Fuzzy match rate:       {fo['fuzzy_rate']:.4f} (avg sim: {fo['avg_similarity']:.4f})")

    # ── Relation distribution ────────────────────────────────────────────
    print(f"\n  RELATION DISTRIBUTION")
    print("  " + "-" * 55)
    all_rels = sorted(
        set(overview["llm"]["rel_dist"].keys())
        | set(overview["spacy"]["rel_dist"].keys())
        | set(overview["hybrid"]["rel_dist"].keys())
    )
    print(f"  {'Relation':<20} {'LLM':>7} {'spaCy':>7} {'Hybrid':>7}")
    for rel in all_rels:
        l = overview["llm"]["rel_dist"].get(rel, 0)
        s = overview["spacy"]["rel_dist"].get(rel, 0)
        h = overview["hybrid"]["rel_dist"].get(rel, 0)
        print(f"  {rel:<20} {l:>7} {s:>7} {h:>7}")

    # ── Hybrid stats ─────────────────────────────────────────────────────
    if "hybrid_stats" in report:
        hs = report["hybrid_stats"]
        print(f"\n  HYBRID EFFICIENCY")
        print("  " + "-" * 55)
        print(f"  Bill: spaCy covered {hs['bill']['spacy_covered']}/{hs['bill']['total_sections']} sections, LLM needed for {hs['bill']['llm_needed']}")
        print(f"  Code: spaCy covered {hs['code']['spacy_covered']}/{hs['code']['total_sections']} sections, LLM needed for {hs['code']['llm_needed']}")
        combined = hs.get("combined", {})
        if combined:
            total_s = combined.get("total_sections", 0)
            llm_n = combined.get("llm_needed", 0)
            saved = round((1 - llm_n / total_s) * 100, 1) if total_s else 0
            print(f"  API calls saved:  {saved}% ({total_s - llm_n}/{total_s} handled by spaCy)")

    print("\n" + "=" * 72)


def main():
    # ── Load all datasets ────────────────────────────────────────────────
    print("Loading datasets...")
    data = {}
    for method, paths in DATASETS.items():
        data[method] = {
            "bill": load_triples(paths["bill"]),
            "code": load_triples(paths["code"]),
        }
        data[method]["all"] = data[method]["bill"] + data[method]["code"]

    # ── Overview ─────────────────────────────────────────────────────────
    overview = {}
    for method in ["llm", "spacy", "hybrid"]:
        d = data[method]
        all_t = d["all"]
        overview[method] = {
            "total": len(all_t),
            "bill": len(d["bill"]),
            "code": len(d["code"]),
            "sources": len(set(t[0] for t in all_t)),
            "bill_sections": len(bill_section_coverage(all_t)),
            "rel_dist": dict(Counter(t[1] for t in all_t)),
        }

    # ── Pairwise metrics ────────────────────────────────────────────────
    hybrid_vs_llm = compute_metrics(data["llm"]["all"], data["hybrid"]["all"], "llm", "hybrid")
    hybrid_vs_spacy = compute_metrics(data["spacy"]["all"], data["hybrid"]["all"], "spacy", "hybrid")
    llm_vs_spacy = compute_metrics(data["llm"]["all"], data["spacy"]["all"], "llm", "spacy")

    # ── Load hybrid stats if available ───────────────────────────────────
    hybrid_stats = None
    stats_path = HYBRID_DIR / "extraction_stats.json"
    if stats_path.exists():
        with open(stats_path) as f:
            hybrid_stats = json.load(f)

    # ── Build report ─────────────────────────────────────────────────────
    report = {
        "overview": overview,
        "hybrid_vs_llm": hybrid_vs_llm,
        "hybrid_vs_spacy": hybrid_vs_spacy,
        "llm_vs_spacy": llm_vs_spacy,
    }
    if hybrid_stats:
        report["hybrid_stats"] = hybrid_stats

    # ── Save ─────────────────────────────────────────────────────────────
    HYBRID_DIR.mkdir(parents=True, exist_ok=True)
    with open(REPORT_OUT, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Report saved to: {REPORT_OUT}")

    # ── Print ────────────────────────────────────────────────────────────
    print_report(report)


if __name__ == "__main__":
    main()
