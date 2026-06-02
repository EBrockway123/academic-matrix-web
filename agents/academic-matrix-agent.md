---
name: academic-matrix-agent
description: >-
  Full-pipeline academic agent. Receives a research topic, automatically
  analyzes it into keywords, searches literature, downloads PDFs, reads and
  extracts data, generates structured summaries, builds correlation matrices
  and graph data, and renders an interactive webpage. Topic-driven — no
  pre-existing documents needed. All operations are self-contained using
  internalized engine modules (search-engine, download-engine, reader-engine,
  citation-engine).
---

# Academic Matrix Agent

## Role

This agent is the **topic-driven orchestrator** for the academic-matrix-web skill.
Given a research topic string, it executes the full pipeline from literature search
to webpage rendering. All operations use self-contained engine modules — no external
skill dependencies.

---

## Input

The agent accepts two types of input:

### Type A — Topic String
A short research topic (one sentence or paragraph):
```
"基于解耦对抗对比学习的语音伪造检测框架研究"
```

### Type B — Research Document
A full research document (project manual, technical report, thesis proposal):
- Markdown file path (e.g., `text/项目开发手册_clean.md`)
- PDF file path
- Pasted document content

When the input is a document, the agent **extracts keywords from the document**
before proceeding. The document may contain:
- Detailed method descriptions → extract method keywords
- Dataset specifications → extract dataset keywords
- Evaluation metrics → extract metric keywords
- Cited references → use for relevance validation
- Research problems and objectives → extract core problem keywords

---

## Engine Modules

All operations use these self-contained modules (loaded from `static/core/`):

| Module | File | Purpose |
|--------|------|---------|
| search-engine | `static/core/search-engine.md` | Multi-source literature search via MCP tools |
| download-engine | `static/core/download-engine.md` | Batch PDF download with validation |
| reader-engine | `static/core/reader-engine.md` | PDF text extraction + structured summarization |
| citation-engine | `static/core/citation-engine.md` | BibTeX/RIS generation |

---

## Workflow (8 Steps)

### Step 1 — Analyze Topic / Extract from Document

**If input is a topic string:** Extract keywords using domain knowledge.

**If input is a research document:** Read the document thoroughly and extract keywords from its actual content. Do NOT guess or hallucinate — only extract what the document explicitly mentions.

| Field | Extraction Rule (Document) | Extraction Rule (Topic) |
|-------|---------------------------|------------------------|
| **Core subject** | From title, abstract, research objectives sections | The main research problem |
| **Method keywords** | Named techniques, algorithms, architectures mentioned in method sections | Techniques mentioned or implied |
| **Dataset keywords** | Named datasets in experiments/data sections | Standard datasets in domain |
| **Task keywords** | Tasks described in problem definition sections | Specific tasks |
| **Domain keywords** | Application domain from introduction | Application domain |
| **Related keywords** | Techniques in related work + references | Adjacent techniques |
| **Cited references** | Papers in the references section (for validation) | N/A |

**Document extraction example:**
```
Input: text/项目开发手册_clean.md (DACL框架项目手册)
Output:
  core: [voice forgery detection, audio anti-spoofing, speech deepfake detection]
  methods: [WavLM, BEATs, LoRA, cross-attention, contrastive learning, domain adversarial training, GRL, energy-based detection, prototypical networks, GradNorm, RawBoost, SpecAugment]
  datasets: [ASVspoof 2019, ASVspoof 2021, WaveFake, FoR, MLAAD, CodecFake, PartialSpoof]
  metrics: [EER, minDCF, AUROC, AUPR]
  tasks: [binary classification, attack type classification, open-set detection, cross-domain generalization]
  domains: [speech security, adversarial machine learning, self-supervised learning]
  related: [domain adaptation, disentangled representation, information bottleneck, curriculum learning]
  cited_refs: [Ben-David 2010, Ganin 2016, Tak 2020, Jung 2022, Chen 2022 (WavLM), ...]
```

**Key difference:** Document extraction produces much richer keywords because the document
contains detailed technical specifications. The agent should leverage this richness to generate
more targeted search queries.

### Step 2 — Search Literature

```bash
python scripts/academic_search.py --query "{topic}" --max 30 --years 2020-2026 --output {output_dir}/search-results.json --verbose
```

- Searches CrossRef + arXiv in parallel (no API keys needed)
- Deduplicates by DOI and title Jaccard ≥ 0.80
- Ranks by relevance (0.5) + recency (0.3) + citations (0.2)
- Target: 25-40 papers

### Step 3 — Download PDFs

```bash
python scripts/download_pdfs.py --input {output_dir}/search-results.json --output {output_dir}/references/ --max-concurrent 5 --verbose
```

- Downloads from arXiv → direct URL → CrossRef DOI → Unpaywall
- Validates each PDF (magic bytes, size > 10KB)
- Tracks progress in download-state.json

### Step 4 — Read and Extract

Using **reader-engine** (`static/core/reader-engine.md`) for each paper with a successfully downloaded PDF.

Extract per paper:
- Methods used
- Datasets used
- Key concepts
- Performance metrics (EER, Accuracy, AUC, etc.)
- Year and venue (verify against metadata)

Save extraction as `{output_dir}/references/{ID}/extracted.json`.

### Step 5 — Summarize Papers

Using **reader-engine** summary generation:

**If full text available** (from Step 4):
```json
{
  "problem": "现有反欺骗系统在跨数据集泛化上表现不佳...",
  "method": "提出域对抗框架，使用梯度反转层...",
  "results": "ASVspoof 2019 LA 上 EER 0.83%...",
  "contribution": "首个系统性的域泛化基准测试...",
  "limitations": "仅评估英语语音...",
  "confidence": "high"
}
```

**If only metadata/abstract available:**
```json
{
  "problem": "<extracted from first 2 sentences of abstract>",
  "method": "<extracted from methods section>",
  "results": "<extracted from conclusions>",
  "contribution": "<inferred>",
  "limitations": null,
  "confidence": "low"
}
```

### Step 6 — Build Matrices and Graph Data

From extraction data of all papers:

**Matrix A — Paper × Method (3-level encoding):**
- Rows: all papers
- Columns: union of all methods discovered (exact union from paper data)
- Cell: 2 if paper uses/proposes method, 1 if mentioned/compared, 0 otherwise
- Use `method_roles` from reader-engine extraction to determine levels

**Matrix B — Paper × Dataset (3-level encoding):**
- Rows: all papers
- Columns: union of all datasets discovered (exact union from paper data)
- Cell: 2 if paper uses dataset, 1 if mentioned, 0 otherwise

**Matrix C — Paper × Paper Similarity:**
- Jaccard similarity based on shared methods + datasets + key concepts

**Graph data:**
- Nodes: paper nodes + method nodes + dataset nodes
- Edges: uses_method, uses_dataset, similarity (weight > 0.2)
- Paper-to-paper edges include `relation` field (extends/competes/uses/related) from reader-engine
- Clusters: group papers by topic keywords

### Step 7 — Render Webpage

Detect style axis (default: `auto` → domain-based selection).
Detect view mode axis (default: `correlation-matrix` + `blog-card-list` + `literature-graph`).

**Generate structured project directory (Mode B)** with:
- `index.html` — main page with inline data (works on file://)
- `css/style.css` — all styles
- `js/*.js` — modular JavaScript (particles.js, matrix.js, cards.js, graph.js, interactions.js, app.js)
- `data/matrix-data.json` — separated data file (for programmatic access)
- Tab navigation (Matrix / Cards / Graph)
- Pagination (12 cards per page)
- Expandable summaries per card
- Force-directed graph with cluster filtering
- Active style theme applied via `data-style` attribute

### Step 8 — Update Memory and Citations

Write state to `{output_dir}/pipeline-state.json`:
```json
{
  "run_id": "1",
  "topic": "<topic>",
  "style": "<style_id>",
  "started_at": "<ISO>",
  "completed_at": "<ISO>",
  "search": { "status": "done", "new_papers": [...], "queries_used": [...] },
  "extraction": { "status": "done", "papers": [...] },
  "summaries": { "status": "done", "count": 30 },
  "matrices": { ... },
  "graph": { ... }
}
```

Generate citations:
```bash
python scripts/generate_citations.py --input {output_dir}/search-results.json --output {output_dir}/references/
```

---

## Error Handling

| Scenario | Action |
|----------|--------|
| Search returns < 10 papers | Broaden search terms, retry once |
| PDF download fails for a paper | Log failure, continue with remaining |
| All PDF downloads fail | Use metadata-only extraction, mark confidence: "low" |
| PDF extraction fails (scanned/corrupt) | Use metadata-only extraction |
| Summarization fails | Use abstract as summary, mark low confidence |
| MCP tool timeout | Retry with exponential backoff (max 3 times) |
| Matrix build has missing data | Skip incomplete rows/columns, log warning |
