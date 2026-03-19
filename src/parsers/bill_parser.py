"""Parse SB 543 bill text into BillProvision objects."""

import re
from pathlib import Path
from typing import List

from config.settings import BILL_PATH
from src.parsers.models import BillProvision


# ── Provision type detection patterns ────────────────────────────────────────
_PROHIBITION_PATTERNS = [
    r'\bshall\s+not\b',
    r'\bmay\s+not\b',
    r'\bis\s+prohibited\b',
    r'\bno\s+[\w\s]+shall\b',
    r'\bshall\s+not\s+impose\b',
    r'\bshall\s+not\s+require\b',
    r'\bshall\s+not\s+establish\b',
    r'\bshall\s+not\s+deny\b',
]

_MANDATE_PATTERNS = [
    r'\bshall\s+(?!not\b)\w+',
    r'\bmust\b',
    r'\bis\s+required\s+to\b',
    r'\bshall\s+approve\b',
    r'\bshall\s+determine\b',
    r'\bshall\s+submit\b',
    r'\bministerially\b',
]

_PREEMPTION_PATTERNS = [
    r'\bnotwithstanding\b',
    r'\bsupersedes\b',
    r'\bregardless\s+of\s+any\s+local\b',
    r'\bnull\s+and\s+void\b',
    r'\bshall\s+be\s+deemed\b',
]

_DEFINITION_PATTERNS = [
    r'\bmeans\b',
    r'\bis\s+defined\s+as\b',
    r'\bfor\s+purposes\s+of\s+this\b',
]

_FINDING_PATTERNS = [
    r'\bthe\s+legislature\s+(?:finds|intends)\b',
    r'\bit\s+is\s+the\s+intent\b',
    r'\blegislature\s+intends\b',
]

# ── Keyword extraction patterns ──────────────────────────────────────────────
_KEYWORD_PATTERNS = {
    "adu": r'\b(?:adu|accessory\s+dwelling\s+unit)\b',
    "jadu": r'\b(?:jadu|junior\s+accessory\s+dwelling)\b',
    "impact_fee": r'\b(?:impact\s+fee|development\s+fee)\b',
    "ministerial": r'\bministerial(?:ly)?\b',
    "sprinkler": r'\b(?:fire\s+)?sprinkler\b',
    "parking": r'\bparking\b',
    "setback": r'\bsetback\b',
    "height": r'\bheight\b',
    "permit": r'\bpermit\b',
    "discretionary": r'\bdiscretionary\b',
    "rental": r'\brental\b',
    "utility": r'\butility\b',
    "ordinance": r'\bordinance\b',
    "square_feet": r'\bsquare\s+feet\b',
    "unpermitted": r'\bunpermitted\b',
}


def _classify_provision(text: str) -> str:
    """Classify a provision by its dominant obligation type."""
    text_lower = text.lower()

    # Check in order of specificity: FINDING first (legislative intent),
    # then DEFINITION, then PROHIBITION (before MANDATE since "shall not"
    # contains "shall"), then PREEMPTION, then MANDATE
    for pattern in _FINDING_PATTERNS:
        if re.search(pattern, text_lower):
            return "FINDING"

    for pattern in _DEFINITION_PATTERNS:
        if re.search(pattern, text_lower):
            # Only classify as DEFINITION if the section is primarily definitional
            # (check if "means" appears in the first 200 chars)
            if re.search(pattern, text_lower[:300]):
                return "DEFINITION"

    # Count prohibition vs mandate signals
    prohibition_count = sum(
        1 for p in _PROHIBITION_PATTERNS if re.search(p, text_lower)
    )
    mandate_count = sum(
        1 for p in _MANDATE_PATTERNS if re.search(p, text_lower)
    )
    preemption_count = sum(
        1 for p in _PREEMPTION_PATTERNS if re.search(p, text_lower)
    )

    # Preemption overrides if strong signals present
    if preemption_count >= 2:
        return "PREEMPTION"

    # Prohibition wins if it has dedicated signals
    if prohibition_count > 0:
        return "PROHIBITION"

    # Mandate as default operative type
    if mandate_count > 0:
        return "MANDATE"

    if preemption_count > 0:
        return "PREEMPTION"

    return "FINDING"


def _extract_keywords(text: str) -> List[str]:
    """Extract domain keywords from provision text."""
    text_lower = text.lower()
    keywords = []
    for kw, pattern in _KEYWORD_PATTERNS.items():
        if re.search(pattern, text_lower):
            keywords.append(kw)
    return keywords


def _extract_gov_code_section(header: str) -> str:
    """Extract Government Code section number from section header."""
    m = re.search(r'Government\s+Code\s+Section\s+([\d.]+)', header)
    if m:
        return m.group(1)
    m = re.search(r'Section\s+(66\d+(?:\.\d+)?)', header)
    if m:
        return m.group(1)
    return ""


def parse_bill(filepath: Path = None) -> List[BillProvision]:
    """
    Parse SB 543 bill text into structured BillProvision objects.

    Returns a list of BillProvision objects, one per section.
    """
    if filepath is None:
        filepath = BILL_PATH

    text = filepath.read_text(encoding="utf-8")

    # Split on section boundaries
    # Pattern: line starting with "SECTION" or a line of "===" followed by
    # "SECTION X"
    section_blocks = re.split(
        r'={10,}\n\s*SECTION\s+(\d+)',
        text
    )

    # First block is the header (bill metadata)
    header_block = section_blocks[0]

    provisions = []

    # section_blocks after split: [header, num1, body1, num2, body2, ...]
    for i in range(1, len(section_blocks) - 1, 2):
        sec_num = section_blocks[i].strip()
        sec_body = section_blocks[i + 1].strip()

        # Extract the section header line (contains Gov Code reference)
        header_line = ""
        body_lines = sec_body.split("\n")
        if body_lines:
            header_line = body_lines[0].strip()

        # Remove the header separator
        sec_body = re.sub(r'^={10,}', '', sec_body).strip()

        gov_code = _extract_gov_code_section(header_line)

        # Build full text for classification
        full_text = sec_body

        # Classify
        provision_type = _classify_provision(full_text)

        # Extract keywords
        keywords = _extract_keywords(full_text)

        # Build provision ID
        provision_id = f"SB543_SEC{sec_num}"

        provision = BillProvision(
            id=provision_id,
            bill="SB 543",
            section_ref=f"Section {sec_num}",
            type=provision_type,
            text=full_text,
            keywords=keywords,
            gov_code_section=gov_code,
        )
        provisions.append(provision)

    return provisions
