# Document Analysis Workflow

## Purpose

Takes a research document (project manual, technical report, literature review, thesis proposal)
as input. Extracts research keywords from the document, then triggers the full-pipeline to
search for real related literature, build correlation matrices, and render the dashboard.

This workflow bridges the gap between "user has a research document" and "user needs a
literature correlation matrix". Instead of just rendering the document content, it uses
the document as a seed to find real related papers.

All operations are self-contained using the internalized engine modules.

---

## Input

A research document in any format:
- Markdown file (.md) — project manual, technical spec, literature review
- PDF file (.pdf) — published paper, thesis proposal
- Pasted text — research description, abstract, methodology section

The document should contain research-relevant content:
- Method names (WavLM, BEATs, contrastive learning, etc.)
- Dataset names (ASVspoof, LibriSpeech, etc.)
- Evaluation metrics (EER, accuracy, AUC, etc.)
- Research problems and objectives
- Related work references

---

## Workflow (6 Steps)

### Step 1 — Parse and Extract Keywords

Read the input document thoroughly. Extract structured keyword groups:

| Group | Extraction Rule | Example |
|-------|----------------|---------|
| **Core problem** | From title, abstract, introduction | 语音伪造检测, voice forgery detection |
| **Methods** | Named techniques, algorithms, architectures | WavLM, BEATs, LoRA, 交叉注意力, 对比学习 |
| **Datasets** | Named datasets, benchmarks | ASVspoof 2019, WaveFake, MLAAD |
| **Metrics** | Evaluation measures | EER, minDCF, AUROC, AUC |
| **Tasks** | What the system does | 二分类, 攻击类型分类, 开放集检测 |
| **Domains** | Application area | 语音安全, 音频处理, 对抗机器学习 |
| **Related techniques** | Adjacent methods mentioned | 自监督学习, 域适应, 梯度反转 |
| **References** | Papers cited in the document | [1] Ben-David 2010, [6] Yamagishi 2019 |

**Implementation:** Use the document's section structure to guide extraction:
- 第一章/Introduction → core problem, motivation
- 第二章/Related Work → methods, datasets, baselines
- 第三章-第六章/Method → detailed method keywords
- 第八章/Experiments → datasets, metrics, baselines
- 第十章/References → cited papers (use for relevance validation)

### Step 2 — Build Search Queries

From extracted keywords, generate 4-6 query groups:

```
Group 1 (Core): "voice forgery detection" OR "audio anti-spoofing" OR "speech deepfake detection"
Group 2 (Methods): "WavLM speech" OR "self-supervised speech representation"
Group 3 (Methods): "contrastive learning anti-spoofing" OR "disentangled representation"
Group 4 (Domain): "domain generalization speech" OR "cross-domain anti-spoofing"
Group 5 (Technique): "open-set recognition" OR "energy-based OOD detection"
Group 6 (Datasets): "ASVspoof" OR "Voice Forgery Dataset"
```

**Query construction rules:**
- Each group targets one research dimension
- Use English keywords (better coverage in academic databases)
- Include both broad and specific terms
- Max 3-4 terms per query to avoid zero results

### Step 3 — Search Literature

Using **search-engine** (`static/core/search-engine.md`):

Execute all query groups across:
- **arXiv** — best for CS/AI preprints (primary source)
- **Semantic Scholar** — citation graph, relevance ranking
- **CrossRef** — DOI-based, journal papers
- **PubMed** — if domain is bio/medical

**Deduplication:**
- Primary: DOI match
- Secondary: title + first author Jaccard ≥ 0.85

**Ranking:**
- Relevance to extracted keywords (0.5)
- Recency — prefer 2020-2026 (0.3)
- Citation count (0.2)

**Target:** 25-40 unique papers after deduplication.

**Quality filter:**
- Must be peer-reviewed or reputable preprint (arXiv, bioRxiv)
- Must be in the research domain (not tangentially related)
- Prefer papers that directly compare with methods mentioned in the document

### Step 4 — Download, Read, and Extract

For each paper in the ranked list:

1. **Download PDF** via **download-engine** (`static/core/download-engine.md`, max 5 concurrent)
2. **Read and extract** via **reader-engine** (`static/core/reader-engine.md`):
   - Methods used
   - Datasets used
   - Key concepts
   - Performance metrics (EER, Accuracy, AUC, etc.)
   - Year, venue, authors
3. **Generate structured summary:**
   - problem: what gap does this paper address?
   - method: what approach do they propose?
   - results: quantitative results on benchmarks
   - contribution: what's novel?
   - limitations: what's missing?
   - confidence: "high" if from full text, "low" if from metadata only

### Step 5 — Build Matrices and Graph

From extraction data of all papers:

**Matrix A — Paper × Method (binary):**
- Rows: all papers
- Columns: union of all methods discovered
- Cell: 1 if paper uses method, 0 otherwise

**Matrix B — Paper × Dataset (binary):**
- Rows: all papers
- Columns: union of all datasets discovered
- Cell: 1 if paper uses dataset, 0 otherwise

**Matrix C — Paper × Paper Similarity (Jaccard):**
- Based on shared methods + datasets + key concepts

**Graph data:**
- Nodes: paper nodes (circle) + method nodes (diamond) + dataset nodes (square)
- Edges: uses_method (solid), uses_dataset (solid), similarity (dashed, weight > 0.2)
- Clusters: group papers by topic keywords

### Step 6 — Render and Deliver

1. Detect style axis (default: auto → domain-based)
2. Detect output mode (default: all three — matrix + cards + graph)
3. Generate self-contained HTML with all data embedded
4. Run review-agent for validation
5. Deliver HTML file

**Additionally**, provide a brief summary to the user:
- How many papers found vs. cited in the document
- Which methods/datasets are most represented
- Any gaps (methods mentioned in document but no papers found)

---

## Error Handling

| Scenario | Action |
|----------|--------|
| Document has no recognizable research content | Report error, ask user to provide a research topic instead |
| Fewer than 10 papers found | Broaden search terms, retry with synonym queries |
| PDF download fails for a paper | Log failure, continue with remaining papers |
| PDF extraction fails | Use metadata-only extraction, mark confidence: "low" |
| Document references papers not found in search | Include referenced papers in the graph as "cited" nodes |
