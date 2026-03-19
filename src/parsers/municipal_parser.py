"""Parse Mountain View municipal code xlsx into MunicipalSection objects."""

import re
from pathlib import Path
from typing import List

import pandas as pd

from config.settings import MUNICIPAL_CODE_PATH, CHAPTER_DOMAIN_MAP
from src.parsers.models import MunicipalSection


def _extract_section_id(title: str, node_id: str) -> str:
    """Extract a clean section ID from the title or node ID."""
    # Try to extract from title first: "SEC. 36.12.80." → "SEC_36.12.80"
    m = re.search(r'SEC\.?\s*([\d]+\.[\d.]+)', title)
    if m:
        return f"SEC_{m.group(1).rstrip('.')}"

    # Try "Section X" format
    m = re.search(r'Section\s+([\d]+[A-Za-z]?)', title)
    if m:
        return f"SEC_{m.group(1)}"

    # Fallback: derive from NodeId
    parts = node_id.split("_")
    for part in reversed(parts):
        m = re.match(r'S([\d]+\.[\d.]+)', part)
        if m:
            return f"SEC_{m.group(1).rstrip('.')}"

    # Last resort: sanitize the node_id itself
    return re.sub(r'[^A-Za-z0-9_.]', '_', node_id)[:60]


def _extract_chapter(node_id: str, title: str) -> str:
    """Extract chapter number from NodeId or title."""
    # Look for CH{number} pattern in NodeId
    m = re.search(r'CH(\d+)', node_id, re.IGNORECASE)
    if m:
        return m.group(1)

    # Look for "Chapter X" or "CHAPTER X" in title
    m = re.search(r'[Cc]hapter\s+(\d+)', title)
    if m:
        return m.group(1)

    # Extract from section number: "SEC. 36.12.80" → chapter "36"
    m = re.search(r'SEC\.?\s*(\d+)\.', title)
    if m:
        return m.group(1)

    return ""


def _extract_division(node_id: str) -> str:
    """Extract division number from NodeId."""
    m = re.search(r'DIV(\d+)', node_id, re.IGNORECASE)
    if m:
        return m.group(1)
    return ""


def _assign_domain(chapter: str) -> str:
    """Assign domain tag based on chapter number."""
    return CHAPTER_DOMAIN_MAP.get(chapter, "other")


def parse_municipal_code(filepath: Path = None) -> List[MunicipalSection]:
    """
    Parse the Mountain View municipal code xlsx into structured objects.

    Returns a list of MunicipalSection objects with non-empty content.
    """
    if filepath is None:
        filepath = MUNICIPAL_CODE_PATH

    # Row 0 is blank, Row 1 has real headers (Url, NodeId, Title, Subtitle, Content)
    df = pd.read_excel(filepath, engine="openpyxl", header=1)

    # Normalize column names
    df.columns = df.columns.str.strip()

    # Drop rows with empty content
    df = df.dropna(subset=["Content"])
    df = df[df["Content"].astype(str).str.strip() != ""]
    df = df[df["Content"].astype(str).str.strip() != "nan"]

    sections = []
    for _, row in df.iterrows():
        title = str(row.get("Title", "")).strip()
        subtitle = str(row.get("Subtitle", "")).strip()
        content = str(row.get("Content", "")).strip()
        url = str(row.get("Url", "")).strip()
        node_id = str(row.get("NodeId", "")).strip()

        if not content:
            continue

        chapter = _extract_chapter(node_id, title)
        division = _extract_division(node_id)
        section_id = _extract_section_id(title, node_id)
        domain = _assign_domain(chapter)

        section = MunicipalSection(
            id=section_id,
            title=title,
            subtitle=subtitle,
            chapter=chapter,
            division=division,
            domain=domain,
            content=content,
            url=url,
            word_count=len(content.split()),
        )
        sections.append(section)

    return sections
