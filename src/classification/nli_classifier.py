"""LLM-based Legal NLI classifier using Claude Haiku with triple augmentation."""

import json
import logging
import time
from typing import Dict, Optional

from anthropic import Anthropic

from config.settings import (
    ANTHROPIC_API_KEY,
    HAIKU_MODEL,
    HAIKU_MAX_TOKENS,
    HAIKU_TEMPERATURE,
    CLASSIFICATION_LABELS,
)
from src.classification.prompts import build_nli_prompt

logger = logging.getLogger(__name__)


class NLIClassifier:
    """Classify provision-section pairs using triple-augmented Haiku prompts."""

    def __init__(self, api_key: str = None):
        self.client = Anthropic(api_key=api_key or ANTHROPIC_API_KEY)
        self.model = HAIKU_MODEL
        self.max_retries = 2

    def classify(self, annotated_pair: Dict) -> Dict:
        """
        Classify a single annotated candidate pair.

        Args:
            annotated_pair: Dict with keys:
                - provision_id, provision_text, provision_ref
                - section_id, section_text, section_title, section_ref
                - bill_triples, code_triples, conflict_flags

        Returns:
            Verdict dict with classification, confidence, reasoning, remediation
        """
        # Build structural flag summary
        flags = annotated_pair.get("conflict_flags", [])
        if flags:
            flag_strs = [f"{f['type']}: {f['detail']}" for f in flags]
            structural_flag = "; ".join(flag_strs)
        else:
            structural_flag = "None"

        prompt = build_nli_prompt(
            provision_text=annotated_pair.get("provision_text", ""),
            section_text=annotated_pair.get("section_text", ""),
            bill_ref=annotated_pair.get("provision_ref", annotated_pair.get("provision_id", "")),
            code_ref=annotated_pair.get("section_ref", annotated_pair.get("section_id", "")),
            code_title=annotated_pair.get("section_title", ""),
            bill_triples=annotated_pair.get("bill_triples", []),
            code_triples=annotated_pair.get("code_triples", []),
            structural_flag=structural_flag,
        )

        for attempt in range(self.max_retries + 1):
            try:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=HAIKU_MAX_TOKENS,
                    temperature=HAIKU_TEMPERATURE,
                    messages=[{"role": "user", "content": prompt}],
                )
                raw = response.content[0].text.strip()
                verdict = self._parse_response(raw, annotated_pair)
                if verdict:
                    return verdict

            except Exception as e:
                wait = 2 ** attempt
                logger.warning(
                    f"Haiku API error on attempt {attempt + 1} for "
                    f"{annotated_pair.get('provision_id')}: {e}"
                )
                if attempt < self.max_retries:
                    time.sleep(wait)

        # Fallback verdict if all retries fail
        return self._fallback_verdict(annotated_pair)

    def _parse_response(self, raw: str, pair: Dict) -> Optional[Dict]:
        """Parse and validate Haiku's JSON response."""
        # Strip markdown code fences
        if raw.startswith("```"):
            lines = raw.split("\n")
            raw = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            logger.warning(f"Invalid JSON from Haiku: {raw[:200]}")
            return None

        classification = data.get("classification", "").upper()
        if classification not in CLASSIFICATION_LABELS:
            logger.warning(f"Invalid classification '{classification}', expected one of {CLASSIFICATION_LABELS}")
            return None

        confidence = data.get("confidence", 0.5)
        if not isinstance(confidence, (int, float)):
            confidence = 0.5
        confidence = max(0.0, min(1.0, float(confidence)))

        reasoning = str(data.get("reasoning", ""))
        remediation = str(data.get("remediation", ""))

        return {
            "provision_id": pair.get("provision_id", ""),
            "section_id": pair.get("section_id", ""),
            "classification": classification,
            "confidence": confidence,
            "reasoning": reasoning,
            "bill_ref": data.get("bill_ref", pair.get("provision_ref", "")),
            "code_ref": data.get("code_ref", pair.get("section_ref", "")),
            "remediation": remediation,
            "bill_triples": pair.get("bill_triples", []),
            "code_triples": pair.get("code_triples", []),
            "conflict_flags": pair.get("conflict_flags", []),
        }

    def _fallback_verdict(self, pair: Dict) -> Dict:
        """Return a fallback verdict when API calls fail."""
        return {
            "provision_id": pair.get("provision_id", ""),
            "section_id": pair.get("section_id", ""),
            "classification": "AMBIGUOUS",
            "confidence": 0.0,
            "reasoning": "Classification failed: API error after all retries",
            "bill_ref": pair.get("provision_ref", ""),
            "code_ref": pair.get("section_ref", ""),
            "remediation": "Manual review required",
            "bill_triples": pair.get("bill_triples", []),
            "code_triples": pair.get("code_triples", []),
            "conflict_flags": pair.get("conflict_flags", []),
        }

    def classify_batch(
        self, annotated_pairs: list, rate_limit_rpm: int = 50
    ) -> list:
        """Classify a batch of pairs with rate limiting."""
        verdicts = []
        delay = 60.0 / rate_limit_rpm

        for i, pair in enumerate(annotated_pairs):
            verdict = self.classify(pair)
            verdicts.append(verdict)

            if i < len(annotated_pairs) - 1:
                time.sleep(delay)

        return verdicts
