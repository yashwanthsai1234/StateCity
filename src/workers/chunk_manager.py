"""Split input texts into worker chunks and merge outputs."""

import json
import logging
from pathlib import Path
from typing import List

logger = logging.getLogger(__name__)


def split_into_chunks(items: List[dict], num_chunks: int) -> List[List[dict]]:
    """
    Split items into N chunks using round-robin distribution.

    Each item: {"text": str, "source_id": str}
    Returns list of N chunks, each a list of items.
    """
    chunks = [[] for _ in range(num_chunks)]
    for i, item in enumerate(items):
        chunks[i % num_chunks].append(item)
    return chunks


def write_chunks(chunks: List[List[dict]], output_dir: Path) -> List[Path]:
    """Write each chunk to a JSON file. Returns paths to chunk files."""
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, chunk in enumerate(chunks):
        path = output_dir / f"chunk_{i:03d}.json"
        path.write_text(json.dumps(chunk, indent=2))
        paths.append(path)
    return paths


def merge_outputs(output_dir: Path) -> List[dict]:
    """
    Merge all worker output JSON files from a directory.

    Each output file is a list of {"source_id": str, "triples": [...]}
    Returns combined list.
    """
    merged = []
    for path in sorted(output_dir.glob("output_*.json")):
        try:
            data = json.loads(path.read_text())
            if isinstance(data, list):
                merged.extend(data)
            else:
                logger.warning(f"Expected list in {path}, got {type(data)}")
        except (json.JSONDecodeError, OSError) as e:
            logger.error(f"Failed to read {path}: {e}")
    return merged


def check_completion(output_dir: Path, num_workers: int) -> bool:
    """Check if all workers have written DONE sentinels (success or error)."""
    for i in range(num_workers):
        sentinel = output_dir / f"worker_{i:03d}.done"
        if not sentinel.exists():
            return False
    return True


def check_worker_errors(output_dir: Path, num_workers: int) -> List[int]:
    """Return list of worker IDs whose sentinels indicate errors."""
    failed = []
    for i in range(num_workers):
        sentinel = output_dir / f"worker_{i:03d}.done"
        if sentinel.exists():
            content = sentinel.read_text().strip()
            if content.startswith("error"):
                failed.append(i)
    return failed
