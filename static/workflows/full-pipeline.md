# Workflow: Full Pipeline

## Overview

The complete academic workflow: topic analysis → search → download → read →
summarize → build matrices → build graph → render webpage → self-review.

All operations are self-contained using the internalized engine modules
(search-engine, download-engine, reader-engine, citation-engine).

## Trigger

User provides a research topic string and wants the full reference preparation
and visualization pipeline.

## Steps

### 1. Parse Topic

Extract keywords from the topic:
- Core subject, method keywords, dataset keywords, task keywords, domain keywords
- Use domain knowledge to infer related terms

### 2. Search Literature

```bash
python scripts/academic_search.py --query "{query}" --max 30 --years 2020-2026 --output {output_dir}/search-results.json --verbose
```

- Searches CrossRef + arXiv in parallel (no API keys needed)
- Deduplicates by DOI and title Jaccard ≥ 0.80
- Ranks by relevance (0.5) + recency (0.3) + citations (0.2)
- Target: 25-40 papers

### 3. Download PDFs

```bash
python scripts/download_pdfs.py --input {output_dir}/search-results.json --output {output_dir}/references/ --max-concurrent 5 --verbose
```

- Downloads from arXiv → direct URL → CrossRef DOI → Unpaywall
- Validates PDFs (magic bytes, size > 10KB)
- Tracks progress in download-state.json
- Skips already downloaded files

### 4. Read and Extract

Using **reader-engine** (`static/core/reader-engine.md`) for each paper:
- If PDF available: full-text extraction (methods, datasets, key_concepts, metrics, year, venue)
- If PDF unavailable: metadata-only extraction from abstract, mark confidence: "low"
- Save extraction per paper as extracted.json

### 5. Summarize Papers

Using **reader-engine** summary generation:
- If full text available: synthesize structured summary {problem, method, results, contribution, limitations}
- If metadata only: extract from abstract, mark confidence: "low"

### 6. Build Matrices

From extraction data:
- Paper × Method binary matrix
- Paper × Dataset binary matrix
- Paper × Paper Jaccard similarity matrix

### 7. Build Graph

Construct graph data:
- Nodes: papers + methods + datasets
- Edges: uses_method, uses_dataset, similarity (weight > 0.2)
- Clusters: group by topic keywords

### 8. Detect Style

If style is `auto`, select based on domain:
- Speech/Audio → `neon-blue`
- Vision/CV → `lime-pink`
- NLP/Text → `neon-purple`
- Security → `sweet-dark`

### 9. Render Webpage

Load design-system.md + style fragment + output mode fragments.
Generate single self-contained HTML file with:
- Tab navigation (Matrix / Cards / Graph)
- Pagination (12 cards/page)
- Expandable summaries
- Force-directed graph with cluster filter
- Active style theme

### 10. Self-Review

Invoke review-agent to validate output.
Auto-fix issues, report warnings.
Deliver final file.

### 11. Update State

Write pipeline-state.json with all results.

### 12. Generate Citations

```bash
python scripts/generate_citations.py --input {output_dir}/search-results.json --output {output_dir}/references/
```

- Generates BibTeX entries for all papers with DOI/arXiv ID
- Generates RIS entries
- Writes to `library.bib` and `library.ris`

## Output

- `output/ref-matrix/matrix-dashboard.html` — Interactive webpage
- `output/ref-matrix/references/` — Downloaded PDFs + metadata + extractions
- `output/ref-matrix/pipeline-state.json` — Full pipeline state
- `output/ref-matrix/references/library.bib` — BibTeX citations
- `output/ref-matrix/references/library.ris` — RIS citations
