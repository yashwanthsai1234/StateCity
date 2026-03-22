# Future Plan: State-of-the-Art Triple Extraction Methods

## Context

We ran three experiments comparing triple extraction approaches:
- **Pure LLM** (Claude Haiku 4.5): 8,424 triples, ~20 min, 1,082 API calls
- **Pure spaCy + Regex**: 5,369 triples, 45 sec, 0 API calls
- **Hybrid** (spaCy first, LLM for gaps): 5,972 triples, ~11 min, 78 API calls

Key findings:
- LLM produces richer, more specific triples but had a truncation bug (50% bill sections dropped)
- spaCy is reliable but produces sentence fragments and misses complex relations (CAPS_AT, EXEMPTS)
- Hybrid is ~90% spaCy, marginal improvement — doesn't meaningfully combine both strengths

---

## 5 State-of-the-Art Methods to Explore

### 1. Fine-Tuned Small Model (LegalBERT / DeBERTa)

Train a small transformer for legal relation extraction using existing LLM triples as training data.

```
Your LLM triples (8,424)
        |
        v
  Fine-tune DeBERTa-base (140M params) or LegalBERT
  on: sentence -> (relation, object) classification
        |
        v
  Fast local inference, no API cost, ~LLM quality
```

- 2025 RE survey: BERT-based models remain SOTA for structured relation extraction
- Joint entity-relation extraction with BERT + graph convolutions achieves strong cross-sentence results
- **Fit**: High. We have 8,424 labeled triples as training data already.

### 2. Distilling Step-by-Step (Google Research, ACL 2023 — extended 2025)

Extract rationales + labels from LLM, train small model with multi-task learning.

```
Claude Haiku extracts:
  Triple: (SEC_36.12.80, PROHIBITS, construction_without_permit)
  Rationale: "The phrase 'shall not' indicates prohibition..."
        |
        v
  Train T5-small (770M) on TWO tasks:
    Task 1: sentence -> triple (label)
    Task 2: sentence -> rationale (explanation)
        |
        v
  770M model outperforms 540B model with 80% less training data
```

- Key result: 770M T5 outperformed 540B PaLM with 80% less data
- 2025 clinical IE paper: 8B distilled model sometimes outperformed 70B teacher
- **Fit**: Very high. Run Haiku once with expanded prompt for rationales, then fine-tune locally.

### 3. Schema-Guided LLM Extraction (Neo4j + LlamaExtract pattern)

Strict ontology + structured output (JSON schema enforcement) to constrain extraction.

```
Legal Ontology:
  REQUIRES: {subject: section_id, object: obligation_noun_phrase}
  PROHIBITS: {subject: section_id, object: prohibited_action}
  CAPS_AT: {subject: section_id, object: "metric:numeric_value"}
        |
        v
  LLM extracts with tool_use structured output
  + validation against ontology
  + automatic retry on schema violations
```

- Reduces hallucinated triples significantly vs unconstrained prompting
- **Fit**: Quick win. Anthropic tool_use eliminates truncation bug and guarantees valid JSON.

### 4. KGGen — Two-Stage Extract + Cluster (Feb 2025)

```
Stage A: LLM -> raw triples (overcomplete, noisy)
Stage B: Clustering -> deduplicate entities, merge synonyms -> clean, dense KG
```

- **Fit**: The clustering stage would improve our concept_normalizer beyond basic synonym mapping.

### 5. Router-Based Model Selection (2025 Industry Pattern)

```
Section text
    |
    v
  Tiny router (logistic regression or small BERT)
  classifies: "simple" vs "complex" legal language
    |                    |
    v                    v
  spaCy+regex          Claude Haiku
  (fast, free)          (expensive, accurate)
    |                    |
    v                    v
         Merge triples
```

- 2025 industry trend: most traffic handled by small models, expensive model only when needed
- Smart version of hybrid — router predicts when spaCy will fail, not just "0 triples"
- **Fit**: High. Train router on our experimental divergence data.

---

## Recommended Priority

| Priority | Method | Why |
|----------|--------|-----|
| **P0 (now)** | Fix truncation bug (MAX_TOKENS -> 2048) + structured output | Fixes pure LLM reliability, minimal effort |
| **P1 (next)** | Distilling Step-by-Step | Eliminates API cost permanently with near-LLM quality |
| **P2 (later)** | Router-based selection | Smart hybrid that actually saves cost meaningfully |
| **P3 (if needed)** | Fine-tune LegalBERT/DeBERTa | If distillation quality is insufficient |
| **P4 (post-processing)** | KGGen clustering | Improves any extraction method's output |

---

## Sources

- [Survey on Legal Information Extraction (Springer, 2025)](https://link.springer.com/article/10.1007/s10115-025-02600-5)
- [Cutting-Edge Relation Extraction Techniques Survey (2025)](https://link.springer.com/article/10.1007/s10462-025-11280-0)
- [Knowledge Graph Construction Survey (MDPI, 2025)](https://www.mdpi.com/2076-3417/15/7/3727)
- [KGGen: Text-to-KG Extraction (Feb 2025)](https://arxiv.org/html/2502.09956v1)
- [From Legal Documents to Knowledge Graphs (Neo4j)](https://neo4j.com/blog/developer/from-legal-documents-to-knowledge-graphs/)
- [Distilling Step-by-Step (Google Research / ACL 2023)](https://arxiv.org/abs/2305.02301)
- [Synthetic Data Distillation for Clinical IE (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12065832/)
- [LLM Distillation for Cost Reduction (TensorZero, 2025)](https://www.tensorzero.com/blog/distillation-programmatic-data-curation-smarter-llms-5-30x-cheaper-inference/)
- [Model Distillation Guide (Redis, 2026)](https://redis.io/blog/model-distillation-llm-guide/)
- [Unilaw-R1: Legal Reasoning LLM (EMNLP 2025)](https://aclanthology.org/2025.emnlp-main.915.pdf)
- [Graph RAG for Legal Norms (2025)](https://arxiv.org/html/2505.00039v2/)
- [KG-Assisted LLM Post-Training for Legal Reasoning](https://arxiv.org/pdf/2601.13806)
