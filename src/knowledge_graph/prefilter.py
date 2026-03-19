"""Pre-filter municipal code sections relevant to the bill for triple extraction."""

import re
from typing import List

from config.settings import PREFILTER_KEYWORDS
from src.parsers.models import MunicipalSection


def prefilter_sections(
    sections: List[MunicipalSection],
    keywords: List[str] = None,
    include_domains: List[str] = None,
) -> List[MunicipalSection]:
    """
    Select municipal code sections likely relevant to the bill.

    Uses keyword matching against content + title + subtitle.
    Also includes all sections from specified domains.

    Args:
        sections: All parsed municipal code sections
        keywords: Keywords to search for (default: PREFILTER_KEYWORDS)
        include_domains: Always include sections from these domains

    Returns:
        Filtered list of relevant MunicipalSection objects
    """
    if keywords is None:
        keywords = PREFILTER_KEYWORDS
    if include_domains is None:
        include_domains = []

    # Build regex patterns (case-insensitive)
    patterns = [re.compile(re.escape(kw), re.IGNORECASE) for kw in keywords]

    relevant = []
    seen_ids = set()

    for sec in sections:
        if sec.id in seen_ids:
            continue

        # Check domain inclusion
        if sec.domain in include_domains:
            relevant.append(sec)
            seen_ids.add(sec.id)
            continue

        # Check keyword match in content, title, or subtitle
        searchable = f"{sec.title} {sec.subtitle} {sec.content}"
        for pattern in patterns:
            if pattern.search(searchable):
                relevant.append(sec)
                seen_ids.add(sec.id)
                break

    return relevant
