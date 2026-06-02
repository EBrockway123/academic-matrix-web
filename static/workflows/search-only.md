# Workflow: Search Only

## Overview

Search and download literature without rendering a webpage. Useful when the
user wants to build a reference library first and render later.

All operations are self-contained using the internalized engine modules.

## Trigger

User wants to search for papers on a topic without generating a visualization.

## Steps

### 1. Parse Topic

Extract keywords from the topic (same as full-pipeline Step 1).

### 2. Search Literature

```bash
python scripts/academic_search.py --query "{query}" --max 30 --years 2020-2026 --output {output_dir}/search-results.json --verbose
```

- Searches CrossRef + arXiv in parallel (no API keys needed)
- Deduplicates and ranks results
- Target: 25-40 papers

### 3. Download PDFs

```bash
python scripts/download_pdfs.py --input {output_dir}/search-results.json --output {output_dir}/references/ --max-concurrent 5 --verbose
```

- Downloads from arXiv → direct URL → CrossRef DOI → Unpaywall
- Validates each PDF (magic bytes, size > 10KB)
- Tracks progress in download-state.json

### 4. Generate Citations

```bash
python scripts/generate_citations.py --input {output_dir}/search-results.json --output {output_dir}/references/
```

- Generates BibTeX entries for all papers with DOI/arXiv ID
- Generates RIS entries
- Writes to `library.bib` and `library.ris`

### 5. Update State

Write search results to `pipeline-state.json` with `search.status: "done"`.

## Output

- `output/ref-matrix/references/` — Downloaded PDFs + metadata
- `output/ref-matrix/references/library.bib` — BibTeX citations
- `output/ref-matrix/references/library.ris` — RIS citations
- `output/ref-matrix/pipeline-state.json` — Search state (can be used later by render-only or enhance-existing)
