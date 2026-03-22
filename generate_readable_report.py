"""Generate a human-readable compliance report from the JSON pipeline output."""

import json
from pathlib import Path
from collections import defaultdict

REPORT_JSON = Path("results/compliance_report.json")
OUTPUT_MD = Path("results/compliance_report.md")


def load_report():
    with open(REPORT_JSON) as f:
        return json.load(f)


def truncate(text: str, max_len: int = 300) -> str:
    text = text.strip().replace("\n", " ").replace("  ", " ")
    if len(text) <= max_len:
        return text
    return text[:max_len].rsplit(" ", 1)[0] + "..."


def format_finding(f: dict, verbose: bool = True) -> str:
    lines = []
    bill_ref = f["bill_provision"]["ref"]
    code_ref = f["code_section"]["ref"]
    code_title = f["code_section"].get("title", "")
    confidence = f["confidence"]
    url = f["code_section"].get("url", "")

    lines.append(f"### {f['id']}: {bill_ref} vs {code_ref}")
    lines.append("")
    lines.append(f"- **Confidence:** {confidence}")
    if code_title and code_title != code_ref:
        lines.append(f"- **Code Section Title:** {code_title}")
    if url:
        lines.append(f"- **Municipal Code Link:** [View]({url})")

    # Reasoning
    reasoning = f.get("reasoning", "")
    if reasoning:
        if verbose:
            lines.append("")
            lines.append("**Analysis:**")
            lines.append("")
            # Format numbered points as a readable block
            lines.append(reasoning.strip())
        else:
            lines.append(f"- **Summary:** {truncate(reasoning)}")

    # Remediation
    remediation = f.get("remediation", "")
    if remediation:
        lines.append("")
        lines.append(f"**Recommended Remediation:** {remediation.strip()}")

    lines.append("")
    return "\n".join(lines)


def build_conflict_theme_summary(findings: list) -> str:
    """Group HARD_CONFLICT findings by thematic area."""
    themes = defaultdict(list)

    import re
    # Extract the first "Section N" from the bill ref to classify
    sec_pattern = re.compile(r"section\s+(\d+)", re.IGNORECASE)
    gc_patterns = {
        "66317": 3, "66320": 4, "66321": 5, "66323": 6,
        "66311.5": 7, "66311.7": 9, "66333.5": 10,
        "66335.5": 12, "66335": 11, "66339.5": 13,
    }
    theme_names = {
        3: "ADU Ministerial Permit Process (Section 3 / GC 66317)",
        4: "ADU Processing Without Ordinance (Section 4 / GC 66320)",
        5: "ADU Development Standards (Section 5 / GC 66321)",
        6: "ADU/JADU Ministerial Approval Criteria (Section 6 / GC 66323)",
        7: "Impact Fee Restrictions (Section 7 / GC 66311.5)",
        9: "Unpermitted ADU/JADU Protections (Section 9 / GC 66311.7)",
        10: "JADU Ordinance State Oversight (Section 10 / GC 66333.5)",
        11: "JADU Ministerial Permit Process (Section 11 / GC 66335)",
        12: "JADU Processing Without Ordinance (Section 12 / GC 66335.5)",
        13: "JADU Preemption (Section 13 / GC 66339.5)",
    }

    for f in findings:
        bill_ref = f["bill_provision"]["ref"]
        ref_lower = bill_ref.lower()

        # Try to extract section number first
        sec_match = sec_pattern.search(ref_lower)
        sec_num = int(sec_match.group(1)) if sec_match else None

        # If no section number, try GC code (check longer codes first)
        if sec_num is None:
            for gc_code, gc_sec in sorted(gc_patterns.items(), key=lambda x: -len(x[0])):
                if gc_code in ref_lower:
                    sec_num = gc_sec
                    break

        theme = theme_names.get(sec_num, "Other")
        themes[theme].append(f)

    lines = []
    for theme, findings_list in themes.items():
        code_refs = [f["code_section"]["ref"] for f in findings_list]
        ids = [f["id"] for f in findings_list]
        lines.append(f"- **{theme}** ({len(findings_list)} conflicts)")
        lines.append(f"  - Findings: {', '.join(ids)}")
        lines.append(f"  - Affected code sections: {', '.join(code_refs)}")
    return "\n".join(lines)


def main():
    report = load_report()
    meta = report["meta"]
    summary = report["summary"]
    findings = report["findings"]

    # Group by classification
    grouped = defaultdict(list)
    for f in findings:
        grouped[f["classification"]].append(f)

    # Count API errors in AMBIGUOUS
    api_errors = [f for f in grouped.get("AMBIGUOUS", []) if f["confidence"] == 0.0]

    lines = []

    # ── Title ──────────────────────────────────────────────────────────────
    lines.append(f"# Compliance Analysis Report")
    lines.append(f"## {meta['bill']} vs. {meta['municipality']} Municipal Code")
    lines.append("")
    lines.append(f"**Analysis Date:** {meta['analysis_date']}")
    lines.append(f"**Pipeline Version:** {meta['pipeline_version']}")
    lines.append(f"**Total Findings:** {meta['total_findings']}")
    lines.append("")

    # ── Executive Summary ──────────────────────────────────────────────────
    lines.append("---")
    lines.append("")
    lines.append("## Executive Summary")
    lines.append("")
    lines.append(
        f"This report identifies **{summary['conflict_count']} conflicts** "
        f"({summary['counts_by_classification']['HARD_CONFLICT']} hard, "
        f"{summary['counts_by_classification']['SOFT_CONFLICT']} soft) "
        f"between California Senate Bill 543 (SB 543) and the City of "
        f"Mountain View's municipal code. SB 543 establishes statewide "
        f"standards for Accessory Dwelling Units (ADUs) and Junior Accessory "
        f"Dwelling Units (JADUs), mandating ministerial approval processes, "
        f"prohibiting discretionary review, setting development standard "
        f"minimums, restricting fees, and providing protections for "
        f"unpermitted units."
    )
    lines.append("")
    lines.append(
        f"The analysis also identified {summary['counts_by_classification']['AMBIGUOUS']} "
        f"ambiguous findings (including {len(api_errors)} classification failures), "
        f"{summary['counts_by_classification']['PARTIAL_COMPLIANCE']} partial compliance "
        f"findings, and {summary['counts_by_classification']['FULL_COMPLIANCE']} sections "
        f"in full compliance."
    )
    lines.append("")

    # ── Summary Table ──────────────────────────────────────────────────────
    lines.append("### Classification Breakdown")
    lines.append("")
    lines.append("| Classification | Count | Description |")
    lines.append("|---|---|---|")
    lines.append(f"| HARD_CONFLICT | {summary['counts_by_classification']['HARD_CONFLICT']} | Direct contradiction — code explicitly violates bill mandate |")
    lines.append(f"| SOFT_CONFLICT | {summary['counts_by_classification']['SOFT_CONFLICT']} | Indirect or conditional conflict — code may violate depending on application |")
    lines.append(f"| AMBIGUOUS | {summary['counts_by_classification']['AMBIGUOUS']} | Insufficient information or unclear applicability |")
    lines.append(f"| PARTIAL_COMPLIANCE | {summary['counts_by_classification']['PARTIAL_COMPLIANCE']} | Code addresses some but not all bill requirements |")
    lines.append(f"| FULL_COMPLIANCE | {summary['counts_by_classification']['FULL_COMPLIANCE']} | No conflict — code section is compatible with bill provision |")
    lines.append(f"| **TOTAL** | **{summary['total_pairs_analyzed']}** | |")
    lines.append("")

    # ── Key Conflict Themes ────────────────────────────────────────────────
    lines.append("---")
    lines.append("")
    lines.append("## Key Conflict Themes")
    lines.append("")
    hard_conflicts = grouped.get("HARD_CONFLICT", [])
    lines.append(build_conflict_theme_summary(hard_conflicts))
    lines.append("")

    # ── Hard Conflicts (detailed) ──────────────────────────────────────────
    lines.append("---")
    lines.append("")
    lines.append(f"## Hard Conflicts ({len(hard_conflicts)} findings)")
    lines.append("")
    lines.append(
        "These represent direct, measurable contradictions between SB 543 mandates "
        "and Mountain View municipal code provisions. Each requires code amendment "
        "to achieve compliance."
    )
    lines.append("")
    for f in hard_conflicts:
        lines.append(format_finding(f, verbose=True))

    # ── Soft Conflicts ─────────────────────────────────────────────────────
    soft_conflicts = grouped.get("SOFT_CONFLICT", [])
    lines.append("---")
    lines.append("")
    lines.append(f"## Soft Conflicts ({len(soft_conflicts)} findings)")
    lines.append("")
    lines.append(
        "These represent indirect or conditional conflicts where the code may "
        "violate bill requirements depending on how provisions are applied."
    )
    lines.append("")
    for f in soft_conflicts:
        lines.append(format_finding(f, verbose=True))

    # ── Ambiguous ──────────────────────────────────────────────────────────
    ambiguous = grouped.get("AMBIGUOUS", [])
    lines.append("---")
    lines.append("")
    lines.append(f"## Ambiguous Findings ({len(ambiguous)} findings)")
    lines.append("")
    if api_errors:
        lines.append(
            f"*Note: {len(api_errors)} findings in this category failed "
            f"classification due to API errors and should be re-evaluated.*"
        )
        lines.append("")
    for f in ambiguous:
        lines.append(format_finding(f, verbose=False))

    # ── Partial Compliance ─────────────────────────────────────────────────
    partial = grouped.get("PARTIAL_COMPLIANCE", [])
    lines.append("---")
    lines.append("")
    lines.append(f"## Partial Compliance ({len(partial)} findings)")
    lines.append("")
    lines.append(
        "Code sections that address some but not all requirements of the "
        "corresponding bill provision."
    )
    lines.append("")
    for f in partial:
        lines.append(format_finding(f, verbose=True))

    # ── Full Compliance ────────────────────────────────────────────────────
    full = grouped.get("FULL_COMPLIANCE", [])
    lines.append("---")
    lines.append("")
    lines.append(f"## Full Compliance ({len(full)} findings)")
    lines.append("")
    lines.append(
        "Code sections determined to be compatible with the corresponding bill "
        "provision. Listed in summary form."
    )
    lines.append("")
    lines.append("| ID | Bill Provision | Code Section | Confidence |")
    lines.append("|---|---|---|---|")
    for f in full:
        lines.append(
            f"| {f['id']} | {f['bill_provision']['ref']} | {f['code_section']['ref']} | {f['confidence']} |"
        )
    lines.append("")

    # ── Methodology ────────────────────────────────────────────────────────
    lines.append("---")
    lines.append("")
    lines.append("## Methodology")
    lines.append("")
    lines.append("This report was generated by an automated 8-stage pipeline:")
    lines.append("")
    lines.append("1. **Parse** — Extract structured sections from SB 543 bill text and Mountain View municipal code (XLSX)")
    lines.append("2. **Extract Triples** — LLM-based extraction of legal relation triples (subject, relation, object) using Claude Haiku 4.5")
    lines.append("3. **Build Knowledge Graph** — Construct a knowledge graph from extracted triples with concept normalization")
    lines.append("4. **Hybrid Retrieval** — BM25 + dense semantic + KG-path retrieval to find potentially conflicting (bill, code) pairs")
    lines.append("5. **Cross-Encoder Reranking** — Rerank candidate pairs using cross-encoder relevance scoring")
    lines.append("6. **Conflict Pre-Detection** — Structural conflict detection using KG patterns (opposing relations, threshold violations)")
    lines.append("7. **NLI Classification** — Natural Language Inference via LLM to classify each pair into 5 categories")
    lines.append("8. **Report Generation** — Structured compliance report with reasoning and remediation suggestions")
    lines.append("")
    lines.append("### Pipeline Statistics")
    lines.append("")
    lines.append("- **Bill triples extracted:** 148 (from 10 bill sections)")
    lines.append("- **Code triples extracted:** 8,384 (from 1,082 code sections)")
    lines.append("- **Knowledge graph:** 9,048 nodes, 8,408 edges")
    lines.append("- **Candidate pairs evaluated:** 120")
    lines.append("")

    # ── Limitations ────────────────────────────────────────────────────────
    lines.append("### Limitations")
    lines.append("")
    lines.append("- 5 of 17 ambiguous findings failed classification due to API errors and should be re-evaluated")
    lines.append("- NLI classification confidence scores are model-generated and not calibrated against human judgments")
    lines.append("- The pipeline evaluates text-level conflict; it does not account for judicial interpretation or administrative guidance")
    lines.append("- Code sections matched via retrieval may not be the most relevant — some conflicts could be missed if retrieval failed to surface them")
    lines.append("")

    # Write
    OUTPUT_MD.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_MD, "w") as f:
        f.write("\n".join(lines))
    print(f"Report written to {OUTPUT_MD} ({len(lines)} lines)")


if __name__ == "__main__":
    main()
