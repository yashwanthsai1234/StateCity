"""Stage 8: Compliance report generation from classified verdicts."""

import json
import logging
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional

from config.settings import CLASSIFICATION_LABELS, RESULTS_DIR

logger = logging.getLogger(__name__)

LABEL_SEVERITY_ORDER = {
    "HARD_CONFLICT": 0,
    "SOFT_CONFLICT": 1,
    "AMBIGUOUS": 2,
    "PARTIAL_COMPLIANCE": 3,
    "FULL_COMPLIANCE": 4,
}


class ReportGenerator:
    """Build a structured JSON compliance report from verdict dicts."""

    def __init__(
        self,
        bill_name: str = "SB 543",
        municipality: str = "Mountain View, CA",
        provisions: Optional[List] = None,
        sections: Optional[List] = None,
    ):
        self.bill_name = bill_name
        self.municipality = municipality
        self._provisions = {p.id: p for p in provisions} if provisions else {}
        self._sections = {s.id: s for s in sections} if sections else {}

    def generate(
        self,
        verdicts: List[Dict],
        output_path: Optional[Path] = None,
        total_cost: float = 0.0,
        executive_summary: str = "",
    ) -> Dict:
        """
        Generate a compliance report from verdict dicts.

        Args:
            verdicts: List of verdict dicts from NLI classifier
            output_path: Where to write the JSON report (default: RESULTS_DIR)
            total_cost: Estimated total API cost
            executive_summary: Optional LLM-generated summary

        Returns:
            The report dict
        """
        if output_path is None:
            output_path = RESULTS_DIR / "compliance_report.json"

        # Sort by severity (conflicts first)
        sorted_verdicts = sorted(
            verdicts,
            key=lambda v: LABEL_SEVERITY_ORDER.get(v.get("classification", ""), 99),
        )

        findings = []
        for i, verdict in enumerate(sorted_verdicts, start=1):
            finding = self._build_finding(i, verdict)
            findings.append(finding)

        summary = self._build_summary(verdicts)
        meta = self._build_meta(verdicts, total_cost)

        report = {
            "meta": meta,
            "summary": summary,
            "findings": findings,
        }
        if executive_summary:
            report["executive_summary"] = executive_summary

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(report, f, indent=2, default=str)

        logger.info(
            f"Report written to {output_path} with {len(findings)} findings"
        )
        return report

    def _build_meta(self, verdicts: List[Dict], total_cost: float) -> Dict:
        return {
            "bill": self.bill_name,
            "municipality": self.municipality,
            "analysis_date": str(date.today()),
            "total_findings": len(verdicts),
            "total_cost": round(total_cost, 4),
            "pipeline_version": "1.0.0",
        }

    def _build_summary(self, verdicts: List[Dict]) -> Dict:
        counts = {label: 0 for label in CLASSIFICATION_LABELS}
        for v in verdicts:
            label = v.get("classification", "")
            if label in counts:
                counts[label] += 1

        conflict_count = counts["HARD_CONFLICT"] + counts["SOFT_CONFLICT"]
        return {
            "total_pairs_analyzed": len(verdicts),
            "conflict_count": conflict_count,
            "counts_by_classification": counts,
        }

    def _build_finding(self, index: int, verdict: Dict) -> Dict:
        finding_id = f"F-{index:03d}"
        prov_id = verdict.get("provision_id", "")
        sec_id = verdict.get("section_id", "")

        # Try to enrich from parsed objects
        provision_obj = self._provisions.get(prov_id)
        section_obj = self._sections.get(sec_id)

        bill_provision = {
            "ref": verdict.get("bill_ref", prov_id),
            "text": verdict.get("provision_text", ""),
            "type": getattr(provision_obj, "type", "") if provision_obj else "",
        }
        if provision_obj and not bill_provision["text"]:
            bill_provision["text"] = provision_obj.text

        code_section = {
            "ref": verdict.get("code_ref", sec_id),
            "title": verdict.get("section_title", ""),
            "text": verdict.get("section_text", ""),
            "url": getattr(section_obj, "url", "") if section_obj else "",
        }
        if section_obj:
            if not code_section["title"]:
                code_section["title"] = getattr(section_obj, "title", "")
            if not code_section["text"]:
                code_section["text"] = getattr(section_obj, "content", "")
            if not code_section["url"]:
                code_section["url"] = getattr(section_obj, "url", "")

        # Build KG evidence
        bill_triples = verdict.get("bill_triples", [])
        code_triples = verdict.get("code_triples", [])
        flags = verdict.get("conflict_flags", [])

        structural_flag = None
        if flags:
            structural_flag = "; ".join(
                f"{f['type']}: {f['detail']}" for f in flags
            )

        kg_evidence = {
            "bill_triples": bill_triples,
            "code_triples": code_triples,
            "structural_flag": structural_flag,
        }

        return {
            "id": finding_id,
            "classification": verdict.get("classification", ""),
            "confidence": verdict.get("confidence", 0.0),
            "bill_provision": bill_provision,
            "code_section": code_section,
            "kg_evidence": kg_evidence,
            "reasoning": verdict.get("reasoning", ""),
            "remediation": verdict.get("remediation", ""),
        }
