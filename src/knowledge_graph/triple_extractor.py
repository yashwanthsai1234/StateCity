"""Extract (subject, relation, object) triples from legal text via Claude Haiku."""

import json
import time
import logging
from typing import List, Tuple, Optional

from anthropic import Anthropic

from config.settings import ANTHROPIC_API_KEY, HAIKU_MODEL, HAIKU_MAX_TOKENS, HAIKU_TEMPERATURE
from config.relations import LEGAL_RELATIONS

logger = logging.getLogger(__name__)

EXTRACTION_PROMPT = """Extract all legal obligations from the following text as structured triples.

Return a JSON array of objects, each with keys: "subject", "relation", "object".

Use ONLY these relation types:
REQUIRES, PROHIBITS, CAPS_AT, PERMITS, OVERRIDES, AMENDS, APPLIES_TO, DEFINES, EXEMPTS

Rules:
- "subject" = the legal entity or section creating the obligation (e.g., "SB543_SEC3", "SEC_36.12.80")
- "relation" = one of the 9 types above
- "object" = the concept, threshold, or entity being acted upon (e.g., "impact_fees_adu_le_750sqft", "ministerial_approval", "review_period:60_days")
- For CAPS_AT, always include the numerical value in the object (e.g., "review_period:15_business_days")
- For APPLIES_TO, specify the domain/entity type (e.g., "single_family_lot", "residential_zone")
- Use snake_case for all object values
- Extract ALL obligations — do not skip implicit ones

TEXT:
{text}

SOURCE ID: {source_id}

Return ONLY the JSON array, no other text."""


Triple = Tuple[str, str, str]


class TripleExtractor:
    """Extracts legal triples from text using Claude Haiku."""

    def __init__(self, api_key: str = None):
        self.client = Anthropic(api_key=api_key or ANTHROPIC_API_KEY)
        self.model = HAIKU_MODEL
        self.max_retries = 3

    def extract(self, text: str, source_id: str) -> List[Triple]:
        """
        Extract triples from a single legal text.

        Returns list of (subject, relation, object) tuples.
        Invalid triples (unknown relations) are dropped.
        """
        prompt = EXTRACTION_PROMPT.format(text=text, source_id=source_id)

        for attempt in range(self.max_retries):
            try:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=HAIKU_MAX_TOKENS,
                    temperature=HAIKU_TEMPERATURE,
                    messages=[{"role": "user", "content": prompt}],
                )
                raw = response.content[0].text.strip()
                return self._parse_response(raw, source_id)

            except Exception as e:
                wait = 2 ** attempt
                logger.warning(
                    f"Haiku API error on attempt {attempt + 1}/{self.max_retries} "
                    f"for {source_id}: {e}. Retrying in {wait}s..."
                )
                if attempt < self.max_retries - 1:
                    time.sleep(wait)
                else:
                    logger.error(f"All retries failed for {source_id}: {e}")
                    return []

    def _parse_response(self, raw: str, source_id: str) -> List[Triple]:
        """Parse Haiku JSON response into validated triples."""
        # Strip markdown code fences if present
        if raw.startswith("```"):
            lines = raw.split("\n")
            raw = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            logger.warning(f"Invalid JSON from Haiku for {source_id}: {raw[:200]}")
            return []

        if not isinstance(data, list):
            logger.warning(f"Expected list, got {type(data)} for {source_id}")
            return []

        triples = []
        for item in data:
            if not isinstance(item, dict):
                continue

            subj = str(item.get("subject", "")).strip()
            rel = str(item.get("relation", "")).strip().upper()
            obj = str(item.get("object", "")).strip()

            if not subj or not rel or not obj:
                continue

            # Validate relation is in our vocabulary
            if rel not in LEGAL_RELATIONS:
                logger.debug(f"Dropping triple with unknown relation '{rel}' for {source_id}")
                continue

            triples.append((subj, rel, obj))

        return triples

    def extract_batch(self, texts: List[dict], rate_limit_rpm: int = 50) -> List[dict]:
        """
        Extract triples from a batch of texts with rate limiting.

        Each item in texts: {"text": str, "source_id": str}
        Returns list of {"source_id": str, "triples": [(s, r, o), ...]}
        """
        results = []
        delay = 60.0 / rate_limit_rpm

        for i, item in enumerate(texts):
            triples = self.extract(item["text"], item["source_id"])
            results.append({
                "source_id": item["source_id"],
                "triples": triples,
            })

            if i < len(texts) - 1:
                time.sleep(delay)

        return results
