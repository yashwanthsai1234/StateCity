"""Manage tmux sessions for parallel Haiku API workers."""

import json
import logging
import shutil
import subprocess
import time
from pathlib import Path
from typing import List

from config.settings import HAIKU_WORKERS, POLL_INTERVAL_SEC
from src.workers.chunk_manager import split_into_chunks, write_chunks, merge_outputs, check_completion

logger = logging.getLogger(__name__)


def _tmux_available() -> bool:
    """Check if tmux is installed and accessible."""
    return shutil.which("tmux") is not None


def _run_sequential(texts: List[dict], output_dir: Path) -> List[dict]:
    """Fallback: run extraction sequentially without tmux."""
    from src.knowledge_graph.triple_extractor import TripleExtractor
    from config.settings import RATE_LIMIT_RPM

    logger.info(f"Running sequential extraction for {len(texts)} texts (no tmux)")
    extractor = TripleExtractor()
    results = extractor.extract_batch(texts, rate_limit_rpm=RATE_LIMIT_RPM)

    # Serialize for consistency with tmux path
    serializable = []
    for r in results:
        serializable.append({
            "source_id": r["source_id"],
            "triples": [list(t) for t in r["triples"]],
        })

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "output_000.json"
    output_path.write_text(json.dumps(serializable, indent=2))

    sentinel = output_dir / "worker_000.done"
    sentinel.write_text("done")

    return serializable


def run_extraction(
    texts: List[dict],
    chunks_dir: Path,
    output_dir: Path,
    session_name: str = "haiku-workers",
    num_workers: int = None,
    force_sequential: bool = False,
) -> List[dict]:
    """
    Run triple extraction across tmux workers.

    Falls back to sequential if tmux is unavailable.

    Args:
        texts: List of {"text": str, "source_id": str}
        chunks_dir: Where to write input chunks
        output_dir: Where workers write output
        session_name: tmux session name
        num_workers: Number of parallel workers (default: HAIKU_WORKERS)
        force_sequential: Skip tmux even if available

    Returns:
        Merged list of {"source_id": str, "triples": [...]}
    """
    if num_workers is None:
        num_workers = HAIKU_WORKERS

    # Don't use more workers than texts
    num_workers = min(num_workers, len(texts))

    if force_sequential or not _tmux_available():
        return _run_sequential(texts, output_dir)

    # Clean output directory
    if output_dir.exists():
        for f in output_dir.iterdir():
            f.unlink()
    output_dir.mkdir(parents=True, exist_ok=True)

    # Split texts into chunks and write to disk
    chunks = split_into_chunks(texts, num_workers)
    chunk_paths = write_chunks(chunks, chunks_dir)

    # Kill any existing session with this name
    subprocess.run(
        ["tmux", "kill-session", "-t", session_name],
        capture_output=True,
    )

    # Create tmux session with first worker
    worker_script = Path(__file__).resolve().parent / "worker.py"
    python_path = shutil.which("python") or "python3"

    # Find the venv python if available
    project_root = Path(__file__).resolve().parent.parent.parent
    venv_python = project_root / ".venv" / "bin" / "python"
    if venv_python.exists():
        python_path = str(venv_python)

    cmd_0 = (
        f"cd {project_root} && {python_path} -m src.workers.worker "
        f"--id 0 --input {chunk_paths[0]} --output-dir {output_dir}"
    )
    subprocess.run(
        ["tmux", "new-session", "-d", "-s", session_name, cmd_0],
        check=True,
    )
    logger.info(f"tmux session '{session_name}' created with worker 0")

    # Create additional worker panes
    for i in range(1, num_workers):
        cmd = (
            f"cd {project_root} && {python_path} -m src.workers.worker "
            f"--id {i} --input {chunk_paths[i]} --output-dir {output_dir}"
        )
        subprocess.run(
            ["tmux", "split-window", "-t", session_name, cmd],
            check=True,
        )
        # Rebalance layout to prevent pane too small errors
        subprocess.run(
            ["tmux", "select-layout", "-t", session_name, "tiled"],
            capture_output=True,
        )
        logger.info(f"Worker {i} added to tmux session")

    # Poll for completion
    logger.info(f"Polling for {num_workers} worker completions...")
    max_wait = 600  # 10 minutes
    elapsed = 0
    while elapsed < max_wait:
        if check_completion(output_dir, num_workers):
            logger.info(f"All {num_workers} workers complete after {elapsed}s")
            break
        time.sleep(POLL_INTERVAL_SEC)
        elapsed += POLL_INTERVAL_SEC
    else:
        logger.error(f"Workers timed out after {max_wait}s")
        # Continue with whatever output we have

    # Kill tmux session
    subprocess.run(
        ["tmux", "kill-session", "-t", session_name],
        capture_output=True,
    )

    # Merge outputs
    merged = merge_outputs(output_dir)
    logger.info(f"Merged {len(merged)} results from {num_workers} workers")

    return merged
