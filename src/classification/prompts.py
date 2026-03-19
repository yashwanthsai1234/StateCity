"""Prompt templates for LLM Legal NLI classification."""

NLI_PROMPT_TEMPLATE = """You are a legal compliance analyst. Given a state bill provision and a municipal code section, classify their relationship.

## State Bill Provision
[{bill_ref}]
{provision_text}

## Municipal Code Section
[{code_ref}] — {code_title}
{section_text}

## Pre-Extracted Legal Relationships
Bill obligations:
{bill_triples_formatted}
Code obligations:
{code_triples_formatted}
Structural signal: {structural_flag}

## Classification
Classify as exactly one of:
- HARD_CONFLICT: Direct, measurable contradiction. The code explicitly requires or does something the bill explicitly prohibits (or vice versa). Numerical thresholds differ.
- SOFT_CONFLICT: Procedures or requirements effectively block compliance without directly contradicting. The code doesn't explicitly violate but creates practical barriers.
- AMBIGUOUS: Language open to interpretation. Could be compliant or conflicting depending on how terms are read.
- PARTIAL_COMPLIANCE: Some requirements met, others not. The code addresses the bill's concern but incompletely.
- FULL_COMPLIANCE: Code satisfies the bill mandate. No changes needed.

## Reasoning (answer step-by-step)
1. What does the bill provision mandate or prohibit?
2. What does the code section currently require or allow?
3. Do the pre-extracted triples confirm a conflict?
4. Is the conflict direct or does it depend on interpretation?
5. What specific change would bring the code into compliance?

Return ONLY valid JSON with this exact structure:
{{
  "classification": "HARD_CONFLICT|SOFT_CONFLICT|AMBIGUOUS|PARTIAL_COMPLIANCE|FULL_COMPLIANCE",
  "confidence": 0.0,
  "reasoning": "step-by-step reasoning here",
  "bill_ref": "{bill_ref}",
  "code_ref": "{code_ref}",
  "remediation": "specific change needed, or 'None required' if compliant"
}}"""


def format_triples(triples: list) -> str:
    """Format triples for prompt injection."""
    if not triples:
        return "  (none extracted)"
    lines = []
    for t in triples:
        if isinstance(t, (list, tuple)) and len(t) >= 3:
            lines.append(f"  - ({t[0]}, {t[1]}, {t[2]})")
        else:
            lines.append(f"  - {t}")
    return "\n".join(lines)


def build_nli_prompt(
    provision_text: str,
    section_text: str,
    bill_ref: str,
    code_ref: str,
    code_title: str,
    bill_triples: list,
    code_triples: list,
    structural_flag: str,
) -> str:
    """Build the complete NLI classification prompt."""
    return NLI_PROMPT_TEMPLATE.format(
        bill_ref=bill_ref,
        provision_text=provision_text,
        code_ref=code_ref,
        code_title=code_title,
        section_text=section_text,
        bill_triples_formatted=format_triples(bill_triples),
        code_triples_formatted=format_triples(code_triples),
        structural_flag=structural_flag or "None",
    )
