"""Rule-based triple extraction using spaCy sentence segmentation + regex patterns."""

import re
import logging
from typing import List, Tuple

import spacy

from config.relations import LEGAL_RELATIONS
from src.knowledge_graph import normalize_concept

logger = logging.getLogger(__name__)

Triple = Tuple[str, str, str]

# Load spaCy model once at module level
_nlp = None


def _get_nlp():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load("en_core_web_sm")
    return _nlp


# ── Regex patterns: ordered most-specific first ─────────────────────────────
# Each entry: (compiled_regex, relation_type, group_index_for_object)
# group_index_for_object: which capture group contains the object text (0 = use text after match)

_PATTERNS = [
    # --- OVERRIDES (check before EXEMPTS since "notwithstanding" overlaps) ---
    (re.compile(
        r"\b(?:notwithstanding\s+any(?:\s+other)?|supersede[sd]?|preempt[sd]?)\b\s*(.{5,})",
        re.IGNORECASE,
    ), "OVERRIDES", 1),

    # --- PROHIBITS (negated forms — must come before REQUIRES/PERMITS) ---
    (re.compile(
        r"\b(?:shall\s+not|may\s+not|must\s+not|is\s+prohibited\s+from|"
        r"are\s+prohibited\s+from|no\s+person\s+shall|"
        r"shall\s+be\s+prohibited|is\s+not\s+permitted|"
        r"are\s+not\s+permitted|shall\s+not\s+be\s+required)\b\s*(.{5,})",
        re.IGNORECASE,
    ), "PROHIBITS", 1),

    # --- EXEMPTS ---
    (re.compile(
        r"\b(?:is\s+exempt\s+from|are\s+exempt\s+from|"
        r"shall\s+be\s+exempt\s+from|"
        r"does\s+not\s+apply\s+to|do\s+not\s+apply\s+to|"
        r"shall\s+not\s+be\s+subject\s+to)\b\s*(.{5,})",
        re.IGNORECASE,
    ), "EXEMPTS", 1),

    # --- DEFINES ---
    (re.compile(
        r"\b(?:means|is\s+defined\s+as|shall\s+mean|refers\s+to|"
        r"has\s+the\s+meaning)\b\s*(.{5,})",
        re.IGNORECASE,
    ), "DEFINES", 1),

    # --- CAPS_AT (numeric limits) ---
    (re.compile(
        r"\b(?:shall\s+not\s+exceed|may\s+not\s+exceed|not\s+(?:to\s+)?exceed|"
        r"maximum\s+(?:of\s+)?|no\s+more\s+than|"
        r"limited\s+to|capped?\s+at|"
        r"within\s+)\s*(\d[\d,./]*\s*(?:days?|feet|foot|ft|square\s+feet|sq\.?\s*ft\.?|"
        r"inches?|percent|%|hours?|months?|years?|units?|spaces?|stories|storeys|"
        r"business\s+days?|calendar\s+days?))",
        re.IGNORECASE,
    ), "CAPS_AT", 1),

    # --- APPLIES_TO ---
    (re.compile(
        r"\b(?:applies\s+to|applicable\s+to|governs|"
        r"shall\s+apply\s+to|this\s+(?:section|chapter|article)\s+applies\s+to)\b\s*(.{5,})",
        re.IGNORECASE,
    ), "APPLIES_TO", 1),

    # --- PERMITS ---
    (re.compile(
        r"\b(?:is\s+permitted|are\s+permitted|may\s+be\s+permitted|"
        r"is\s+authorized\s+to|are\s+authorized\s+to|"
        r"is\s+allowed|are\s+allowed)\b\s*(.{5,})",
        re.IGNORECASE,
    ), "PERMITS", 1),

    # --- REQUIRES (broad — must come after negated forms) ---
    (re.compile(
        r"\b(?:shall\b|must\b|is\s+required\s+to|are\s+required\s+to|"
        r"shall\s+be\s+required\s+to|shall\s+provide|shall\s+comply|"
        r"shall\s+submit|shall\s+obtain|shall\s+include|"
        r"shall\s+maintain|shall\s+ensure)\s+(.{5,})",
        re.IGNORECASE,
    ), "REQUIRES", 1),

    # --- PERMITS (standalone "may" — last resort, very broad) ---
    (re.compile(
        r"\bmay\b\s+(.{5,})",
        re.IGNORECASE,
    ), "PERMITS", 1),
]


# Stopwords to strip from the front of extracted objects
_LEADING_STRIP = re.compile(
    r"^(?:to\s+|that\s+|the\s+|a\s+|an\s+|any\s+|all\s+|such\s+|each\s+)+",
    re.IGNORECASE,
)

# Strip trailing partial clauses and references
_TRAILING_STRIP = re.compile(
    r"\s*(?:;|\.(?:\s|$)|\bas\s+(?:set\s+forth|provided|defined|described|specified)\b).*$",
    re.IGNORECASE,
)


def _clean_object(raw: str) -> str:
    """Clean and normalize an extracted object string into snake_case concept."""
    text = raw.strip()
    # Remove leading stopwords
    text = _LEADING_STRIP.sub("", text)
    # Truncate at sentence boundary or semicolon
    text = _TRAILING_STRIP.sub("", text)
    # Truncate to reasonable length (before normalization)
    if len(text) > 120:
        # Try to cut at a word boundary
        text = text[:120].rsplit(" ", 1)[0]
    text = text.strip(" ,;:.")
    if not text:
        return ""
    # Use the project's concept normalizer (snake_case + synonym mapping)
    return normalize_concept(text)


def extract_triples(text: str, source_id: str) -> List[Triple]:
    """
    Extract triples from a single legal text section using regex + spaCy.

    Args:
        text: The legal text content
        source_id: Section identifier (e.g., "SB543_SEC4", "SEC_36.12.80")

    Returns:
        List of (subject, relation, object) tuples
    """
    nlp = _get_nlp()
    doc = nlp(text)

    triples = []
    seen = set()  # deduplicate (relation, object) pairs per source

    for sent in doc.sents:
        sent_text = sent.text.strip()
        if len(sent_text) < 10:
            continue

        for pattern, relation, group_idx in _PATTERNS:
            match = pattern.search(sent_text)
            if match:
                raw_object = match.group(group_idx)
                obj = _clean_object(raw_object)
                if not obj or len(obj) < 3:
                    continue

                # For CAPS_AT, format as metric:value
                if relation == "CAPS_AT":
                    obj = obj.replace(" ", "_")

                key = (relation, obj)
                if key not in seen:
                    seen.add(key)
                    triples.append((source_id, relation, obj))
                break  # first match wins per sentence

    return triples


def extract_batch(texts: List[dict]) -> List[dict]:
    """
    Extract triples from a batch of texts.

    Each item in texts: {"text": str, "source_id": str}
    Returns list of {"source_id": str, "triples": [(s, r, o), ...]}
    """
    results = []
    for item in texts:
        triples = extract_triples(item["text"], item["source_id"])
        results.append({
            "source_id": item["source_id"],
            "triples": triples,
        })
    return results
