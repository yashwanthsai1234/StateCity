# Plan: spaCy + Regex Triple Extraction & Comparative Evaluation

## Goal
Build a rule-based (spaCy + regex) triple extractor in `experimentation/`, run it on the same inputs as the LLM extractor, and compare both triple datasets using set-based evaluation metrics.

---

## Directory Structure

```
experimentation/
    __init__.py                 (already exists)
    spacy_extractor.py          # NEW — spaCy + regex triple extraction
    run_extraction.py           # NEW — runner script (produces JSON output)
    compare_triples.py          # NEW — set-based eval metrics comparing LLM vs rule-based
    output/
        bill_triples_spacy.json   # generated output
        code_triples_spacy.json   # generated output
        comparison_report.json    # generated metrics
```

---

## File 1: `experimentation/spacy_extractor.py`

**Purpose**: Rule-based triple extractor using spaCy dependency parsing + regex patterns.

**Approach**:

1. **Obligation signal regex** — Detect legal language that implies relations:
   - `REQUIRES`: "shall", "must", "is required to", "shall provide", "shall comply"
   - `PROHIBITS`: "shall not", "may not", "is prohibited", "no person shall"
   - `PERMITS`: "may", "is permitted", "is authorized to"
   - `CAPS_AT`: regex for numeric limits — `r"(?:cap|limit|maximum|not exceed|no more than)\s*[:\-]?\s*(\d+[\d,.]*\s*\w+)"`
   - `DEFINES`: "means", "is defined as", "shall mean", "refers to"
   - `EXEMPTS`: "except", "is exempt from", "does not apply to", "notwithstanding"
   - `APPLIES_TO`: "applies to", "applicable to", "governs"
   - `OVERRIDES`: "notwithstanding any", "supersedes", "preempts"

2. **Sentence segmentation** — Use spaCy `en_core_web_sm` (fast, sufficient for segmentation + POS + dep parse). Split each section into sentences.

3. **Per-sentence extraction**:
   - Match sentence against regex patterns (ordered by specificity: negated forms like "shall not" before "shall")
   - If matched, use the `source_id` as the subject
   - Extract the object from the remainder of the sentence after the trigger phrase
   - Clean the object: lowercased, snake_case, truncated to ~80 chars, stopwords removed

4. **Concept normalization** — Reuse existing `concept_normalizer.normalize_concept()` from `src/knowledge_graph/concept_normalizer.py`

5. **Relation validation** — Validate against `LEGAL_RELATIONS` from `config/relations.py`

**Key design decisions**:
- Use `en_core_web_sm` (15MB) not `en_core_web_lg` (560MB) — we only need sentence segmentation and basic dep parsing, not NER or word vectors
- Regex patterns ordered from most specific to least specific to avoid false matches (e.g., "shall not" before "shall")
- Each sentence produces at most one triple (the first matching pattern wins)
- Object extraction: take the text after the trigger phrase, clean it with spaCy (remove leading determiners, truncate at next sentence boundary)

---

## File 2: `experimentation/run_extraction.py`

**Purpose**: Script that loads the same inputs (sb543.txt, municipal code xlsx), runs spaCy extractor, saves output.

**Steps**:
1. Import parsers from `src/parsers/` (bill_parser, code_parser)
2. Import prefilter from `src/knowledge_graph/prefilter.py` (same 1,082 section filter)
3. Import normalizer from `src/knowledge_graph/concept_normalizer.py`
4. Run spaCy extractor on operative bill provisions → `bill_triples_spacy.json`
5. Run spaCy extractor on pre-filtered code sections → `code_triples_spacy.json`
6. Save in identical format: `[["source_id", "RELATION", "object_concept"], ...]`
7. Print summary stats (count per relation type, total triples)

**CLI**: `python experimentation/run_extraction.py` (no args needed, uses same settings paths)

---

## File 3: `experimentation/compare_triples.py`

**Purpose**: Load both triple datasets and compute set-based comparison metrics.

**Metrics computed**:

### Per-section metrics (for each source_id that appears in both datasets):
- **Triple overlap (Jaccard)**: `|LLM ∩ Spacy| / |LLM ∪ Spacy|` — exact triple match
- **Relation overlap**: For same source_id, do both methods find the same relation types?
- **Object similarity**: For triples sharing (source_id, relation), compute token-level Jaccard between object strings

### Aggregate metrics:
- **Total triple count**: LLM vs spaCy (absolute and ratio)
- **Relation distribution**: Histogram of relation types for each method
- **Coverage**: How many source_ids does each method produce triples for?
- **Precision proxy**: % of spaCy triples whose (source_id, relation) also appears in LLM output (treating LLM as reference)
- **Recall proxy**: % of LLM triples whose (source_id, relation) also appears in spaCy output

### Bill-specific metrics (only 40 triples — small enough to inspect):
- Side-by-side comparison of every bill triple from both methods
- Exact match count
- Fuzzy match count (same source_id + relation, object token overlap > 0.5)

**Output**: `experimentation/output/comparison_report.json` + printed table to stdout.

---

## Dependencies

Install spaCy and model:
```bash
.venv/bin/pip install spacy
.venv/bin/python -m spacy download en_core_web_sm
```

No other new dependencies needed — the comparison script uses only stdlib (json, collections, pathlib).

---

## Execution Order

1. Install spaCy + model
2. Create `experimentation/spacy_extractor.py`
3. Create `experimentation/run_extraction.py`
4. Create `experimentation/compare_triples.py`
5. Run extraction: `.venv/bin/python experimentation/run_extraction.py`
6. Run comparison: `.venv/bin/python experimentation/compare_triples.py`

---

## Verification

1. **Extraction runs without error** and produces two JSON files in `experimentation/output/`
2. **Output format matches** the LLM format: `[["source_id", "RELATION", "object"], ...]`
3. **Comparison report** prints a readable summary table and saves JSON with all metrics
4. **Sanity check**: spaCy bill triples should capture the major obligations from SB 543 (PROHIBITS discretionary review, REQUIRES ministerial approval, etc.) — we can visually inspect the 40-triple bill set
