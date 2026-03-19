# ARCHITECTURE.md

## Municipal Code Compliance Detection System
### Knowledge Graph-Enhanced Pipeline for SB 543 vs. Mountain View Municipal Code

```
 ╔═══════════════════════════════════════════════════════════════════════╗
 ║          LEGISLAIDE — COMPLIANCE DETECTION ENGINE                    ║
 ║          SB 543 (ADU/JADU) × Mountain View Municipal Code           ║
 ╚═══════════════════════════════════════════════════════════════════════╝
```

**Author:** Yash Venkatesh
**Date:** March 2026
**Bill Under Analysis:** SB 543 — Accessory Dwelling Units and Junior Accessory Dwelling Units
**Target Municipality:** Mountain View, CA

---

## Table of Contents

1. [The Problem We Are Solving](#1-the-problem-we-are-solving)
2. [Why SB 543](#2-why-sb-543)
3. [System Overview — The Complete Pipeline](#3-system-overview--the-complete-pipeline)
4. [Tech Stack](#4-tech-stack)
5. [Stage 1: Parse & Structure](#5-stage-1-parse--structure)
6. [Stage 2: Triple Extraction via Claude Haiku](#6-stage-2-triple-extraction-via-claude-haiku)
7. [Stage 3: Knowledge Graph Construction](#7-stage-3-knowledge-graph-construction)
8. [Stage 4: Hybrid Retrieval (BM25 + Dense + KG + RRF)](#8-stage-4-hybrid-retrieval-bm25--dense--kg--rrf)
9. [Stage 5: Cross-Encoder Reranking + Graph Proximity](#9-stage-5-cross-encoder-reranking--graph-proximity)
10. [Stage 6: Graph-Based Conflict Pre-Detection](#10-stage-6-graph-based-conflict-pre-detection)
11. [Stage 7: LLM Legal NLI with Chain-of-Thought](#11-stage-7-llm-legal-nli-with-chain-of-thought)
12. [Stage 8: Report Generation](#12-stage-8-report-generation)
13. [The tmux Subprocess Architecture](#13-the-tmux-subprocess-architecture)
14. [Project File Structure](#14-project-file-structure)
15. [Data Flow Diagrams](#15-data-flow-diagrams)
16. [Cost Analysis](#16-cost-analysis)
17. [Error Handling & Edge Cases](#17-error-handling--edge-cases)
18. [Evaluation & Testing Strategy](#18-evaluation--testing-strategy)

---

## 1. The Problem We Are Solving

When California passes a new state bill, every city in the state must check whether their
municipal code still complies with the new law. Today this is done manually by city attorneys —
expensive, slow, and error-prone. A single missed conflict can expose a city to lawsuits,
state enforcement actions, and operational chaos.

This system automates that detection. Given a state bill and a city's municipal code, it
produces a structured compliance report identifying every section of the code that conflicts
with, partially complies with, or is fully consistent with the bill's requirements.

The core insight: **this is not a text similarity problem — it is a logical entailment problem.**
Two texts can discuss the same topic (high cosine similarity) and be perfectly compliant. Two
texts can use completely different vocabulary and be in direct conflict. We need a pipeline that
goes beyond "these look similar" to "these logically contradict each other."

```
 THE FUNDAMENTAL PROBLEM
 ========================

 STATE BILL (SB 543)                    MOUNTAIN VIEW CODE
 ┌────────────────────────┐             ┌────────────────────────┐
 │ "No impact fees shall  │             │ "ADU applications      │
 │  be imposed on ADUs    │    vs.      │  shall be subject to   │
 │  with 750 sq ft or     │             │  all applicable fees   │
 │  less..."              │             │  as adopted in the     │
 │                        │             │  city's master fee     │
 │  = THE INTERFACE       │             │  schedule"             │
 │    (what cities must   │             │                        │
 │     comply with)       │             │  = THE IMPLEMENTATION  │
 │                        │             │    (what the city      │
 └────────────────────────┘             │     currently does)    │
                                        └────────────────────────┘

 QUESTION: Does the implementation conform to the interface?
```

---

## 2. Why SB 543

SB 543 (2025-2026 session) is the strongest bill choice for demonstrating this pipeline because
it produces the exact kinds of conflicts the knowledge graph architecture is designed to detect:

**Numerical conflicts** — SB 543 caps fees, sets size thresholds, and imposes day-count deadlines
that can be compared directly against Mountain View's existing numbers.

**Logical contradictions** — SB 543 PROHIBITS things that Mountain View's code REQUIRES (fire
sprinklers, certain fees, discretionary review). These become opposing edges in the knowledge
graph.

**Scope alignment** — Mountain View has a dedicated ADU division (SEC. 36.12.60 through
SEC. 36.12.120) plus building code sections (Ch. 8) and permit procedures (SEC. 8.18.05) that
directly map to SB 543's provisions.

**Compliance spectrum coverage** — SB 543 will produce all five classification types (hard
conflict, soft conflict, ambiguous, partial compliance, full compliance), demonstrating the
system's nuance.

```
 SB 543 CONFLICT SURFACE AREA IN MOUNTAIN VIEW CODE

 CHAPTER 36 — ZONING
 ├── SEC. 36.12.60-120  ADU/JADU standards .............. DIRECT HIT
 ├── SEC. 36.12.75      Maximum number of units ......... DIRECT HIT
 ├── SEC. 36.12.80      Single-family ADU provisions .... DIRECT HIT
 ├── SEC. 36.12.85      Multi-family ADU provisions ..... DIRECT HIT
 ├── SEC. 36.12.90      JADU provisions ................. DIRECT HIT
 ├── SEC. 36.12.95      Parking exceptions .............. DIRECT HIT
 └── SEC. 36.12.115     Utilities ....................... PERIPHERAL

 CHAPTER 8 — BUILDING CODE
 ├── SEC. 8.18.05       ADU review process/timeline ..... DIRECT HIT
 ├── SEC. 8.40.15       Fire sprinklers 1-2 family ...... DIRECT HIT
 ├── SEC. 8.72.05       EV charging ADUs ................ PERIPHERAL
 └── SEC. 8.94.05       Space conditioning ADUs ......... PERIPHERAL

 CHAPTER 43/47 — FEES
 └── SEC. 43.8 / 47.19  Fee exemptions .................. DIRECT HIT
```

---

## 3. System Overview — The Complete Pipeline

The system follows an 8-stage funnel that progressively narrows from the full corpus to
high-confidence conflict verdicts. Each stage uses the cheapest effective technique. LLM calls
are reserved only for tasks that require genuine reasoning.

```
 ╔═══════════════════════════════════════════════════════════════════════════════════╗
 ║                    COMPLETE SYSTEM PIPELINE — VERTICAL FLOW                      ║
 ╠═══════════════════════════════════════════════════════════════════════════════════╣
 ║                                                                                  ║
 ║   ┌────────────────────┐          ┌────────────────────┐                         ║
 ║   │  Mountain View     │          │  SB 543 Bill       │                         ║
 ║   │  Municipal Code    │          │  (full text from    │                         ║
 ║   │  (.xlsx, 3462 rows)│          │   legislature.ca)   │                         ║
 ║   └─────────┬──────────┘          └─────────┬──────────┘                         ║
 ║             │                               │                                    ║
 ║             ▼                               ▼                                    ║
 ║   ┌─────────────────────────────────────────────────────────┐                    ║
 ║   │  STAGE 1: PARSE & STRUCTURE                             │  pandas + regex    ║
 ║   │  • xlsx → MunicipalSection objects (N ≈ 2,900)          │  $0.00             ║
 ║   │  • bill text → BillProvision objects (M ≈ 15-25)        │                    ║
 ║   │  • classify provisions: MANDATE | PROHIBITION |         │                    ║
 ║   │    PREEMPTION | DEFINITION | FINDING                    │                    ║
 ║   └────────────────────────┬────────────────────────────────┘                    ║
 ║                            │                                                     ║
 ║                            ▼                                                     ║
 ║   ┌─────────────────────────────────────────────────────────┐                    ║
 ║   │  STAGE 2: TRIPLE EXTRACTION (via tmux subprocess)       │  Claude Haiku      ║
 ║   │  • Each provision/section → (subj, relation, obj)       │  ~$0.05            ║
 ║   │  • Constrained relation vocabulary (9 types)            │                    ║
 ║   │  • Parallel Haiku calls managed by tmux workers         │                    ║
 ║   └────────────────────────┬────────────────────────────────┘                    ║
 ║                            │                                                     ║
 ║                            ▼                                                     ║
 ║   ┌─────────────────────────────────────────────────────────┐                    ║
 ║   │  STAGE 3: KNOWLEDGE GRAPH CONSTRUCTION                  │  NetworkX          ║
 ║   │  • Merge all triples into directed graph                │  $0.00             ║
 ║   │  • Concept nodes shared between bill & code             │                    ║
 ║   │  • ~200-500 nodes, ~400-1000 edges                      │                    ║
 ║   └────────────────────────┬────────────────────────────────┘                    ║
 ║                            │                                                     ║
 ║                            ▼                                                     ║
 ║   ┌─────────────────────────────────────────────────────────┐                    ║
 ║   │  STAGE 4: HYBRID RETRIEVAL                              │  BM25 + FAISS      ║
 ║   │  • BM25 sparse matching (lexical)                       │  + KG neighbors    ║
 ║   │  • Dense embedding similarity (semantic)                │  ~$0.001           ║
 ║   │  • KG neighbor expansion (structural)                   │                    ║
 ║   │  • Reciprocal Rank Fusion → top 50 candidate pairs      │                    ║
 ║   └────────────────────────┬────────────────────────────────┘                    ║
 ║                            │                                                     ║
 ║                            ▼                                                     ║
 ║   ┌─────────────────────────────────────────────────────────┐                    ║
 ║   │  STAGE 5: CROSS-ENCODER RERANK                          │  MiniLM (local)    ║
 ║   │  • Deep pairwise relevance scoring                      │  $0.00             ║
 ║   │  • Graph proximity boost (shared concept nodes)         │                    ║
 ║   │  • 50 → top 12 candidate pairs                          │                    ║
 ║   └────────────────────────┬────────────────────────────────┘                    ║
 ║                            │                                                     ║
 ║                            ▼                                                     ║
 ║   ┌─────────────────────────────────────────────────────────┐                    ║
 ║   │  STAGE 6: GRAPH-BASED CONFLICT PRE-DETECTION            │  NetworkX          ║
 ║   │  • Traverse graph for opposing edges on shared nodes    │  $0.00             ║
 ║   │  • REQUIRES vs PROHIBITS → structural conflict          │                    ║
 ║   │  • CAPS_AT comparisons → numerical conflict             │                    ║
 ║   │  • Annotate each pair with structural flags + triples   │                    ║
 ║   └────────────────────────┬────────────────────────────────┘                    ║
 ║                            │                                                     ║
 ║                            ▼                                                     ║
 ║   ┌─────────────────────────────────────────────────────────┐                    ║
 ║   │  STAGE 7: LLM LEGAL NLI + CHAIN-OF-THOUGHT             │  Claude Haiku      ║
 ║   │  • Triple-augmented structured prompt                   │  ~$0.08            ║
 ║   │  • Pre-extracted triples injected → reduced hallucination│                   ║
 ║   │  • 5-point classification per pair                      │                    ║
 ║   │  • Remediation suggestions                              │                    ║
 ║   └────────────────────────┬────────────────────────────────┘                    ║
 ║                            │                                                     ║
 ║                            ▼                                                     ║
 ║   ┌─────────────────────────────────────────────────────────┐                    ║
 ║   │  STAGE 8: REPORT GENERATION                             │  Python + Haiku    ║
 ║   │  • Aggregate verdicts into structured JSON              │  ~$0.01            ║
 ║   │  • Executive summary + detailed findings                │                    ║
 ║   │  • KG triples embedded for auditability                 │                    ║
 ║   └────────────────────────┬────────────────────────────────┘                    ║
 ║                            │                                                     ║
 ║                            ▼                                                     ║
 ║                  ┌──────────────────┐                                            ║
 ║                  │  compliance      │                                            ║
 ║                  │  _report.json    │                                            ║
 ║                  └──────────────────┘                                            ║
 ║                                                                                  ║
 ║   TOTAL COST PER BILL: ~$0.15                                                   ║
 ╚══════════════════════════════════════════════════════════════════════════════════╝
```

---

## 4. Tech Stack

```
 ┌─────────────────────────────────────────────────────────────────────────┐
 │                         TECH STACK                                      │
 ├─────────────────┬───────────────────────────────────────────────────────┤
 │  LAYER          │  TECHNOLOGY                                           │
 ├─────────────────┼───────────────────────────────────────────────────────┤
 │  Language        │  Python 3.11+                                        │
 │  Package Mgmt    │  pip + requirements.txt                              │
 │  Data Parsing    │  pandas, openpyxl                                    │
 │  Text Processing │  regex, spaCy (optional for NER)                     │
 │  Embeddings      │  OpenAI text-embedding-3-small                       │
 │  Sparse Retrieval│  rank_bm25                                           │
 │  Dense Retrieval │  faiss-cpu                                           │
 │  Reranking       │  sentence-transformers (cross-encoder/ms-marco-      │
 │                  │  MiniLM-L-6-v2)                                      │
 │  Knowledge Graph │  NetworkX                                            │
 │  LLM (cheap)     │  Claude Haiku (anthropic SDK)                        │
 │  LLM (reasoning) │  Claude Haiku (anthropic SDK) — triple-augmented     │
 │  Process Mgmt    │  tmux + subprocess (parallel Haiku workers)          │
 │  Testing         │  pytest                                              │
 │  Output          │  JSON (structured compliance report)                 │
 │  Visualization   │  matplotlib/pyvis (optional graph viz)               │
 ├─────────────────┼───────────────────────────────────────────────────────┤
 │  EXTERNAL APIs   │  Anthropic API (Claude Haiku only)                   │
 │                  │  OpenAI API (embeddings only)                        │
 ├─────────────────┼───────────────────────────────────────────────────────┤
 │  RUNS LOCALLY    │  BM25, FAISS, MiniLM cross-encoder, NetworkX,        │
 │                  │  pandas, all graph operations                        │
 └─────────────────┴───────────────────────────────────────────────────────┘
```

### Why Claude Haiku for Everything (Not Sonnet)

The original architecture docs proposed Claude Sonnet for the final NLI stage. For this
assessment, we use **Haiku throughout** for two reasons:

1. **Cost efficiency** — Haiku is ~10x cheaper than Sonnet. The knowledge graph triple
   injection narrows the LLM's reasoning task enough that Haiku can handle it with high
   accuracy. Without the KG, you'd need Sonnet. With the KG, Haiku suffices.

2. **Speed** — Haiku's latency is ~3x lower than Sonnet, critical when running 12+
   classification calls sequentially.

The KG is what makes Haiku viable for the reasoning stage. The triples pre-digest the
logical structure, so the LLM confirms rather than discovers.

---

## 5. Stage 1: Parse & Structure

This stage transforms raw input files into structured Python objects. No LLM calls — purely
deterministic parsing with pandas and regex.

### 5.1 Municipal Code Parsing

The Mountain View spreadsheet has 3,462 rows with columns: `Url`, `NodeId`, `Title`,
`Subtitle`, `Content`. We parse this into `MunicipalSection` dataclass instances.

```
 MUNICIPAL CODE PARSING FLOW

 ┌──────────────────────────────────────────────────────────────┐
 │  MountainViewCACodeofOrdinancesEXPORT20260316.xlsx           │
 │  (3,462 rows × 5 columns)                                   │
 └──────────────┬───────────────────────────────────────────────┘
                │
                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │  pandas.read_excel()                                         │
 │  • Skip row 1 (empty), use row 2 as header                  │
 │  • Drop rows with empty Content                             │
 │  • Strip whitespace, normalize line breaks                  │
 └──────────────┬───────────────────────────────────────────────┘
                │
                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │  HIERARCHY EXTRACTION (from NodeId)                          │
 │                                                              │
 │  NodeId = "PTITHCH_ARTIINSU_S100NA"                         │
 │  → Part: PTITHCH (The Charter)                              │
 │  → Article: ARTIINSU (Incorporation and Succession)         │
 │  → Section: S100NA (Section 100)                            │
 │                                                              │
 │  NodeId = "PTIICOOR_CH36ZO_ARTIIIESAM_DIV10ACDWUN_S36.12.80"│
 │  → Chapter: 36 (Zoning)                                     │
 │  → Article: III (Establishment of Districts...)             │
 │  → Division: 10 (Accessory Dwelling Units)                  │
 │  → Section: 36.12.80                                        │
 └──────────────┬───────────────────────────────────────────────┘
                │
                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │  DOMAIN TAGGING                                              │
 │  • Chapter 36 → "zoning"                                    │
 │  • Chapter 8  → "building_code"                             │
 │  • Chapter 43 → "fees"                                      │
 │  • Chapter 14 → "fire_code"                                 │
 │  Used for pre-filtering during retrieval                    │
 └──────────────┬───────────────────────────────────────────────┘
                │
                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │  MunicipalSection                                            │
 │  {                                                           │
 │    id: "SEC_36.12.80"                                       │
 │    title: "SEC. 36.12.80."                                  │
 │    subtitle: "Provisions applicable to single-family ADUs"  │
 │    chapter: "36"                                            │
 │    division: "10"                                           │
 │    domain: "zoning"                                         │
 │    content: "Except as provided in subsection 36.12.95..."  │
 │    url: "https://library.municode.com/..."                  │
 │    word_count: 342                                          │
 │  }                                                           │
 │  × ~2,900 sections                                          │
 └──────────────────────────────────────────────────────────────┘
```

### 5.2 Bill Parsing

SB 543 is fetched from the California Legislature website and split into individual operative
provisions. The parser distinguishes between provisions that create legal obligations and those
that don't.

```
 BILL PARSING FLOW

 ┌──────────────────────────────────────────────────────────────┐
 │  SB 543 (full text from leginfo.legislature.ca.gov)          │
 └──────────────┬───────────────────────────────────────────────┘
                │
                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │  SECTION SPLITTING                                           │
 │  Split on "SECTION X." or "SEC. X." boundaries              │
 │  Each section becomes a candidate provision                 │
 └──────────────┬───────────────────────────────────────────────┘
                │
                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │  PROVISION CLASSIFICATION (regex-based)                      │
 │                                                              │
 │  ┌──────────────┬──────────────────────────────────────┐     │
 │  │ Type         │ Detection Pattern                    │     │
 │  ├──────────────┼──────────────────────────────────────┤     │
 │  │ MANDATE      │ "shall", "must", "is required to"   │     │
 │  │ PROHIBITION  │ "shall not", "may not",             │     │
 │  │              │ "is prohibited", "no ... shall"     │     │
 │  │ PREEMPTION   │ "notwithstanding", "supersedes",    │     │
 │  │              │ "regardless of any local"           │     │
 │  │ DEFINITION   │ "means", "is defined as",           │     │
 │  │              │ "for purposes of this"              │     │
 │  │ FINDING      │ "the legislature finds",            │     │
 │  │              │ "it is the intent"                  │     │
 │  └──────────────┴──────────────────────────────────────┘     │
 │                                                              │
 │  Only MANDATE, PROHIBITION, and PREEMPTION provisions       │
 │  generate legal obligations → passed to downstream stages   │
 │  DEFINITION provisions → stored for reference               │
 │  FINDING provisions → discarded (no legal force)            │
 └──────────────┬───────────────────────────────────────────────┘
                │
                ▼
 ┌──────────────────────────────────────────────────────────────┐
 │  BillProvision                                               │
 │  {                                                           │
 │    id: "SB543_SEC2_b"                                       │
 │    bill: "SB 543"                                           │
 │    section_ref: "Section 2(b)"                              │
 │    type: PROHIBITION                                        │
 │    text: "No development impact fees shall be imposed..."   │
 │    keywords: ["impact_fee", "adu", "750_sqft"]              │
 │  }                                                           │
 │  × ~15-25 operative provisions                              │
 └──────────────────────────────────────────────────────────────┘
```

---

## 6. Stage 2: Triple Extraction via Claude Haiku

This is where the knowledge graph begins. Each parsed provision and each relevant municipal code
section is sent to Claude Haiku with a constrained extraction prompt. Haiku returns structured
`(subject, relation, object)` triples.

### 6.1 The Relation Vocabulary

The relation set is deliberately small (9 types) and legally meaningful. Constraining the
vocabulary ensures opposing relations can be detected programmatically — no fuzzy matching needed.

```
 RELATION VOCABULARY

 ┌─────────────┬──────────────────────────────────────┬──────────────────┐
 │ Relation    │ Meaning                              │ Opposing Relation│
 ├─────────────┼──────────────────────────────────────┼──────────────────┤
 │ REQUIRES    │ Mandates X must exist or be done     │ PROHIBITS        │
 │ PROHIBITS   │ Forbids X from existing or being done│ REQUIRES         │
 │ CAPS_AT     │ Sets a maximum threshold for X       │ EXCEEDS (num.)   │
 │ PERMITS     │ Allows X (no conflict possible)      │ —                │
 │ OVERRIDES   │ Preempts a specific existing law     │ N/A (supremacy)  │
 │ AMENDS      │ Modifies existing statutory language │ N/A (procedural) │
 │ APPLIES_TO  │ Scopes an obligation to a domain     │ N/A (structural) │
 │ DEFINES     │ Establishes meaning of a term        │ N/A (definitional│
 │ EXEMPTS     │ Carves out an exception for X        │ REQUIRES (partial│
 └─────────────┴──────────────────────────────────────┴──────────────────┘
```

### 6.2 Extraction Prompt

```
 ┌─────────────────────────────────────────────────────────────────────────┐
 │  PROMPT TO CLAUDE HAIKU (per provision/section):                        │
 │                                                                         │
 │  "Extract all legal obligations from the following text as structured   │
 │   triples in the form (subject, relation, object).                     │
 │                                                                         │
 │   Use ONLY these relation types:                                        │
 │   REQUIRES, PROHIBITS, CAPS_AT, PERMITS, OVERRIDES, AMENDS,           │
 │   APPLIES_TO, DEFINES, EXEMPTS                                         │
 │                                                                         │
 │   For CAPS_AT, always include the numerical value in the object.       │
 │   For APPLIES_TO, specify the domain/entity type.                      │
 │                                                                         │
 │   TEXT:                                                                 │
 │   {provision_or_section_text}                                           │
 │                                                                         │
 │   Return JSON array of triples:                                         │
 │   [{'subject': '...', 'relation': '...', 'object': '...'}]"           │
 └─────────────────────────────────────────────────────────────────────────┘
```

### 6.3 Example Extraction

```
 INPUT (SB 543, Section on impact fees):
 "No development impact fees shall be imposed on an accessory dwelling
  unit with a gross floor area of 750 square feet or less."

 OUTPUT (from Haiku):
 [
   { "subject": "SB543",     "relation": "PROHIBITS",  "object": "impact_fees_on_adu_le_750sqft" },
   { "subject": "SB543",     "relation": "CAPS_AT",    "object": "adu_impact_fee_exempt_threshold:750sqft" },
   { "subject": "SB543",     "relation": "APPLIES_TO", "object": "accessory_dwelling_units" }
 ]

 INPUT (MV Code SEC. 8.18.05):
 "...shall be reviewed ministerially and approved or denied through
  the building permit process within sixty (60) days of submittal
  of a complete application and payment of all required permit fees
  as adopted in the city's master fee schedule."

 OUTPUT (from Haiku):
 [
   { "subject": "SEC_8.18.05", "relation": "REQUIRES",   "object": "ministerial_review_adu" },
   { "subject": "SEC_8.18.05", "relation": "CAPS_AT",    "object": "review_period:60_days" },
   { "subject": "SEC_8.18.05", "relation": "REQUIRES",   "object": "permit_fees_per_master_schedule" },
   { "subject": "SEC_8.18.05", "relation": "APPLIES_TO", "object": "accessory_dwelling_units" }
 ]
```

---

## 7. Stage 3: Knowledge Graph Construction

All extracted triples are merged into a single directed graph using NetworkX. This is where
conflicts become structurally visible.

```
 GRAPH CONSTRUCTION

 ┌──────────────────────────────────────────────────────────────────────┐
 │                                                                      │
 │  BILL TRIPLES ──────┐                                               │
 │  (from Stage 2)      │                                               │
 │                      ├──▶  NetworkX DiGraph                          │
 │  CODE TRIPLES ──────┘      • Node types: SOURCE, CONCEPT            │
 │  (from Stage 2)             • Edge types: the 9 relation types       │
 │                             • ~200-500 nodes                         │
 │                             • ~400-1000 edges                        │
 │                                                                      │
 │  NODE TYPES:                                                         │
 │  ┌──────────┐  ┌──────────┐  ┌────────────────────────────────┐     │
 │  │ SOURCE   │  │ SOURCE   │  │ CONCEPT                        │     │
 │  │ SB543_2b │  │SEC_36.12 │  │ impact_fees_on_adu_le_750sqft  │     │
 │  │ (bill)   │  │  .80     │  │ (shared between bill & code)   │     │
 │  │          │  │ (code)   │  │                                │     │
 │  └──────────┘  └──────────┘  └────────────────────────────────┘     │
 │                                                                      │
 │  CONCEPT NODE NORMALIZATION:                                         │
 │  • Lowercase, strip articles                                        │
 │  • Merge synonyms: "impact fee" = "development fee"                 │
 │  • Cluster by APPLIES_TO domain overlap                             │
 │  • Key: same concept node must be reachable from both               │
 │    bill source nodes and code source nodes for conflict detection   │
 │                                                                      │
 └──────────────────────────────────────────────────────────────────────┘


 EXAMPLE SUBGRAPH — FEE CONFLICT

          SB543_2b                             SEC_8.18.05
          (bill)                               (code)
            │                                      │
            │ PROHIBITS                            │ REQUIRES
            │                                      │
            ▼                                      ▼
    ┌───────────────┐                    ┌──────────────────┐
    │ impact_fees   │                    │  permit_fees_per │
    │ _on_adu_le    │◄── same concept ──►│  _master_schedule│
    │ _750sqft      │    cluster         │                  │
    └───────────────┘                    └──────────────────┘
            │                                      │
            └──────────────┬───────────────────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │  adu_permit_fees│  (merged concept node)
                  │                 │
                  │  PROHIBITS ◄── SB543_2b
                  │  REQUIRES  ◄── SEC_8.18.05
                  │                 │
                  │  ⚡ CONFLICT ⚡ │
                  └─────────────────┘
```

---

## 8. Stage 4: Hybrid Retrieval (BM25 + Dense + KG + RRF)

For each bill provision, we generate candidate municipal code sections using three independent
retrieval signals, then fuse them with Reciprocal Rank Fusion.

```
 HYBRID RETRIEVAL — THREE SIGNALS FUSED

 BILL PROVISION (1 of ~20)
 ┌──────────────────────────────────────────────────────────────────────┐
 │ "No development impact fees shall be imposed on an accessory        │
 │  dwelling unit with a gross floor area of 750 square feet or less"  │
 └───────┬──────────────────────┬──────────────────────┬───────────────┘
         │                      │                      │
         ▼                      ▼                      ▼
 ┌──────────────┐    ┌──────────────────┐    ┌──────────────────┐
 │   SIGNAL 1   │    │    SIGNAL 2      │    │    SIGNAL 3      │
 │   BM25       │    │    Dense Embed   │    │    KG Neighbor   │
 │  (lexical)   │    │   (semantic)     │    │  (structural)    │
 │              │    │                  │    │                  │
 │ tokenize →   │    │ embed with       │    │ from the KG,     │
 │ TF-IDF match │    │ text-embedding   │    │ find all code    │
 │ on "impact", │    │ -3-small →       │    │ source nodes     │
 │ "fee", "adu",│    │ cosine sim vs    │    │ that share       │
 │ "750", "sqft"│    │ all code section │    │ concept nodes    │
 │              │    │ embeddings in    │    │ with this bill   │
 │              │    │ FAISS index      │    │ provision        │
 │              │    │                  │    │                  │
 │ FINDS:       │    │ FINDS:           │    │ FINDS:           │
 │ exact term   │    │ semantically     │    │ structurally     │
 │ matches      │    │ related even     │    │ related even     │
 │              │    │ with different   │    │ if no shared     │
 │              │    │ vocabulary       │    │ terms or         │
 │              │    │                  │    │ embeddings       │
 └──────┬───────┘    └────────┬─────────┘    └────────┬─────────┘
        │                     │                       │
        │ rank list           │ rank list              │ rank list
        │                     │                       │
        ▼                     ▼                       ▼
 ┌──────────────────────────────────────────────────────────────────────┐
 │                   RECIPROCAL RANK FUSION (RRF)                       │
 │                                                                      │
 │  For each code section d:                                            │
 │                                                                      │
 │                         1                                            │
 │  RRF(d) =  Σ   ─────────────────                                    │
 │           i∈S   k + rank_i(d)                                        │
 │                                                                      │
 │  where S = {BM25, Dense, KG},  k = 60                               │
 │                                                                      │
 │  WHY RRF:                                                            │
 │  • BM25 scores range 0-25, cosine sim ranges -1 to 1                │
 │  • These are incommensurable — can't just average them              │
 │  • RRF is rank-based → agnostic to score distributions              │
 │  • Research shows hybrid+RRF achieves ~85% recall vs 65-72% alone   │
 └────────────────────────────┬─────────────────────────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │  Top 50 candidate│
                    │  (prov, section) │
                    │  pairs           │
                    └──────────────────┘
```

---

## 9. Stage 5: Cross-Encoder Reranking + Graph Proximity

The retrieval stage optimizes for recall (don't miss anything). The reranking stage optimizes for
precision (remove noise). We combine a cross-encoder's deep relevance score with the knowledge
graph's structural proximity signal.

```
 CROSS-ENCODER + GRAPH PROXIMITY RERANKING

 For each of the 50 candidate pairs:

 ┌──────────────────────────────────────────────────────────────────┐
 │  CROSS-ENCODER (ms-marco-MiniLM-L-6-v2, local, 22M params)     │
 │                                                                  │
 │  Input:  "[CLS] {provision_text} [SEP] {section_text}"          │
 │                                                                  │
 │  Unlike bi-encoders (which encode query and doc separately),    │
 │  cross-encoders concatenate them and apply full cross-attention │
 │  between every token pair. This catches nuances that separate   │
 │  embeddings miss.                                                │
 │                                                                  │
 │  Output: relevance_score ∈ [0.0, 1.0]                           │
 └────────────────────────────────┬─────────────────────────────────┘
                                  │
 ┌────────────────────────────────┤
 │                                │
 │  GRAPH PROXIMITY BOOST         │
 │                                │
 │  For the same pair, compute:   │
 │  • shared_concepts: count of   │
 │    concept nodes reachable     │
 │    from both the bill          │
 │    provision and the code      │
 │    section in the KG           │
 │  • shortest_path: min hops     │
 │    between provision and       │
 │    section source nodes        │
 │  • opposing_edges: boolean     │
 │    (any REQUIRES↔PROHIBITS?)   │
 │                                │
 │  graph_score = normalize(      │
 │    shared_concepts,            │
 │    1/shortest_path,            │
 │    opposing_edges * 2.0        │
 │  )                             │
 └────────────────────────────────┤
                                  │
                                  ▼
 ┌──────────────────────────────────────────────────────────────────┐
 │  FUSION                                                          │
 │                                                                  │
 │  final_score = α × cross_encoder_score + (1-α) × graph_score   │
 │                                                                  │
 │  α = 0.7 (cross-encoder dominates, graph is a tiebreaker/boost) │
 │                                                                  │
 │  Sort by final_score descending → take top 12                   │
 └──────────────────────────────────────────────────────────────────┘
```

---

## 10. Stage 6: Graph-Based Conflict Pre-Detection

Before calling the LLM, we run a deterministic graph traversal to flag structural conflicts.
This is the knowledge graph's highest-value contribution — it catches conflicts that embedding
similarity alone would miss and gives the LLM a head start.

```
 GRAPH CONFLICT PRE-DETECTION ALGORITHM

 ┌──────────────────────────────────────────────────────────────────────┐
 │                                                                      │
 │  ALGORITHM: find_graph_conflicts(G, candidate_pairs)                │
 │                                                                      │
 │  for each (provision, section) in candidate_pairs:                  │
 │                                                                      │
 │      # Get all concept nodes reachable from this provision          │
 │      bill_concepts = {                                              │
 │          target for (provision, target, data) in G.edges(data=True) │
 │          if data['type'] in LEGAL_RELATIONS                         │
 │      }                                                              │
 │                                                                      │
 │      # Get all concept nodes reachable from this section            │
 │      code_concepts = {                                              │
 │          target for (section, target, data) in G.edges(data=True)   │
 │          if data['type'] in LEGAL_RELATIONS                         │
 │      }                                                              │
 │                                                                      │
 │      # Find shared concept nodes                                    │
 │      shared = bill_concepts & code_concepts                         │
 │                                                                      │
 │      for concept in shared:                                         │
 │          bill_rels = get_incoming_relations(G, concept, provision)   │
 │          code_rels = get_incoming_relations(G, concept, section)     │
 │                                                                      │
 │          # Check 1: Opposing relations                              │
 │          if (REQUIRES in bill_rels and PROHIBITS in code_rels) or   │
 │             (PROHIBITS in bill_rels and REQUIRES in code_rels):     │
 │              → flag STRUCTURAL_CONFLICT                             │
 │                                                                      │
 │          # Check 2: Numerical contradiction                         │
 │          if CAPS_AT in bill_rels and CAPS_AT in code_rels:          │
 │              bill_val = extract_number(bill_cap)                     │
 │              code_val = extract_number(code_cap)                     │
 │              if code_val > bill_val:                                 │
 │                  → flag NUMERICAL_CONFLICT                          │
 │                                                                      │
 │          # Check 3: Exemption gap                                   │
 │          if EXEMPTS in bill_rels and REQUIRES in code_rels:         │
 │              → flag EXEMPTION_CONFLICT                              │
 │                                                                      │
 │  Return: annotated candidate pairs with conflict flags + triples    │
 │                                                                      │
 └──────────────────────────────────────────────────────────────────────┘


 EXPECTED STRUCTURAL CONFLICTS FOR SB 543 vs. MOUNTAIN VIEW:

 ┌────────────────────────┬────────────────────┬─────────────────────────┐
 │ Bill Provision         │ Code Section       │ Conflict Type           │
 ├────────────────────────┼────────────────────┼─────────────────────────┤
 │ PROHIBITS impact_fees  │ REQUIRES permit    │ STRUCTURAL:             │
 │ on ADU ≤750sqft        │ _fees_per_schedule │ PROHIBITS vs REQUIRES   │
 ├────────────────────────┼────────────────────┼─────────────────────────┤
 │ CAPS_AT completeness   │ CAPS_AT review     │ NUMERICAL:              │
 │ _review:15_biz_days    │ _period:60_days    │ 15 < 60 (stricter)     │
 ├────────────────────────┼────────────────────┼─────────────────────────┤
 │ PROHIBITS fire         │ REQUIRES fire      │ STRUCTURAL:             │
 │ _sprinkler_adu_jadu    │ _sprinkler_1_2fam  │ PROHIBITS vs REQUIRES   │
 ├────────────────────────┼────────────────────┼─────────────────────────┤
 │ REQUIRES ministerial   │ REQUIRES           │ EXEMPTION_CONFLICT:     │
 │ _approval_combined     │ discretionary      │ ministerial ≠           │
 │ _adu_jadu              │ _review (if any)   │ discretionary           │
 └────────────────────────┴────────────────────┴─────────────────────────┘
```

---

## 11. Stage 7: LLM Legal NLI with Chain-of-Thought

For each of the 12 candidate pairs, we call Claude Haiku with a structured prompt that includes
pre-extracted triples and structural conflict flags. The LLM's job is narrowed from "read and
understand two legal texts" to "confirm or refine a pre-identified conflict."

```
 TRIPLE-AUGMENTED LLM PROMPT

 ┌──────────────────────────────────────────────────────────────────────┐
 │  PROMPT TO CLAUDE HAIKU:                                             │
 │                                                                      │
 │  You are a legal compliance analyst. Given a state bill provision    │
 │  and a municipal code section, classify their relationship.          │
 │                                                                      │
 │  ## State Bill Provision                                             │
 │  [SB 543, Section 2(b)]                                             │
 │  {provision_text}                                                    │
 │                                                                      │
 │  ## Municipal Code Section                                           │
 │  [SEC. 8.18.05 — Review process]                                    │
 │  {section_text}                                                      │
 │                                                                      │
 │  ## Pre-Extracted Legal Relationships  ◄──── KG INJECTION           │
 │  Bill obligations:                                                   │
 │    - (SB543, CAPS_AT, completeness_review:15_business_days)         │
 │    - (SB543, REQUIRES, ministerial_approval_adu_jadu)               │
 │  Code obligations:                                                   │
 │    - (SEC_8.18.05, CAPS_AT, review_period:60_days)                  │
 │    - (SEC_8.18.05, REQUIRES, permit_fees_per_master_schedule)       │
 │  Structural signal: NUMERICAL_CONFLICT (15 days vs 60 days)        │
 │                                                                      │
 │  ## Classification                                                   │
 │  Classify as exactly one of:                                         │
 │  - HARD_CONFLICT: Direct, measurable contradiction                  │
 │  - SOFT_CONFLICT: Procedures effectively block compliance           │
 │  - AMBIGUOUS: Language open to interpretation                       │
 │  - PARTIAL_COMPLIANCE: Some requirements met, others not            │
 │  - FULL_COMPLIANCE: Code satisfies the bill mandate                 │
 │                                                                      │
 │  ## Reasoning (answer step-by-step)                                  │
 │  1. What does the bill provision mandate or prohibit?               │
 │  2. What does the code section currently require or allow?          │
 │  3. Do the pre-extracted triples confirm a conflict?                │
 │  4. Is the conflict direct or does it depend on interpretation?     │
 │  5. What specific change would bring the code into compliance?      │
 │                                                                      │
 │  Return JSON: { classification, confidence, reasoning,              │
 │                  bill_ref, code_ref, remediation }                   │
 └──────────────────────────────────────────────────────────────────────┘


 WHY TRIPLE INJECTION MATTERS:

 ┌────────────────────────────┐    ┌─────────────────────────────────┐
 │  WITHOUT KG TRIPLES        │    │  WITH KG TRIPLES                │
 │                            │    │                                 │
 │  LLM must:                │    │  LLM must:                     │
 │  1. Read bill text         │    │  1. Read bill text              │
 │  2. Read code text         │    │  2. Read code text              │
 │  3. Parse obligations      │    │  3. Verify pre-parsed          │
 │  4. Identify entities      │    │     obligations (provided)     │
 │  5. Map relationships      │    │  4. Confirm or refine the      │
 │  6. Detect opposition      │    │     structural flag            │
 │  7. Classify               │    │  5. Classify                   │
 │                            │    │                                 │
 │  Error-prone: steps 3-6   │    │  Steps 3-6 are pre-done        │
 │  are hard for LLMs        │    │  LLM focuses on judgment       │
 │                            │    │                                 │
 │  Accuracy: ~70%           │    │  Accuracy: ~90%                │
 │  Hallucination risk: HIGH │    │  Hallucination risk: LOW       │
 └────────────────────────────┘    └─────────────────────────────────┘
```

---

## 12. Stage 8: Report Generation

All verdicts are aggregated into a structured JSON report with an executive summary and detailed
findings. Each finding includes the KG triples for full auditability — a reviewer can trace
exactly why the system flagged a conflict.

```
 OUTPUT STRUCTURE

 {
   "meta": {
     "bill": "SB 543",
     "bill_title": "Accessory Dwelling Units and Junior Accessory Dwelling Units",
     "municipality": "Mountain View, CA",
     "analysis_date": "2026-03-19",
     "pipeline_version": "1.0.0",
     "total_cost": "$0.15"
   },
   "summary": {
     "total_provisions_analyzed": 20,
     "total_code_sections_matched": 12,
     "hard_conflicts": 2,
     "soft_conflicts": 1,
     "ambiguous": 3,
     "partial_compliance": 2,
     "full_compliance": 4
   },
   "findings": [
     {
       "id": "F-001",
       "classification": "HARD_CONFLICT",
       "confidence": 0.95,
       "bill_provision": {
         "ref": "SB 543, Section 2(b)",
         "text": "No development impact fees shall be imposed...",
         "type": "PROHIBITION"
       },
       "code_section": {
         "ref": "SEC. 8.18.05",
         "title": "Review process",
         "text": "...payment of all required permit fees as adopted...",
         "url": "https://library.municode.com/..."
       },
       "kg_evidence": {
         "bill_triples": [
           ["SB543_2b", "PROHIBITS", "impact_fees_adu_le_750sqft"]
         ],
         "code_triples": [
           ["SEC_8.18.05", "REQUIRES", "permit_fees_per_master_schedule"]
         ],
         "structural_flag": "PROHIBITS_vs_REQUIRES",
         "shared_concept": "adu_permit_fees"
       },
       "reasoning": "SB 543 explicitly prohibits development impact fees on ADUs...",
       "remediation": "Amend fee schedule to exempt ADUs ≤750 sq ft from impact fees"
     },
     ...
   ]
 }
```

---

## 13. The tmux Subprocess Architecture

Claude Haiku calls are the bottleneck of the pipeline — both in latency and cost. We use tmux
to manage parallel Haiku workers as subprocesses. This is critical for Stage 2 (triple extraction)
where we need to process ~40-60 text chunks (provisions + relevant code sections).

### 13.1 Why tmux

- **Parallel API calls**: Multiple Haiku requests run concurrently across worker processes
- **Fault isolation**: If one worker fails (rate limit, timeout), others continue
- **Observability**: Attach to any tmux pane to watch a worker's progress in real time
- **Resume**: If the main process crashes, tmux sessions persist and can be reattached

### 13.2 Architecture

```
 TMUX SUBPROCESS ARCHITECTURE

 ┌─────────────────────────────────────────────────────────────────────────┐
 │  MAIN PROCESS (orchestrator.py)                                         │
 │                                                                         │
 │  Manages the 8-stage pipeline. When it reaches Stage 2 or Stage 7      │
 │  (the LLM-calling stages), it spawns tmux worker subprocesses.         │
 │                                                                         │
 │  ┌─────────────────────────────────────────────────────────────────┐   │
 │  │  tmux session: "haiku-workers"                                  │   │
 │  │                                                                 │   │
 │  │  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌──────────┐ │   │
 │  │  │  Worker 0   │  │  Worker 1  │  │  Worker 2  │  │Worker 3  │ │   │
 │  │  │  (pane 0)   │  │  (pane 1)  │  │  (pane 2)  │  │(pane 3)  │ │   │
 │  │  │             │  │            │  │            │  │          │ │   │
 │  │  │ Processes   │  │ Processes  │  │ Processes  │  │Processes │ │   │
 │  │  │ chunks     │  │ chunks    │  │ chunks    │  │ chunks   │ │   │
 │  │  │ 0,4,8,12.. │  │ 1,5,9,13..│  │ 2,6,10,14.│  │3,7,11,15│ │   │
 │  │  │             │  │            │  │            │  │          │ │   │
 │  │  │ ┌─────────┐ │  │ ┌────────┐ │  │ ┌────────┐ │  │┌────────┐│ │   │
 │  │  │ │ Haiku   │ │  │ │ Haiku  │ │  │ │ Haiku  │ │  ││ Haiku  ││ │   │
 │  │  │ │ API call│ │  │ │API call│ │  │ │API call│ │  ││API call││ │   │
 │  │  │ └─────────┘ │  │ └────────┘ │  │ └────────┘ │  │└────────┘│ │   │
 │  │  └──────┬─────┘  └──────┬─────┘  └──────┬─────┘  └────┬─────┘ │   │
 │  │         │               │               │              │       │   │
 │  │         ▼               ▼               ▼              ▼       │   │
 │  │  ┌──────────────────────────────────────────────────────────┐  │   │
 │  │  │              SHARED OUTPUT DIRECTORY                      │  │   │
 │  │  │  output/triples/                                         │  │   │
 │  │  │  ├── chunk_000.json                                      │  │   │
 │  │  │  ├── chunk_001.json                                      │  │   │
 │  │  │  ├── chunk_002.json                                      │  │   │
 │  │  │  └── ...                                                 │  │   │
 │  │  └──────────────────────────────────────────────────────────┘  │   │
 │  └─────────────────────────────────────────────────────────────────┘   │
 │                                                                         │
 │  MAIN PROCESS polls output directory for completion, then merges.      │
 └─────────────────────────────────────────────────────────────────────────┘
```

### 13.3 Worker Lifecycle

```
 WORKER LIFECYCLE

  MAIN PROCESS                              WORKER SUBPROCESS
  ────────────                              ──────────────────
       │
       │  1. Create tmux session
       │     tmux new-session -d -s haiku-workers
       │
       │  2. Split into N panes (N = worker count)
       │     tmux split-window -t haiku-workers
       │
       │  3. Send command to each pane
       │     tmux send-keys -t haiku-workers:0.{i}
       │       "python worker.py --id {i}
       │        --input chunks/{i}.json
       │        --output triples/{i}.json" Enter
       │                                           │
       │                                           │  4. Read input chunk
       │                                           │  5. For each text in chunk:
       │                                           │     → Call Haiku API
       │                                           │     → Parse response
       │                                           │     → Validate triples
       │                                           │     → Write to output
       │                                           │  6. Write DONE sentinel
       │                                           │
       │  7. Poll for DONE sentinels
       │     (every 2 seconds)
       │
       │  8. All workers done →
       │     merge output/triples/*.json
       │     into unified triple set
       │
       │  9. Kill tmux session
       │     tmux kill-session -t haiku-workers
       │
       ▼
  Continue to Stage 3 (graph construction)
```

### 13.4 Configuration

```python
# config.py
HAIKU_WORKERS = 4           # Number of parallel tmux panes
HAIKU_MODEL = "claude-3-5-haiku-20241022"
HAIKU_MAX_TOKENS = 1024
HAIKU_TEMPERATURE = 0.0     # Deterministic extraction
RATE_LIMIT_RPM = 50         # Requests per minute per worker
CHUNK_SIZE = 10             # Texts per worker batch
POLL_INTERVAL_SEC = 2       # How often main process checks for completion
```

---

## 14. Project File Structure

```
 legislaide-compliance/
 │
 ├── README.md                           # Setup instructions, usage, design rationale
 ├── ARCHITECTURE.md                     # This document
 ├── requirements.txt                    # Python dependencies
 ├── .env.example                        # API key template
 │
 ├── config/
 │   ├── __init__.py
 │   ├── settings.py                     # All configuration constants
 │   └── relations.py                    # Relation vocabulary definitions
 │
 ├── data/
 │   ├── municipal_code/
 │   │   └── MountainViewCA...xlsx       # Raw municipal code spreadsheet
 │   ├── bills/
 │   │   └── sb543.txt                   # SB 543 full text
 │   └── output/
 │       ├── triples/                    # Stage 2 worker outputs
 │       ├── graph/                      # Stage 3 graph serialization
 │       ├── candidates/                 # Stage 4-5 candidate pairs
 │       └── report/                     # Stage 8 final report
 │           └── compliance_report.json
 │
 ├── src/
 │   ├── __init__.py
 │   │
 │   ├── parsers/                        # STAGE 1
 │   │   ├── __init__.py
 │   │   ├── municipal_parser.py         # xlsx → MunicipalSection objects
 │   │   ├── bill_parser.py              # bill text → BillProvision objects
 │   │   └── models.py                   # dataclass definitions
 │   │
 │   ├── knowledge_graph/                # STAGES 2-3
 │   │   ├── __init__.py
 │   │   ├── triple_extractor.py         # Haiku prompt + response parsing
 │   │   ├── graph_builder.py            # NetworkX graph construction
 │   │   ├── concept_normalizer.py       # Concept node deduplication
 │   │   └── conflict_detector.py        # Opposing edge traversal (Stage 6)
 │   │
 │   ├── retrieval/                      # STAGES 4-5
 │   │   ├── __init__.py
 │   │   ├── bm25_retriever.py           # Sparse retrieval
 │   │   ├── dense_retriever.py          # FAISS + embeddings
 │   │   ├── kg_retriever.py             # Graph neighbor expansion
 │   │   ├── rrf_fusion.py              # Reciprocal Rank Fusion
 │   │   └── cross_encoder_reranker.py   # MiniLM reranking + graph boost
 │   │
 │   ├── classification/                 # STAGE 7
 │   │   ├── __init__.py
 │   │   ├── nli_classifier.py           # LLM NLI with CoT
 │   │   └── prompts.py                  # Prompt templates
 │   │
 │   ├── reporting/                      # STAGE 8
 │   │   ├── __init__.py
 │   │   └── report_generator.py         # JSON report assembly
 │   │
 │   └── workers/                        # TMUX SUBPROCESS INFRA
 │       ├── __init__.py
 │       ├── orchestrator.py             # tmux session management
 │       ├── worker.py                   # Individual worker process
 │       └── chunk_manager.py            # Input splitting + output merging
 │
 ├── tests/
 │   ├── __init__.py
 │   ├── test_municipal_parser.py
 │   ├── test_bill_parser.py
 │   ├── test_triple_extractor.py
 │   ├── test_graph_builder.py
 │   ├── test_conflict_detector.py
 │   ├── test_retrieval.py
 │   ├── test_rrf_fusion.py
 │   ├── test_nli_classifier.py
 │   └── test_e2e.py                     # End-to-end integration test
 │
 └── main.py                             # Entry point — runs full pipeline
```

---

## 15. Data Flow Diagrams

### 15.1 Horizontal End-to-End Data Flow

```
 ════════════════════════════════════════════════════════════════════════════════════════════════════════════════
  HORIZONTAL DATA FLOW — LEFT TO RIGHT
 ════════════════════════════════════════════════════════════════════════════════════════════════════════════════

  RAW INPUTS              PARSE              EXTRACT             BUILD              RETRIEVE            RERANK             PRE-DETECT         CLASSIFY           REPORT
  ─────────              ─────              ───────             ─────              ────────            ──────             ──────────         ────────           ──────

  ┌──────────┐     ┌──────────────┐    ┌──────────────┐    ┌────────────┐    ┌──────────────┐    ┌────────────┐    ┌──────────────┐    ┌────────────┐    ┌────────────┐
  │.xlsx     │     │MunicipalSec  │    │ Code Triples │    │            │    │              │    │            │    │ Annotated    │    │ 12 verdicts│    │compliance  │
  │(3462 rows│────▶│ objects      │───▶│ (subj,rel,   │───▶│  NetworkX  │───▶│  RRF-fused   │───▶│  Top 12    │───▶│ pairs with   │───▶│ with CoT   │───▶│_report.json│
  │5 cols)   │     │(N≈2900)      │    │  obj) ×~300  │    │  DiGraph   │    │  candidates  │    │  pairs     │    │ conflict     │    │ reasoning  │    │            │
  └──────────┘     └──────────────┘    └──────────────┘    │            │    │  (top 50)    │    │            │    │ flags +      │    │            │    │            │
                                                           │  ~300      │    │              │    │            │    │ triples      │    │            │    │            │
  ┌──────────┐     ┌──────────────┐    ┌──────────────┐    │  nodes     │    │              │    │            │    │              │    │            │    │            │
  │SB 543    │     │BillProvision │    │ Bill Triples │    │  ~600      │    │              │    │            │    │              │    │            │    │            │
  │(bill text│────▶│ objects      │───▶│ (subj,rel,   │───▶│  edges     │    │              │    │            │    │              │    │            │    │            │
  │from leg) │     │(M≈20)        │    │  obj) ×~60   │    │            │    │              │    │            │    │              │    │            │    │            │
  └──────────┘     └──────────────┘    └──────────────┘    └────────────┘    └──────────────┘    └────────────┘    └──────────────┘    └────────────┘    └────────────┘

  STAGE:      ──── 1 ────          ──── 2 ────          ──── 3 ────       ──── 4 ────         ──── 5 ────        ──── 6 ────         ──── 7 ────       ──── 8 ────
  TOOL:       pandas+regex         Haiku (tmux)         NetworkX          BM25+FAISS+KG       MiniLM+KG          NetworkX            Haiku (tmux)      Python
  COST:       $0.00                ~$0.05               $0.00             ~$0.001              $0.00              $0.00               ~$0.08            ~$0.01
  CARDINALITY: 3462→2900+20        2920→~360 triples    360→1 graph       20×2900→50 pairs     50→12 pairs        12→12 annotated     12→12 verdicts    12→1 report
```

### 15.2 Data Volume Funnel

```
 DATA VOLUME REDUCTION THROUGH THE PIPELINE

 Stage 1       Stage 4         Stage 5       Stage 7       Stage 8
 (all pairs)   (retrieval)     (rerank)      (classify)    (report)

 ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
 ▓  ~58,000 possible pairs          ▓
 ▓  (20 provisions × 2,900 sections)▓
 ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
                │
                │  BM25 + Dense + KG + RRF
                │  (99.9% filtered out)
                ▼
            ▓▓▓▓▓▓▓▓▓▓▓▓
            ▓  50 pairs  ▓
            ▓▓▓▓▓▓▓▓▓▓▓▓
                │
                │  Cross-encoder + graph proximity
                │  (76% filtered out)
                ▼
              ▓▓▓▓▓▓▓▓
              ▓12 pairs▓
              ▓▓▓▓▓▓▓▓
                │
                │  LLM Legal NLI + CoT
                │  (all classified)
                ▼
              ┌────────┐
              │12      │
              │verdicts│
              └────────┘
                │
                │  Aggregate
                ▼
              ┌────────┐
              │1 report│
              └────────┘
```

### 15.3 Horizontal Data Transformation at Each Stage

```
 ══════════════════════════════════════════════════════════════════════════════════════════════════
  STAGE 2 DETAIL: TRIPLE EXTRACTION (tmux workers)
 ══════════════════════════════════════════════════════════════════════════════════════════════════

  INPUT                          TMUX WORKERS                              OUTPUT
  ─────                          ────────────                              ──────

  ┌──────────────┐       ┌──────────────────────────────┐         ┌────────────────────┐
  │20 provisions │       │ tmux session: haiku-workers   │         │ 60 bill triples    │
  │+ ~40 relevant│──────▶│                               │────────▶│ + 300 code triples │
  │code sections │       │ pane0  pane1  pane2  pane3    │         │ = 360 total triples│
  │= ~60 texts   │       │ ┌──┐  ┌──┐  ┌──┐   ┌──┐     │         │ (JSON files)       │
  └──────────────┘       │ │W0│  │W1│  │W2│   │W3│     │         └────────────────────┘
                         │ │15│  │15│  │15│   │15│     │
                         │ │txts│ │txts│ │txts│  │txts│  │
                         │ └──┘  └──┘  └──┘   └──┘     │
                         │ Haiku Haiku Haiku  Haiku     │
                         │ calls calls calls  calls     │
                         └──────────────────────────────┘

                         Total Haiku calls: ~60
                         Latency: ~15 calls/worker = ~30 sec
                         (vs ~120 sec sequential)


 ══════════════════════════════════════════════════════════════════════════════════════════════════
  STAGE 4 DETAIL: HYBRID RETRIEVAL (three signals → RRF)
 ══════════════════════════════════════════════════════════════════════════════════════════════════

  BM25 SIGNAL                    DENSE SIGNAL                    KG SIGNAL
  ───────────                    ────────────                    ─────────

  ┌────────────┐                ┌────────────────┐              ┌─────────────────┐
  │ provision  │                │ provision      │              │ provision       │
  │ tokenized  │                │ embedded       │              │ source node     │
  │     │      │                │     │          │              │     │           │
  │     ▼      │                │     ▼          │              │     ▼           │
  │ BM25 index │                │ FAISS index    │              │ traverse KG     │
  │ (all code  │                │ (all code      │              │ (find code      │
  │  sections) │                │  section       │              │  nodes sharing  │
  │     │      │                │  embeddings)   │              │  concept nodes) │
  │     ▼      │                │     │          │              │     │           │
  │ rank list  │                │     ▼          │              │     ▼           │
  │ [SEC_36.12 │                │ rank list      │              │ rank list       │
  │  SEC_8.18  │                │ [SEC_36.12     │              │ [SEC_8.18.05    │
  │  SEC_43.8  │                │  SEC_36.12.80  │              │  SEC_36.12.80   │
  │  ...]      │                │  SEC_8.18.05   │              │  SEC_36.12.90   │
  └─────┬──────┘                │  ...]          │              │  ...]           │
        │                       └──────┬─────────┘              └───────┬─────────┘
        │                              │                                │
        └──────────────┬───────────────┴────────────────────────────────┘
                       │
                       ▼
              ┌─────────────────┐
              │   RRF FUSION    │
              │                 │
              │   1/(60+rank)   │
              │   summed across │
              │   all 3 signals │
              │                 │
              │   → top 50      │
              └─────────────────┘


 ══════════════════════════════════════════════════════════════════════════════════════════════════
  STAGE 7 DETAIL: LLM NLI CLASSIFICATION (tmux workers)
 ══════════════════════════════════════════════════════════════════════════════════════════════════

  12 ANNOTATED PAIRS                  TMUX WORKERS                      12 VERDICTS
  ──────────────────                  ────────────                      ───────────

  ┌──────────────────┐       ┌──────────────────────────┐      ┌──────────────────────┐
  │ pair 1:          │       │ tmux: haiku-nli          │      │ {                    │
  │  provision +     │       │                          │      │   "id": "F-001",     │
  │  section +       │       │ pane0     pane1          │      │   "classification":  │
  │  triples +       │──────▶│ ┌──────┐ ┌──────┐       │─────▶│     "HARD_CONFLICT", │
  │  conflict_flag   │       │ │pairs │ │pairs │       │      │   "confidence": 0.95,│
  │                  │       │ │1-6   │ │7-12  │       │      │   "reasoning": "...",│
  │ pair 2: ...      │       │ │Haiku │ │Haiku │       │      │   "remediation":"..."│
  │ ...              │       │ │calls │ │calls │       │      │ }                    │
  │ pair 12: ...     │       │ └──────┘ └──────┘       │      │ × 12                 │
  └──────────────────┘       └──────────────────────────┘      └──────────────────────┘
```

---

## 16. Cost Analysis

```
 ┌───────────────────────────────────────────────────────────────────────────────┐
 │                          COST BREAKDOWN PER BILL                              │
 ├──────────────────────┬──────────────────────┬──────────┬──────────────────────┤
 │ Stage                │ Tool                 │ Cost     │ Notes                │
 ├──────────────────────┼──────────────────────┼──────────┼──────────────────────┤
 │ 1. Parse             │ pandas + regex       │ $0.00    │ Local                │
 │ 2. Triple extraction │ Claude Haiku ×~60    │ ~$0.05   │ tmux parallel        │
 │ 3. Graph build       │ NetworkX             │ $0.00    │ Local                │
 │ 4. Hybrid retrieval  │ BM25 + FAISS +       │ ~$0.001  │ Embeddings are the   │
 │                      │ text-embedding-3-sm  │          │ only API cost here   │
 │ 5. Reranking         │ MiniLM (local)       │ $0.00    │ 22M param model      │
 │ 6. Pre-detection     │ NetworkX traversal   │ $0.00    │ Local                │
 │ 7. LLM NLI          │ Claude Haiku ×12     │ ~$0.08   │ tmux parallel        │
 │ 8. Report            │ Claude Haiku ×1      │ ~$0.01   │ Summary generation   │
 ├──────────────────────┼──────────────────────┼──────────┼──────────────────────┤
 │ TOTAL                │                      │ ~$0.15   │ Per bill analyzed    │
 └──────────────────────┴──────────────────────┴──────────┴──────────────────────┘

 COMPARISON:
 ┌───────────────────────────────────────────────────────────────────────────────┐
 │  Manual lawyer review:    $300-500/hr × 4-8 hrs = $1,200 - $4,000 per bill  │
 │  This system:             $0.15 per bill × 8 bills = $1.20 total            │
 │  Speedup:                 ~10,000x cheaper, ~100x faster                    │
 └───────────────────────────────────────────────────────────────────────────────┘
```

---

## 17. Error Handling & Edge Cases

```
 ┌──────────────────────────────────────────────────────────────────────┐
 │  ERROR HANDLING STRATEGY                                             │
 ├──────────────────────┬───────────────────────────────────────────────┤
 │  Error Type          │  Handling                                    │
 ├──────────────────────┼───────────────────────────────────────────────┤
 │  Haiku API timeout   │  Exponential backoff with 3 retries per     │
 │                      │  worker. If all retries fail, log the chunk │
 │                      │  as SKIPPED and continue. Main process      │
 │                      │  reports skipped chunks in final output.    │
 ├──────────────────────┼───────────────────────────────────────────────┤
 │  Haiku rate limit    │  Per-worker rate limiter (50 RPM). Workers  │
 │                      │  sleep(1.2) between calls. If 429 received, │
 │                      │  back off exponentially.                    │
 ├──────────────────────┼───────────────────────────────────────────────┤
 │  Malformed triple    │  Validate each triple against the relation  │
 │  from Haiku          │  vocabulary. Drop triples with unknown      │
 │                      │  relations. Log warnings.                   │
 ├──────────────────────┼───────────────────────────────────────────────┤
 │  Empty code section  │  Skip during triple extraction. Municipal   │
 │                      │  sections with empty content are structural │
 │                      │  headers (e.g., "DIVISION 10. ACCESSORY     │
 │                      │  DWELLING UNITS") — no legal obligations.   │
 ├──────────────────────┼───────────────────────────────────────────────┤
 │  Concept node        │  Normalizer merges "impact fee",            │
 │  duplication         │  "development fee", "development impact     │
 │                      │  fee" into one concept. Uses Levenshtein    │
 │                      │  distance + domain-specific synonym list.   │
 ├──────────────────────┼───────────────────────────────────────────────┤
 │  FAISS index OOM     │  With ~2,900 sections and 1536-dim          │
 │                      │  embeddings, the index is ~17MB. No OOM    │
 │                      │  risk on any modern machine.                │
 ├──────────────────────┼───────────────────────────────────────────────┤
 │  Bill text encoding  │  California legislature pages use UTF-8.    │
 │                      │  Parser handles section symbols (§),        │
 │                      │  em-dashes (—), and smart quotes.           │
 ├──────────────────────┼───────────────────────────────────────────────┤
 │  No conflicts found  │  Valid outcome. Report includes a           │
 │                      │  "full_compliance" summary. This is a       │
 │                      │  feature, not a bug — some bills don't      │
 │                      │  conflict with a given city's code.         │
 └──────────────────────┴───────────────────────────────────────────────┘
```

---

## 18. Evaluation & Testing Strategy

The hardest question in any NLP pipeline isn't "does it run?" — it's "is the output correct?" Legal
compliance detection makes this worse: there's no public benchmark for "does Mountain View's ADU code
conflict with SB 543?" We have to build our own ground truth and evaluate against it.

### 18.1 The Built-In Answer Key: Part II as Ground Truth

The assessment itself provides a natural evaluation framework. Part II asks for a **manual domain
analysis** — reading SB 543 provision by provision, mapping each to Mountain View code sections, and
identifying conflicts by hand. This manual analysis becomes the **gold standard** against which the
pipeline's automated output (Part I) is measured.

```
 EVALUATION LOOP

 ┌─────────────────────────────────────────────────────────────────────────┐
 │                                                                         │
 │    PART II (Manual)                    PART I (Automated)               │
 │    ────────────────                    ──────────────────               │
 │                                                                         │
 │    Human reads SB 543                  Pipeline processes SB 543       │
 │         │                                    │                          │
 │         ▼                                    ▼                          │
 │    Human maps provisions               System retrieves code           │
 │    to MV code sections                 sections via hybrid retrieval   │
 │         │                                    │                          │
 │         ▼                                    ▼                          │
 │    Human labels conflicts              System classifies conflicts     │
 │    (gold standard)                     (automated output)              │
 │         │                                    │                          │
 │         └──────────────┬─────────────────────┘                          │
 │                        │                                                │
 │                        ▼                                                │
 │              ┌──────────────────┐                                       │
 │              │    COMPARE       │                                       │
 │              │                  │                                       │
 │              │  Precision       │                                       │
 │              │  Recall          │                                       │
 │              │  Classification  │                                       │
 │              │  Accuracy        │                                       │
 │              └──────────────────┘                                       │
 │                        │                                                │
 │                        ▼                                                │
 │              ┌──────────────────┐                                       │
 │              │  TRACE FAILURES  │                                       │
 │              │  BACKWARD        │                                       │
 │              │  THROUGH STAGES  │                                       │
 │              └──────────────────┘                                       │
 │                                                                         │
 └─────────────────────────────────────────────────────────────────────────┘
```

### 18.2 Gold Set Construction

Before running the pipeline, we manually build the ground truth:

1. **Read SB 543** end-to-end, extract every provision that imposes an obligation, prohibition, cap,
   or exemption on local municipalities
2. **For each provision**, search the Mountain View municipal code for every section it could conflict
   with — including indirect references (e.g., general setback rules that apply to ADUs even though
   they don't mention "ADU" by name)
3. **Label each pair** using the same 5-point classification the pipeline uses:
   `HARD_CONFLICT | SOFT_CONFLICT | AMBIGUOUS | PARTIAL_COMPLIANCE | FULL_COMPLIANCE`
4. **Document reasoning** — for each label, write a 1-2 sentence justification explaining why

Expected gold set size: **15–25 provision-section pairs** with labels.

```
 GOLD SET FORMAT

 ┌──────┬──────────────────────┬──────────────────────┬─────────────────┬───────────────────┐
 │ ID   │ Bill Provision       │ Code Section         │ Gold Label      │ Reasoning         │
 ├──────┼──────────────────────┼──────────────────────┼─────────────────┼───────────────────┤
 │ G-01 │ SB543 §2(b):         │ SEC. 8.18.05:        │ HARD_CONFLICT   │ Bill prohibits    │
 │      │ No impact fees on    │ Fees per master      │                 │ fees; code        │
 │      │ ADU ≤750sqft         │ schedule             │                 │ requires them     │
 ├──────┼──────────────────────┼──────────────────────┼─────────────────┼───────────────────┤
 │ G-02 │ SB543 §3(a):         │ SEC. 36.12.80:       │ SOFT_CONFLICT   │ Bill caps at 1    │
 │      │ Max 1 parking space  │ Parking requirements │                 │ space; code may   │
 │      │ per ADU              │ for residential      │                 │ require more      │
 ├──────┼──────────────────────┼──────────────────────┼─────────────────┼───────────────────┤
 │ G-03 │ SB543 §4(c):         │ SEC. 8.40.15:        │ HARD_CONFLICT   │ Bill exempts      │
 │      │ No fire sprinklers   │ Fire sprinkler reqs  │                 │ ADUs; code        │
 │      │ for ADU/JADU         │ for habitable struct │                 │ requires them     │
 ├──────┼──────────────────────┼──────────────────────┼─────────────────┼───────────────────┤
 │ ...  │ ...                  │ ...                  │ ...             │ ...               │
 └──────┴──────────────────────┴──────────────────────┴─────────────────┴───────────────────┘
```

### 18.3 Metrics

We evaluate the pipeline on three axes:

```
 ┌─────────────────────────────────────────────────────────────────────────┐
 │                         THREE EVALUATION AXES                           │
 ├─────────────────────────────────────────────────────────────────────────┤
 │                                                                         │
 │  AXIS 1: RETRIEVAL QUALITY (Stages 4-5)                                │
 │  ─────────────────────────────────────                                  │
 │                                                                         │
 │  Question: Did the system find the right code sections?                │
 │                                                                         │
 │  • Recall@K: Of the gold set code sections, how many appear in the    │
 │    top K retrieved candidates?                                          │
 │    Target: Recall@50 ≥ 0.90 (before reranking)                        │
 │    Target: Recall@12 ≥ 0.80 (after reranking)                         │
 │                                                                         │
 │  • MRR (Mean Reciprocal Rank): On average, how high does the          │
 │    correct code section rank?                                           │
 │    Target: MRR ≥ 0.60                                                  │
 │                                                                         │
 │  Diagnosis: If recall is low, the retrieval stage is the bottleneck.  │
 │  Fix: Tune BM25/dense weights in RRF, expand KG neighbor hops.       │
 │                                                                         │
 ├─────────────────────────────────────────────────────────────────────────┤
 │                                                                         │
 │  AXIS 2: CONFLICT DETECTION (Precision & Recall on final output)       │
 │  ───────────────────────────────────────────────────────────────        │
 │                                                                         │
 │  Question: Did the system flag the right conflicts?                    │
 │                                                                         │
 │  • Precision: Of the conflicts the system reported, how many are      │
 │    in the gold set?                                                     │
 │                                                                         │
 │           true positives                                                │
 │    P = ──────────────────────                                           │
 │        true pos + false pos                                             │
 │                                                                         │
 │  • Recall: Of the gold set conflicts, how many did the system find?   │
 │                                                                         │
 │           true positives                                                │
 │    R = ──────────────────────                                           │
 │        true pos + false neg                                             │
 │                                                                         │
 │  • F1 = 2 × (P × R) / (P + R)                                        │
 │    Target: F1 ≥ 0.75                                                   │
 │                                                                         │
 │  Diagnosis: Low precision → too many false positives (system is       │
 │  hallucinating conflicts). Low recall → system is missing real         │
 │  conflicts (retrieval or classification gap).                           │
 │                                                                         │
 ├─────────────────────────────────────────────────────────────────────────┤
 │                                                                         │
 │  AXIS 3: CLASSIFICATION ACCURACY (Stage 7)                             │
 │  ─────────────────────────────────────────                              │
 │                                                                         │
 │  Question: When the system found the right pair, did it label it      │
 │  correctly?                                                             │
 │                                                                         │
 │  • Exact match: system label == gold label                             │
 │    Target: ≥ 0.70                                                      │
 │                                                                         │
 │  • Within-1 match: system label is ≤1 step from gold on the           │
 │    5-point spectrum (HARD↔SOFT, SOFT↔AMBIGUOUS, etc.)                  │
 │    Target: ≥ 0.90                                                      │
 │                                                                         │
 │  • Confusion matrix: shows which labels get confused most often       │
 │    (typically SOFT_CONFLICT ↔ AMBIGUOUS is the hardest boundary)      │
 │                                                                         │
 │  Diagnosis: If exact match is low but within-1 is high, the system   │
 │  understands the conflict but struggles with severity grading.         │
 │  Fix: Adjust CoT prompt, add few-shot examples, calibrate confidence. │
 │                                                                         │
 └─────────────────────────────────────────────────────────────────────────┘
```

### 18.4 Failure Tracing — Diagnosing Mismatches

Every mismatch between the pipeline output and the gold set can be traced backward to a specific stage:

```
 FAILURE TRACE DECISION TREE

                    ┌─────────────────────────────┐
                    │  System missed a conflict    │
                    │  that exists in gold set     │
                    └──────────────┬──────────────┘
                                   │
                         Was the code section
                       in the top-50 retrieved?
                                   │
                    ┌──────────────┴──────────────┐
                    │                              │
                   NO                             YES
                    │                              │
                    ▼                              │
         ┌─────────────────┐              Was it in top-12
         │ RETRIEVAL FAIL  │              after reranking?
         │                 │                      │
         │ BM25 missed it  │           ┌──────────┴──────────┐
         │ Dense missed it │           │                      │
         │ KG didn't       │          NO                     YES
         │ connect it      │           │                      │
         │                 │           ▼                      │
         │ Fix: check      │  ┌─────────────────┐            │
         │ embeddings,     │  │ RERANKER FAIL   │     Did the LLM
         │ BM25 tokens,    │  │                 │     classify it as
         │ KG edges        │  │ Cross-encoder   │     a conflict?
         └─────────────────┘  │ scored it too   │            │
                              │ low             │     ┌──────┴──────┐
                              │                 │     │             │
                              │ Fix: adjust     │    NO            YES but
                              │ graph proximity │     │           wrong label
                              │ boost weight    │     ▼             │
                              └─────────────────┘  ┌────────────┐  ▼
                                                   │ LLM FAIL   │ ┌──────────┐
                                                   │            │ │ LABEL    │
                                                   │ LLM said   │ │ MISMATCH │
                                                   │ FULL_COMP  │ │          │
                                                   │ for a real │ │ Severity │
                                                   │ conflict   │ │ grading  │
                                                   │            │ │ error    │
                                                   │ Fix: check │ │          │
                                                   │ prompt,    │ │ Fix: add │
                                                   │ add few-   │ │ few-shot │
                                                   │ shot       │ │ examples │
                                                   │ examples   │ │ for edge │
                                                   └────────────┘ │ cases    │
                                                                  └──────────┘
```

### 18.5 Ablation Testing

To understand the value of each pipeline component, run ablation experiments — remove one component
at a time and measure the impact on the final F1 score:

```
 ABLATION EXPERIMENTS

 ┌────────────────────────────────────┬──────────────┬──────────────────────────┐
 │ Configuration                      │ Expected F1  │ What it tells us         │
 ├────────────────────────────────────┼──────────────┼──────────────────────────┤
 │ Full pipeline (all stages)         │ ~0.80        │ Baseline                 │
 ├────────────────────────────────────┼──────────────┼──────────────────────────┤
 │ Remove KG triples from LLM prompt │ ~0.65        │ Value of triple          │
 │ (no triple injection in Stage 7)   │              │ injection for LLM        │
 ├────────────────────────────────────┼──────────────┼──────────────────────────┤
 │ Remove KG retrieval signal         │ ~0.72        │ Value of graph-based     │
 │ (BM25 + Dense only, no KG in RRF) │              │ retrieval expansion      │
 ├────────────────────────────────────┼──────────────┼──────────────────────────┤
 │ Remove Stage 6 pre-detection       │ ~0.73        │ Value of structural      │
 │ (no conflict flags to LLM)         │              │ conflict signals         │
 ├────────────────────────────────────┼──────────────┼──────────────────────────┤
 │ Remove dense retrieval              │ ~0.60        │ Value of semantic        │
 │ (BM25 + KG only)                   │              │ similarity for recall    │
 ├────────────────────────────────────┼──────────────┼──────────────────────────┤
 │ Remove BM25                         │ ~0.68        │ Value of lexical match   │
 │ (Dense + KG only)                   │              │ for legal terminology    │
 ├────────────────────────────────────┼──────────────┼──────────────────────────┤
 │ Keyword filter only                 │ ~0.45        │ Baseline for simple      │
 │ (grep "ADU" + direct LLM)          │              │ approach comparison      │
 └────────────────────────────────────┴──────────────┴──────────────────────────┘

 The ablation table demonstrates why each component exists — none is decorative.
 The biggest drop comes from removing dense retrieval (indirect matches lost)
 and triple injection (LLM accuracy degrades without pre-parsed obligations).
```

### 18.6 Evaluation Script

The evaluation runs as a standalone script that loads the gold set and the pipeline output, then
computes all metrics:

```
 EVALUATION FILE STRUCTURE

 legislaide-compliance/
 │
 ├── evaluation/
 │   ├── gold_set.json              # Manual annotations (15-25 pairs with labels)
 │   ├── evaluate.py                # Computes precision, recall, F1, confusion matrix
 │   └── ablation_runner.py         # Runs pipeline with components disabled
 │
 └── data/output/report/
     └── compliance_report.json     # Pipeline output to evaluate against
```

```
 evaluate.py — HIGH-LEVEL FLOW

 ┌──────────────┐     ┌──────────────────┐     ┌──────────────────────────────┐
 │ gold_set.json│     │compliance_report │     │                              │
 │              │────▶│.json             │────▶│  1. Match pairs by           │
 │ 15-25 pairs  │     │ 12 verdicts      │     │     (provision, section)     │
 │ with labels  │     │                  │     │  2. Compute TP, FP, FN       │
 └──────────────┘     └──────────────────┘     │  3. Precision, Recall, F1    │
                                               │  4. Classification accuracy   │
                                               │  5. Confusion matrix          │
                                               │  6. Print failure trace for   │
                                               │     each FP and FN            │
                                               └──────────────────────────────┘
```

### 18.7 What Good Looks Like

```
 TARGET METRICS FOR A SUCCESSFUL PIPELINE

 ┌───────────────────────────┬───────────┬──────────────────────────────────────┐
 │ Metric                    │ Target    │ Rationale                            │
 ├───────────────────────────┼───────────┼──────────────────────────────────────┤
 │ Retrieval Recall@50       │ ≥ 0.90    │ Almost all gold sections should      │
 │                           │           │ appear somewhere in top 50           │
 ├───────────────────────────┼───────────┼──────────────────────────────────────┤
 │ Retrieval Recall@12       │ ≥ 0.80    │ Reranking should keep most of them  │
 ├───────────────────────────┼───────────┼──────────────────────────────────────┤
 │ Conflict Detection F1     │ ≥ 0.75    │ Acceptable for automated first-pass │
 │                           │           │ (human lawyer still reviews)         │
 ├───────────────────────────┼───────────┼──────────────────────────────────────┤
 │ Classification Exact      │ ≥ 0.70    │ 7/10 labels exactly right           │
 │ Match                     │           │                                      │
 ├───────────────────────────┼───────────┼──────────────────────────────────────┤
 │ Classification Within-1   │ ≥ 0.90    │ 9/10 within one severity step       │
 ├───────────────────────────┼───────────┼──────────────────────────────────────┤
 │ False positives           │ ≤ 3       │ Reviewer trust degrades if too many │
 │                           │           │ hallucinated conflicts               │
 ├───────────────────────────┼───────────┼──────────────────────────────────────┤
 │ False negatives           │ ≤ 2       │ Missing real conflicts is the       │
 │                           │           │ worst failure mode                   │
 └───────────────────────────┴───────────┴──────────────────────────────────────┘

 Note: These targets assume a gold set of ~20 pairs. With a small evaluation set,
 even one FP or FN moves the metrics significantly. The numbers are directional
 targets, not hard requirements.
```

---

*End of Architecture Document*
