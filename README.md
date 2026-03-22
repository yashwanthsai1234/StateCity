# Legislaide: SB 543 vs Mountain View Municipal Code Compliance Analysis

An automated pipeline that detects conflicts between California Senate Bill 543
(ADU/JADU regulations) and the City of Mountain View's municipal code using
knowledge graph construction, hybrid retrieval, and LLM-based natural language
inference.

## Results

```
data/output/
├── report/
│   └── compliance_report.json     # Machine-readable report (120 findings)
├── triples/
│   ├── bill_triples.json          # 148 bill triples (from 10 sections)
│   └── code_triples.json          # 8,384 code triples (from 1,082 sections)
├── graph/
│   └── kg.graphml                 # Knowledge graph (9,048 nodes, 8,408 edges)
├── candidates/
│   ├── candidates.json            # 120 pairs after retrieval + reranking
│   └── verdicts.json              # 120 NLI verdicts (raw classifier output)
└── embeddings_cache/
    └── embeddings_cache.json      # Cached OpenAI embeddings (reused across runs)
```

### Key Findings

| Classification     | Count | Meaning                                        |
|--------------------|-------|------------------------------------------------|
| HARD_CONFLICT      | 31    | Direct contradiction requiring code amendment   |
| SOFT_CONFLICT      | 8     | Indirect conflict depending on application      |
| AMBIGUOUS          | 17    | Unclear applicability (5 are API failures)      |
| PARTIAL_COMPLIANCE | 8     | Code addresses some but not all requirements    |
| FULL_COMPLIANCE    | 56    | No conflict detected                            |
| **Total**          |**120**|                                                 |

---

## Pipeline Architecture

```
 ┌──────────────────────────────────────────────────────────────────────┐
 │                         RAW INPUTS                                   │
 │                                                                      │
 │   data/bills/sb543.txt              data/municipal_code/*.xlsx       │
 │   (SB 543 bill text)                (Mountain View ordinances)       │
 └──────────┬───────────────────────────────────────┬───────────────────┘
            │                                       │
            ▼                                       ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  STAGE 1: Parse                                                     │
 │                                                                     │
 │  bill_parser.py          municipal_parser.py                        │
 │  • Splits on "=====      • Reads XLSX with pandas                   │
 │    SECTION N" headers     • Extracts section ID from title           │
 │  • Classifies type:        (SEC. 36.46.90 → SEC_36.46.90)          │
 │    MANDATE/PROHIBITION/  • Assigns chapter, division, domain        │
 │    PREEMPTION/FINDING     • Drops rows with empty content            │
 │  • Extracts keywords                                                │
 │  • Extracts Gov Code ref                                            │
 │                                                                     │
 │  Output: 10 BillProvisions    Output: 1,500+ MunicipalSections      │
 │          (only operative              (filtered to 1,082 relevant    │
 │           ones go forward)             by prefilter in Stage 2)      │
 └──────────┬───────────────────────────────────────┬───────────────────┘
            │                                       │
            ▼                                       ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  STAGE 2: Extract Triples (Claude Haiku 4.5)                        │
 │                                                                     │
 │  For each section, LLM extracts (subject, relation, object):        │
 │                                                                     │
 │    (SB543_SEC3, PROHIBITS, discretionary_review_or_hearing)         │
 │    (SB543_SEC3, REQUIRES, adu_permit_application_ministerially)     │
 │    (SEC_36.46.90, REQUIRES, zoning_administrator_hold_public_hearing)│
 │                                                                     │
 │  9 constrained relation types:                                      │
 │    REQUIRES | PROHIBITS | PERMITS | CAPS_AT | DEFINES               │
 │    EXEMPTS  | APPLIES_TO | OVERRIDES | AMENDS                       │
 │                                                                     │
 │  Output: 148 bill triples + 8,384 code triples                     │
 └──────────────────────────────┬───────────────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  STAGE 3: Build Knowledge Graph                                     │
 │                                                                     │
 │  graph_builder.py constructs a NetworkX MultiDiGraph:               │
 │                                                                     │
 │    Source nodes ──relation──▶ Concept nodes                         │
 │    (SB543_SEC3)   PROHIBITS   (discretionary_review...)             │
 │    (SEC_36.46.90) REQUIRES    (public_hearing...)                   │
 │                                                                     │
 │  concept_normalizer.py:                                             │
 │    • snake_case normalization                                       │
 │    • Synonym mapping (e.g., "development_fee" → "impact_fee")       │
 │    • Levenshtein near-duplicate merging (threshold=3)               │
 │                                                                     │
 │  Output: 9,048 nodes, 8,408 edges                                  │
 └──────────────────────────────┬───────────────────────────────────────┘
                                │
            ┌───────────────────┼───────────────────┐
            ▼                   ▼                   ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  STAGE 4: Hybrid Retrieval                                          │
 │                                                                     │
 │  For each bill provision, find the most relevant code sections      │
 │  using three independent channels:                                  │
 │                                                                     │
 │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
 │  │ BM25 Sparse  │  │ Dense (FAISS │  │ KG Path Walk │              │
 │  │              │  │ + OpenAI     │  │              │              │
 │  │ Keyword/term │  │ embeddings)  │  │ Shared       │              │
 │  │ matching on  │  │              │  │ concept node │              │
 │  │ raw text     │  │ Semantic     │  │ traversal in │              │
 │  │              │  │ similarity   │  │ the graph    │              │
 │  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘              │
 │         │                 │                 │                       │
 │         └────────┬────────┘────────┬────────┘                       │
 │                  ▼                 │                                │
 │         Reciprocal Rank Fusion (RRF)                                │
 │         • Rank-based merging — no score normalization needed        │
 │         • Items in multiple lists get boosted                       │
 │         • Top 50 per provision                                      │
 │                                                                     │
 │  Output: ~500 candidate (bill, code) pairs                         │
 └──────────────────────────────┬───────────────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  STAGE 5: Cross-Encoder Reranking                                   │
 │                                                                     │
 │  cross_encoder_reranker.py:                                         │
 │    • ms-marco-MiniLM-L-6-v2 scores (provision, section) pairs      │
 │    • Graph proximity boost: +0.1 per shared concept in KG           │
 │    • Top 12 per provision                                           │
 │                                                                     │
 │  Output: ~120 high-confidence pairs                                 │
 └──────────────────────────────┬───────────────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  STAGE 6: Conflict Pre-Detection (Knowledge Graph)                  │
 │                                                                     │
 │  conflict_detector.py walks the KG for each pair and checks:       │
 │                                                                     │
 │    1. STRUCTURAL_CONFLICT — bill PROHIBITS X, code REQUIRES X       │
 │    2. EXEMPTION_CONFLICT — bill EXEMPTS X, code REQUIRES X          │
 │    3. NUMERICAL_CONFLICT — bill CAPS_AT 15 days, code CAPS_AT 60   │
 │                                                                     │
 │  Attaches to each pair:                                             │
 │    • bill_triples: all KG edges from the provision node             │
 │    • code_triples: all KG edges from the section node               │
 │    • conflict_flags: [{type, detail, concept}, ...]                 │
 │                                                                     │
 │  Output: 120 annotated pairs with evidence                         │
 └──────────────────────────────┬───────────────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  STAGE 7: NLI Classification (Claude Haiku 4.5)                     │
 │                                                                     │
 │  For each annotated pair, the LLM receives:                         │
 │    1. Raw bill provision text                                       │
 │    2. Raw code section text                                         │
 │    3. Pre-extracted triples (bill + code obligations)               │
 │    4. Structural conflict flags from Stage 6                        │
 │                                                                     │
 │  LLM reasons step-by-step:                                         │
 │    1. What does the bill mandate or prohibit?                       │
 │    2. What does the code require or allow?                          │
 │    3. Do the triples confirm a conflict?                            │
 │    4. Is it direct or interpretation-dependent?                     │
 │    5. What change would bring compliance?                           │
 │                                                                     │
 │  Returns: classification, confidence, reasoning, remediation        │
 │                                                                     │
 │  Output: 120 verdicts → verdicts.json                               │
 └──────────────────────────────┬───────────────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  STAGE 8: Report Generation                                         │
 │                                                                     │
 │  report_generator.py + generate_readable_report.py:                 │
 │    • Sorts findings by severity                                     │
 │    • Groups hard conflicts by thematic area                         │
 │    • Produces compliance_report.json (machine-readable)             │
 │    • Produces compliance_report.md (human-readable)                 │
 │                                                                     │
 │  Output: results/                                                    │
 └─────────────────────────────────────────────────────────────────────┘
```

---

## How the NLI Classifier Reasons

The LLM doesn't reason from scratch. It receives three layers of evidence:

```
 ┌────────────────────────────────────────────────────────────────┐
 │                    NLI PROMPT                                   │
 │                                                                │
 │  Layer 1: RAW TEXT (from Stage 1 parsers)                      │
 │    Bill: "Permit application for ADU considered and approved    │
 │           ministerially without discretionary review..."        │
 │    Code: "the zoning administrator shall hold a duly noticed   │
 │           public hearing..."                                    │
 │                                                                │
 │  Layer 2: PRE-EXTRACTED TRIPLES (from Stage 2 → KG)           │
 │    Bill: (SB543_SEC3, PROHIBITS, discretionary_review)          │
 │    Code: (SEC_36.46.90, REQUIRES, public_hearing)               │
 │                                                                │
 │  Layer 3: STRUCTURAL FLAGS (from Stage 6 KG analysis)          │
 │    "STRUCTURAL_CONFLICT: REQUIRES vs PROHIBITS"                 │
 │                                                                │
 │                          │                                     │
 │                          ▼                                     │
 │              5-step chain-of-thought                            │
 │                          │                                     │
 │                          ▼                                     │
 │         { classification, confidence,                          │
 │           reasoning, remediation }                              │
 └────────────────────────────────────────────────────────────────┘
```

For a detailed walkthrough of a specific finding with the full prompt, see
[`results/analysis.md`](results/analysis.md).

---

## Project Structure

```
statecity/
├── main.py                        # Pipeline entry point (all 8 stages)
├── generate_readable_report.py    # JSON → Markdown report converter
├── pyproject.toml                 # Package config + dependencies
├── .env.example                   # Template for required API keys
│
├── config/
│   ├── __init__.py
│   ├── settings.py                # Paths, API keys, model config, thresholds
│   └── relations.py               # 9 legal relation types, opposing pairs, synonyms
│
├── src/
│   ├── __init__.py
│   ├── parsers/
│   │   ├── __init__.py            # Re-exports: parse_bill, parse_municipal_code, models
│   │   ├── models.py              # BillProvision + MunicipalSection dataclasses
│   │   ├── bill_parser.py         # SB 543 .txt → BillProvision objects
│   │   └── municipal_parser.py    # Mountain View .xlsx → MunicipalSection objects
│   ├── knowledge_graph/
│   │   ├── __init__.py            # Re-exports: TripleExtractor, normalizer, builder, etc.
│   │   ├── triple_extractor.py    # LLM-based (subject, relation, object) extraction
│   │   ├── concept_normalizer.py  # snake_case + synonym + dedup normalization
│   │   ├── graph_builder.py       # NetworkX MultiDiGraph construction
│   │   ├── conflict_detector.py   # Structural conflict detection via KG patterns
│   │   └── prefilter.py           # Keyword filter to reduce code sections
│   ├── retrieval/
│   │   ├── __init__.py            # Re-exports: BM25, Dense, KG retrievers, RRF, reranker
│   │   ├── bm25_retriever.py      # BM25Okapi sparse text retrieval
│   │   ├── dense_retriever.py     # OpenAI embeddings + FAISS cosine search
│   │   ├── kg_retriever.py        # Graph walk: shared concept node traversal
│   │   ├── rrf_fusion.py          # Reciprocal Rank Fusion (3 lists → 1)
│   │   └── cross_encoder_reranker.py  # ms-marco-MiniLM reranking + graph boost
│   ├── classification/
│   │   ├── __init__.py            # Re-exports: NLIClassifier, build_nli_prompt
│   │   ├── nli_classifier.py      # Async batch Claude Haiku NLI with chain-of-thought
│   │   └── prompts.py             # NLI prompt template
│   ├── reporting/
│   │   ├── __init__.py            # Re-exports: ReportGenerator
│   │   └── report_generator.py    # Verdict → structured JSON report
│   └── workers/
│       ├── __init__.py            # Re-exports: chunk_manager, orchestrator, worker
│       ├── orchestrator.py        # Parallel API call management
│       ├── chunk_manager.py       # Batch chunking for rate-limited APIs
│       └── worker.py              # Individual API worker
│
├── results/                       # Pipeline output + result reports
│   ├── compliance_report.json     # Machine-readable report (120 findings)
│   ├── compliance_report.md       # Human-readable report (1,273 lines)
│   └── analysis.md                # Domain analysis with side-by-side text + reasoning
│
├── data/
│   ├── bills/sb543.txt            # Input: SB 543 bill text
│   ├── municipal_code/*.xlsx      # Input: Mountain View Code of Ordinances
│   └── output/                    # Intermediate pipeline outputs (gitignored)
│       ├── triples/               #   Extracted triples JSON
│       ├── graph/                 #   kg.graphml
│       ├── candidates/            #   Candidate pairs + verdicts
│       └── embeddings_cache/      #   FAISS index cache
│
├── evaluation/
│   ├── __init__.py
│   ├── evaluate.py                # Precision, recall, F1, confusion matrix
│   ├── ablation_runner.py         # Pipeline runs with components disabled
│   └── gold_set.json              # 15-25 manually annotated pairs
│
├── experimentation/               # Experiment 1: Pure spaCy + regex extraction
│   ├── spacy_extractor.py         # Rule-based triple extractor
│   ├── run_extraction.py          # Runner
│   ├── compare_triples.py         # LLM vs spaCy evaluation
│   └── output/                    # spaCy triples + comparison report
│
├── experimentation_2/             # Experiment 2: Hybrid (spaCy-first + LLM gap-fill)
│   ├── __init__.py
│   ├── hybrid_extractor.py        # Two-pass extractor
│   ├── run_extraction.py          # Runner
│   ├── compare_triples.py         # 3-way evaluation
│   └── output/                    # Hybrid triples + comparison report
│
├── tests/
│   ├── __init__.py
│   ├── test_phase1.py             # Parse & structure tests
│   ├── test_phase2.py             # Triple extraction + KG tests
│   ├── test_phase3.py             # Retrieval + reranking tests
│   ├── test_phase4.py             # Conflict detection + classification tests
│   ├── test_phase5.py             # Report generation + evaluation tests
│   └── test_system.py             # Full pipeline integration test
│
└── docs/                          # Documentation
    ├── ARCHITECTURE.md            # System architecture overview
    ├── dataflow.md                # Pipeline data flow
    ├── future_plan.md             # 5 SOTA improvement methods
    └── experimentation_plan.md    # spaCy experiment plan
```

---

## Running the Pipeline

### Prerequisites

```bash
# Python 3.11+
pip install -e .

# Required API keys in .env
ANTHROPIC_API_KEY=sk-ant-...    # Stages 2 + 7 (triple extraction, NLI)
OPENAI_API_KEY=sk-...           # Stage 4 (dense retrieval embeddings)
```

### Full Run

```bash
python main.py
```

### Skip Extraction (reuse existing triples)

```bash
python main.py --skip-extraction
```

This loads triples from `data/output/triples/` and runs Stages 3-8 only.

### Regenerate Readable Report

```bash
python generate_readable_report.py
```

Converts `compliance_report.json` → `compliance_report.md`.

---

## Experimentation Results

Three extraction methods were compared:

| Method | Triples | Time | API Calls | Quality |
|--------|---------|------|-----------|---------|
| Pure LLM (Claude Haiku 4.5) | 8,424 | ~2-3 min | 1,082 | Richest, most specific |
| Pure spaCy + Regex | 5,369 | ~45 sec | 0 | Reliable but coarse |
| Hybrid (spaCy + LLM gap-fill) | 5,972 | ~1 min | 78 | ~90% spaCy, marginal gain |

**Winner: Pure LLM** — produces the most specific and varied triples across all
9 relation types. The spaCy approach misses complex relations (CAPS_AT, EXEMPTS,
OVERRIDES). See [`docs/future_plan.md`](docs/future_plan.md) for planned improvements
including model distillation and schema-guided extraction.

---

## Results

Pipeline output in [`results/`](results/):

| File | Description |
|------|-------------|
| [`compliance_report.json`](results/compliance_report.json) | Machine-readable report — 120 findings with classification, confidence, reasoning, remediation |
| [`compliance_report.md`](results/compliance_report.md) | Human-readable report (1,273 lines) — executive summary, all 31 hard conflicts with reasoning and remediation, soft conflicts, ambiguous findings, full compliance table |
| [`analysis.md`](results/analysis.md) | Domain analysis — raw bill provision text side-by-side with conflicting code section text and LLM reasoning for select findings |
