"""Individual tmux worker process for parallel Haiku API calls."""

import argparse
import json
import logging
import sys
from pathlib import Path

# Ensure project root is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from src.knowledge_graph import TripleExtractor
from config.settings import RATE_LIMIT_RPM

logging.basicConfig(
    level=logging.INFO,
    format="[Worker %(worker_id)s] %(message)s",
)


def run_worker(worker_id: int, input_path: Path, output_dir: Path):
    """
    Process a chunk of texts through triple extraction.

    Reads input JSON, calls Haiku for each text, writes output + DONE sentinel.
    Always writes a DONE sentinel, even on failure, to prevent orchestrator hangs.
    """
    logger = logging.getLogger(__name__)
    logger.info(f"Worker {worker_id} starting, input: {input_path}")

    output_dir.mkdir(parents=True, exist_ok=True)
    sentinel = output_dir / f"worker_{worker_id:03d}.done"

    try:
        # Read input chunk
        texts = json.loads(input_path.read_text())
        logger.info(f"Worker {worker_id} processing {len(texts)} texts")

        # Extract triples
        extractor = TripleExtractor()
        results = extractor.extract_batch(texts, rate_limit_rpm=RATE_LIMIT_RPM)

        # Serialize triples (tuples → lists for JSON)
        serializable = []
        for r in results:
            serializable.append({
                "source_id": r["source_id"],
                "triples": [list(t) for t in r["triples"]],
            })

        # Write output
        output_path = output_dir / f"output_{worker_id:03d}.json"
        output_path.write_text(json.dumps(serializable, indent=2))
        logger.info(f"Worker {worker_id} wrote {len(results)} results to {output_path}")

        sentinel.write_text("done")
        logger.info(f"Worker {worker_id} complete")

    except Exception as e:
        logger.error(f"Worker {worker_id} failed: {e}", exc_info=True)
        sentinel.write_text(f"error: {e}")
        raise


def main():
    parser = argparse.ArgumentParser(description="Triple extraction worker")
    parser.add_argument("--id", type=int, required=True, help="Worker ID")
    parser.add_argument("--input", type=str, required=True, help="Path to input chunk JSON")
    parser.add_argument("--output-dir", type=str, required=True, help="Path to output directory")
    args = parser.parse_args()

    run_worker(
        worker_id=args.id,
        input_path=Path(args.input),
        output_dir=Path(args.output_dir),
    )


if __name__ == "__main__":
    main()
