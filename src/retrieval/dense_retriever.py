"""Dense retrieval using OpenAI embeddings + FAISS index."""

import json
import logging
from pathlib import Path
from typing import List, Tuple, Optional

import numpy as np

from config.settings import OPENAI_API_KEY, EMBEDDING_MODEL, EMBEDDING_DIM

logger = logging.getLogger(__name__)


class DenseRetriever:
    """FAISS-based dense retrieval with OpenAI embeddings."""

    def __init__(
        self,
        section_ids: List[str],
        section_texts: List[str],
        cache_dir: Optional[Path] = None,
    ):
        self.section_ids = section_ids
        self.section_texts = section_texts
        self.cache_dir = cache_dir
        self.index = None
        self.embeddings = None
        self._api_calls_made = 0

        self._build_index()

    def _get_embeddings(self, texts: List[str]) -> np.ndarray:
        """Get embeddings from OpenAI API, with disk caching."""
        import faiss  # noqa: F401 — verify faiss is available

        if self.cache_dir:
            cache_file = self.cache_dir / "embeddings_cache.json"
            if cache_file.exists():
                cached = json.loads(cache_file.read_text())
                if (
                    cached.get("model") == EMBEDDING_MODEL
                    and len(cached["embeddings"]) == len(texts)
                ):
                    logger.info(f"Loading {len(texts)} embeddings from cache")
                    return np.array(cached["embeddings"], dtype=np.float32)
                elif cached.get("model") != EMBEDDING_MODEL:
                    logger.warning(
                        f"Cache model mismatch: {cached.get('model')} vs {EMBEDDING_MODEL}, re-embedding"
                    )

        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)

        # Batch embeddings (OpenAI supports up to 2048 in one call)
        all_embeddings = []
        batch_size = 512
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = client.embeddings.create(
                model=EMBEDDING_MODEL,
                input=batch,
            )
            batch_embs = [item.embedding for item in response.data]
            all_embeddings.extend(batch_embs)
            self._api_calls_made += 1

        embeddings = np.array(all_embeddings, dtype=np.float32)

        # Cache to disk
        if self.cache_dir:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            cache_file = self.cache_dir / "embeddings_cache.json"
            cache_file.write_text(json.dumps({
                "model": EMBEDDING_MODEL,
                "count": len(texts),
                "embeddings": embeddings.tolist(),
            }))
            logger.info(f"Cached {len(texts)} embeddings to {cache_file}")

        return embeddings

    def _build_index(self):
        """Build FAISS index from section embeddings."""
        import faiss

        self.embeddings = self._get_embeddings(self.section_texts)

        # Normalize for cosine similarity (use inner product on normalized vectors)
        norms = np.linalg.norm(self.embeddings, axis=1, keepdims=True)
        norms[norms == 0] = 1
        normalized = self.embeddings / norms

        self.index = faiss.IndexFlatIP(EMBEDDING_DIM)
        self.index.add(normalized)

        logger.info(f"FAISS index built with {self.index.ntotal} vectors")

    def embed_query(self, text: str) -> np.ndarray:
        """Embed a single query text."""
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)

        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=[text],
        )
        self._api_calls_made += 1
        emb = np.array(response.data[0].embedding, dtype=np.float32)

        # Normalize
        norm = np.linalg.norm(emb)
        if norm > 0:
            emb = emb / norm
        return emb

    def query(self, text: str, top_n: int = 50) -> List[Tuple[str, float]]:
        """
        Query the FAISS index with a text.

        Returns list of (section_id, score) tuples, sorted by score descending.
        """
        query_emb = self.embed_query(text)
        query_emb = query_emb.reshape(1, -1)

        scores, indices = self.index.search(query_emb, top_n)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if 0 <= idx < len(self.section_ids):
                results.append((self.section_ids[idx], float(score)))

        return results

    @property
    def api_calls(self) -> int:
        return self._api_calls_made
