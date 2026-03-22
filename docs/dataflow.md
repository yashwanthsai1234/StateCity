# Legislaide Pipeline — Data Flow & Architecture

## What Are Bill Triples?

A **triple** is a structured fact in the form:

```
(Subject, Relation, Object)
```

It's the fundamental unit of a knowledge graph. Here's a real example from the bill triples:

```
("SB543_SEC4", "PROHIBITS", "discretionary_review_of_adu_permit_application")
     ^              ^                          ^
  Subject       Relation                    Object
  (who/what)    (does what)              (to what)
```

This means: *"Section 4 of SB 543 prohibits discretionary review of ADU permit applications."*

The pipeline extracts triples from **two sources**:

**Bill triples** (40 total) — legal obligations from SB 543:
```
SB543_SEC4  --- REQUIRES ---> ministerial_approval_of_adu_permit_application
SB543_SEC4  --- PROHIBITS --> discretionary_review_of_adu_permit_application
SB543_SEC9  --- PROHIBITS --> homeowner_pay_impact_fees_unpermitted_adu_pre_2020
SB543_SEC10 --- CAPS_AT ----> submission_deadline:60_days_after_adoption
SB543_SEC13 --- OVERRIDES --> conflicting_local_ordinance
```

**Code triples** (8,384 total) — existing rules from Mountain View municipal code:
```
SEC_1604    --- CAPS_AT ----> imprisonment_term:6_months
SEC_36.60.05--- DEFINES ---> accessory_dwelling_unit
SEC_8.06.05 --- PROHIBITS -> construction_activity_before_7:00_am
```

The 9 allowed relations are: `REQUIRES`, `PROHIBITS`, `PERMITS`, `CAPS_AT`, `DEFINES`, `APPLIES_TO`, `EXEMPTS`, `OVERRIDES`, `OPPOSING`

---

## Full Pipeline Flow

### High-Level Pipeline

```
+---------------------------------------------------------------------+
|                        INPUT DATA                                    |
|  +------------------+    +--------------------------------------+    |
|  |  sb543.txt (21KB)|    |  MountainViewCA...xlsx (1.3MB)       |    |
|  |  State bill text  |    |  2,932 municipal code sections       |    |
|  +--------+---------+    +-----------------+--------------------+    |
+-----------|--------------------------------|------------------------+
            |                                |
            v                                v
+---------------------------------------------------------------------+
|  STAGE 1: Parse & Structure (0.7s)                                   |
|  bill_parser.py --> 14 BillProvision objects (10 operative)          |
|  code_parser.py --> 2,932 MunicipalSection objects                   |
+----------------------------+----------------------------------------+
                             |
                             v
+---------------------------------------------------------------------+
|  STAGE 2: Triple Extraction via Claude Haiku 4.5 (was 20+ min)      |
|                                                                      |
|  bill text --> [Haiku LLM] --> 40 bill triples                       |
|                                                                      |
|  1,082 pre-filtered sections --> [Haiku LLM] --> 8,384 code triples  |
|  (keyword match: "adu", "setback", "parking", "permit", etc.)        |
|                                                                      |
|  Output: (subject, relation, object) tuples                          |
+----------------------------+----------------------------------------+
                             |
                             v
+---------------------------------------------------------------------+
|  STAGE 3: Knowledge Graph Construction (12.6s)                       |
|                                                                      |
|  8,424 triples --> NetworkX MultiDiGraph                             |
|                    +-- 8,925 nodes (source IDs + concept terms)      |
|                    +-- 8,303 edges (typed legal relations)           |
|                                                                      |
|  Saved: kg.graphml (2.4MB)                                           |
+----------------------------+----------------------------------------+
                             |
                             v
+---------------------------------------------------------------------+
|  STAGE 4: Hybrid Retrieval (7.9s)                                    |
|                                                                      |
|  For each of 10 operative bill provisions, find relevant             |
|  municipal sections using 3 retrieval methods:                       |
|                                                                      |
|  +-------------+  +------------------+  +--------------------+       |
|  | BM25 (TF-IDF|  | Dense Embeddings |  | KG Neighbor        |       |
|  | keyword     |  | OpenAI + FAISS   |  | Expansion          |       |
|  | matching)   |  | (semantic sim.)  |  | (graph traversal)  |       |
|  +------+------+  +--------+---------+  +---------+----------+       |
|         |                  |                       |                  |
|         +------------------+-----------------------+                  |
|                            v                                         |
|              +----------------------+                                |
|              |  RRF Fusion (k=60)   |                                |
|              |  Merge 3 ranked      |                                |
|              |  lists -> top 50 each|                                |
|              +----------+-----------+                                |
|                         v                                            |
|              500 candidate pairs (10 provisions x 50 sections)       |
+----------------------------+----------------------------------------+
                             |
                             v
+---------------------------------------------------------------------+
|  STAGE 5: Cross-Encoder Reranking (30.3s)                            |
|                                                                      |
|  500 pairs --> ms-marco-MiniLM-L-6-v2 (on Apple MPS GPU)            |
|            --> score each (provision, section) pair                   |
|            --> + graph proximity boost (+0.1 if KG neighbors)        |
|            --> keep top 12 per provision                              |
|                                                                      |
|  Output: 120 pairs (10 provisions x 12 sections)                     |
+----------------------------+----------------------------------------+
                             |
                             v
+---------------------------------------------------------------------+
|  STAGE 6: Conflict Pre-Detection (0.0s)                              |
|                                                                      |
|  Check KG for structural signals:                                    |
|  - STRUCTURAL: bill PROHIBITS X, code PERMITS X (or vice versa)      |
|  - NUMERICAL:  bill CAPS_AT metric:30_days, code CAPS_AT metric:60   |
|  - EXEMPTION:  bill EXEMPTS X, code doesn't                          |
|                                                                      |
|  Result: 0/120 flagged (triples were too truncated)                  |
+----------------------------+----------------------------------------+
                             |
                             v
+---------------------------------------------------------------------+
|  STAGE 7: LLM NLI Classification (890.6s)                            |
|                                                                      |
|  For each of 120 pairs:                                              |
|  +-------------------------------------------------------------+    |
|  |  Prompt to Claude Haiku 4.5:                                 |    |
|  |  "Given this bill provision: [SB543 text]                    |    |
|  |   And this municipal code section: [MV code text]            |    |
|  |   Classify as one of:                                        |    |
|  |   HARD_CONFLICT | SOFT_CONFLICT | AMBIGUOUS |                |    |
|  |   PARTIAL_COMPLIANCE | FULL_COMPLIANCE"                      |    |
|  +-------------------------------------------------------------+    |
|                                                                      |
|  Results:  39 HARD_CONFLICT                                          |
|             6 SOFT_CONFLICT                                          |
|            18 AMBIGUOUS                                              |
|             7 PARTIAL_COMPLIANCE                                     |
|            50 FULL_COMPLIANCE                                        |
+----------------------------+----------------------------------------+
                             |
                             v
+---------------------------------------------------------------------+
|  STAGE 8: Report Generation (0.0s)                                   |
|                                                                      |
|  120 classified pairs --> compliance_report.json (984KB)             |
|                                                                      |
|  Each finding contains:                                              |
|  - provision_id, section_id                                          |
|  - classification (HARD_CONFLICT, etc.)                              |
|  - explanation (LLM reasoning)                                       |
|  - bill provision text + code section text                           |
+---------------------------------------------------------------------+
```

### Data Shape Transformations

```
sb543.txt ------------------> 14 BillProvisions --> 40 bill triples ---+
(raw text)                    (dataclass objects)    (S, R, O tuples)  |
                                                                       |
MountainView.xlsx ----------> 2,932 MunicipalSections --> 8,384 code   |
(Excel spreadsheet)           (dataclass objects)    triples ----------+
                                                                       |
                              +----------------------------------------+
                              v
                    8,424 triples total
                              |
                              v
                    KG: 8,925 nodes + 8,303 edges
                              |
                              v
            +-----------------+------------------+
            v                 v                  v
        BM25 ranks      Dense ranks        KG neighbors
            +-----------------+------------------+
                              v
                    500 candidate pairs
                              |
                              v (cross-encoder rerank)
                    120 reranked pairs
                              |
                              v (LLM classification)
                    120 classified findings
                              |
                              v
                    compliance_report.json
```

### Why Triples Matter — The Conflict Detection Logic

```
BILL says:                           CODE says:
SB543_SEC4                           SEC_36.60.05
  +-- PROHIBITS                        +-- REQUIRES
  |   discretionary_review             |   planning_commission_review
  |                                    |
  +-- REQUIRES                         +-- CAPS_AT
  |   ministerial_approval             |   parking:2_spaces_per_unit
  |                                    |
  +-- CAPS_AT                          +-- REQUIRES
      review_period:60_days                design_review_approval

         |                                      |
         +----------+            +--------------+
                    v            v
              +-------------------------+
              |   CONFLICT DETECTED!    |
              |                         |
              | Bill PROHIBITS          |
              | discretionary review    |
              |        vs               |
              | Code REQUIRES           |
              | planning commission     |
              | review (discretionary)  |
              |                         |
              | -> HARD_CONFLICT        |
              +-------------------------+
```

The triples turn unstructured legal text into structured facts that can be compared programmatically in Stage 6 (graph-based pre-detection) and give the LLM focused context in Stage 7 (NLI classification).

---

## Output File Locations

```
data/
+-- bills/
|   +-- sb543.txt                              21 KB   <-- input bill text
+-- municipal_code/
|   +-- MountainViewCA...EXPORT20260316.xlsx   1.3 MB  <-- input municipal code
+-- output/
    +-- triples/
    |   +-- bill_triples.json                  4.1 KB  <-- 40 bill triples
    |   +-- code_triples.json                  771 KB  <-- 8,384 code triples
    +-- graph/
    |   +-- kg.graphml                         2.4 MB  <-- knowledge graph
    +-- embeddings_cache/
    |   +-- embeddings_cache.json              91 MB   <-- 2,932 OpenAI embeddings
    +-- candidates/
    |   +-- candidates.json                    727 KB  <-- 120 reranked pairs
    |   +-- verdicts.json                      365 KB  <-- NLI classifications
    +-- report/
        +-- compliance_report.json             984 KB  <-- final report (120 findings)
```

## Stage Timing Breakdown

| Stage | Time | % of Total |
|-------|------|-----------|
| 7. NLI Classification | 890.6s | 94.5% |
| 5. Cross-Encoder Reranking | 30.3s | 3.2% |
| 3. Knowledge Graph | 12.6s | 1.3% |
| 4. Hybrid Retrieval | 7.9s | 0.8% |
| 1. Parse & Structure | 0.7s | 0.1% |
| 2, 6, 8 | ~0s | ~0% |
| **Total** | **942.2s** | **100%** |
