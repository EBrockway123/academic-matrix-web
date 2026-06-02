# Output Contract

## Output Modes

The skill supports two output modes depending on the workflow:

### Mode A — Single File (render-only, enhance-existing)

A single self-contained HTML file: **`matrix-dashboard.html`**

All CSS, JS, and data are inline. No external dependencies except Google Fonts.
Use this mode when the user provides pre-computed JSON data.

### Mode B — Structured Project (full-pipeline, document-analysis, search-only)

A structured project directory with separated concerns:

```
{output_dir}/
├── index.html                    # Main dashboard page (references css/js/data)
├── css/
│   └── style.css                 # All styles (design system + overrides + components)
├── js/
│   ├── app.js                    # Main app initialization
│   ├── particles.js              # Particle system
│   ├── matrix.js                 # Matrix rendering
│   ├── cards.js                  # Card grid rendering
│   ├── graph.js                  # Force-directed graph
│   └── interactions.js           # Tab switching, search, filter, pagination
├── data/
│   └── matrix-data.json          # Structured data (papers, methods, datasets, matrices, graph)
├── references/                   # Downloaded PDFs (if available)
│   ├── P001.pdf
│   ├── P002.pdf
│   └── ...
├── pipeline-state.json           # Pipeline metadata and state
└── README.md                     # Project description and usage
```

Use this mode when the pipeline searches, downloads, and analyzes real papers.

**Why structured?**
- CSS/JS can be independently edited and versioned
- Data JSON can be updated without touching the HTML
- References (PDFs) are organized alongside the dashboard
- Pipeline state enables incremental updates (enhance-existing workflow)

## Constraints

| Requirement | Specification |
|-------------|---------------|
| Dependencies | No external JS/CSS frameworks. D3.js (CDN) allowed for graph force layout only. |
| Fonts | Google Fonts CDN for `JetBrains Mono`, `Inter`, and `Noto Sans SC` |
| Data | JSON in separate file (Mode B) or inline `<script>` (Mode A) |
| HTML | Semantic HTML5: `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<footer>` |
| Encoding | UTF-8, `<meta charset="UTF-8">` |
| Viewport | `<meta name="viewport" content="width=device-width, initial-scale=1.0">` |
| Language | `<html lang="zh-CN" data-style="{style_id}">` with bilingual labels |
| Style | `data-style` attribute on `<html>` determines active theme |

## HTML Structure Template (Mode A — Single File)

For `render-only` and `enhance-existing` workflows, use this inline template:

```html
<!DOCTYPE html>
<html lang="zh-CN" data-style="{style_id}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{page_title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Inter:wght@400;500;600;700&family=Noto+Sans+SC:wght@400;500;700&display=swap" rel="stylesheet">
  <style>
    /* === Base Design System === */
    /* ... base tokens from design-system.md ... */

    /* === Style Overrides === */
    /* ... style-specific CSS from style fragment ... */

    /* === Header === */
    /* === Stats === */
    /* === Nav === */
    /* === Matrix === */
    /* === Cards === */
    /* === Graph === */
    /* === Pagination === */
    /* === Detail Panel === */
    /* === Footer === */
    /* === Responsive === */
  </style>
</head>
<body>
  <!-- Particle canvas (disabled if --particles: off) -->
  <canvas id="particle-canvas" aria-hidden="true"></canvas>

  <!-- Header -->
  <header class="page-header">
    <div class="header-meta">
      <span class="meta-topic">{topic}</span>
      <span class="meta-divider">&middot;</span>
      <span class="meta-count">{n} papers</span>
      <span class="meta-divider">&middot;</span>
      <time class="meta-date">{last_updated}</time>
    </div>
    <h1 class="page-title">{title}</h1>
    <p class="page-subtitle">{subtitle}</p>
  </header>

  <!-- Navigation -->
  <nav class="tab-bar" role="tablist">
    <div class="tab-group">
      <button class="tab active" data-tab="matrix" role="tab">Matrix</button>
      <button class="tab" data-tab="cards" role="tab">Papers</button>
      <button class="tab" data-tab="graph" role="tab">Graph</button>
    </div>
    <div class="tab-tools">
      <input type="text" class="search-input" placeholder="Filter papers..." aria-label="Filter papers">
    </div>
  </nav>

  <!-- Main content -->
  <main class="page-container">
    <!-- Tab: Matrix -->
    <section class="tab-panel active" id="panel-matrix" role="tabpanel">
      <div class="section-header">
        <h2 class="section-title">Paper &times; Method</h2>
        <div class="matrix-legend">
          <span class="legend-item"><span class="legend-swatch" style="background:var(--bg-surface)"></span> None</span>
          <span class="legend-item"><span class="legend-swatch" style="background:var(--accent-primary-dim)"></span> Mentioned</span>
          <span class="legend-item"><span class="legend-swatch" style="background:var(--accent-primary)"></span> Used</span>
        </div>
      </div>
      <div class="matrix-container" id="methodMatrix"></div>
      <div class="section-header" style="margin-top:var(--space-8)">
        <h2 class="section-title">Paper &times; Dataset</h2>
      </div>
      <div class="matrix-container" id="datasetMatrix"></div>
    </section>

    <!-- Tab: Cards -->
    <section class="tab-panel" id="panel-cards" role="tabpanel">
      <div class="section-header">
        <h2 class="section-title">Papers</h2>
        <select class="sort-select" aria-label="Sort papers">
          <option value="year">Year</option>
          <option value="relevance">Relevance</option>
        </select>
      </div>
      <div class="tag-filters" id="tagFilters">{filter_buttons}</div>
      <div class="paper-grid" id="paperGrid"></div>
      <nav class="pagination" id="pagination"></nav>
    </section>

    <!-- Tab: Graph -->
    <section class="tab-panel" id="panel-graph" role="tabpanel">
      <div class="section-header">
        <h2 class="section-title">Literature Graph</h2>
        <div class="graph-legend">{legend}</div>
      </div>
      <div class="graph-controls">{cluster_filters}</div>
      <canvas id="literature-graph" role="img" aria-label="Literature relationship graph"></canvas>
    </section>
  </main>

  <!-- Detail panel -->
  <aside class="detail-panel" id="detailPanel" hidden>
    <button class="detail-close" aria-label="Close">&times;</button>
    <div class="detail-content"></div>
  </aside>
  <div class="detail-overlay" id="detailOverlay" hidden></div>

  <!-- Footer -->
  <footer class="page-footer">
    <p>Generated {date} &middot; {n} papers &middot; {methods} methods &middot; {datasets} datasets</p>
  </footer>

  <!-- Embedded data -->
  <script id="matrix-data" type="application/json">
    {JSON_DATA}
  </script>

  <!-- D3.js for force-directed graph layout -->
  <script src="https://d3js.org/d3.v7.min.js"></script>

  <!-- All JavaScript here -->
  <script>
    // --- Data ---
    // --- Render: Particles ---
    // --- Render: Stats ---
    // --- Render: Matrix ---
    // --- Render: Cards ---
    // --- Render: Graph ---
    // --- Render: Pagination ---
    // --- Interactions ---
    // --- Init ---
  </script>
</body>
</html>
```

## HTML Structure Template (Mode B — Structured Project)

For `full-pipeline`, `document-analysis`, and `search-only` workflows, use separated files:

**index.html** — references external CSS/JS/data:
```html
<!DOCTYPE html>
<html lang="zh-CN" data-style="{style_id}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{page_title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Inter:wght@400;500;600;700&family=Noto+Sans+SC:wght@400;500;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="css/style.css">
</head>
<body>
  <canvas id="particle-canvas" aria-hidden="true"></canvas>
  <header class="page-header">
    <div class="header-meta">
      <span class="meta-topic">{topic}</span>
      <span class="meta-divider">&middot;</span>
      <span class="meta-count">{n} papers</span>
      <span class="meta-divider">&middot;</span>
      <time class="meta-date">{last_updated}</time>
    </div>
    <h1 class="page-title">{title}</h1>
    <p class="page-subtitle">{subtitle}</p>
  </header>
  <nav class="tab-bar" role="tablist">
    <div class="tab-group">
      <button class="tab active" data-tab="matrix">Matrix</button>
      <button class="tab" data-tab="cards">Papers</button>
      <button class="tab" data-tab="graph">Graph</button>
    </div>
    <div class="tab-tools">
      <input type="text" class="search-input" placeholder="Filter papers..." aria-label="Filter papers">
    </div>
  </nav>
  <main class="page-container">...</main>
  <aside class="detail-panel" id="detailPanel">...</aside>
  <div class="detail-overlay" id="detailOverlay"></div>
  <footer class="page-footer">
    <p>Generated {date} &middot; {n} papers &middot; {methods} methods &middot; {datasets} datasets</p>
  </footer>

  <script>
    // Load data from external JSON
    fetch('data/matrix-data.json')
      .then(r => r.json())
      .then(data => { window.MATRIX_DATA = data; initApp(data); });
  </script>
  <!-- D3.js for force-directed graph layout -->
  <script src="https://d3js.org/d3.v7.min.js"></script>
  <script src="js/particles.js"></script>
  <script src="js/matrix.js"></script>
  <script src="js/cards.js"></script>
  <script src="js/graph.js"></script>
  <script src="js/interactions.js"></script>
  <script src="js/app.js"></script>
</body>
</html>
```

**css/style.css** — all styles in one file, organized by component sections.
**js/*.js** — one file per functional module.
**data/matrix-data.json** — the data JSON (same schema as inline version).

**⚠️ Important: `file://` CORS workaround**

Mode B uses a **dual-output strategy** to solve the CORS problem:

1. **Primary: Self-contained `index.html`** — data is embedded inline as `<script id="matrix-data" type="application/json">`. This file works immediately when opened via `file://` protocol. The JS reads data via `JSON.parse(document.getElementById('matrix-data').textContent)`.

2. **Secondary: Separated files** — `css/style.css`, `js/*.js`, `data/matrix-data.json` exist alongside `index.html` for programmatic access and editing. The external `data/matrix-data.json` is the canonical data source for tools/scripts.

3. **Local server convenience** — generate a `serve.bat` (Windows) / `serve.sh` (Unix) that starts a simple HTTP server:
   ```bat
   @echo off
   echo Starting local server at http://localhost:8080
   python -m http.server 8080
   ```
   ```bash
   #!/bin/bash
   echo "Starting local server at http://localhost:8080"
   python3 -m http.server 8080
   ```

**Data loading priority in JS:**
```javascript
// 1. Try inline data (works on file://)
const inlineData = document.getElementById('matrix-data');
if (inlineData) {
  window.MATRIX_DATA = JSON.parse(inlineData.textContent);
  initApp(window.MATRIX_DATA);
} else {
  // 2. Fall back to fetch (works on http://)
  fetch('data/matrix-data.json')
    .then(r => r.json())
    .then(data => { window.MATRIX_DATA = data; initApp(data); });
}
```

## Data Integrity Rules

These rules prevent the most common data bugs. **Verify before delivery.**

### Rule 1: Matrix Columns Must Match Methods Array
`paper_method.cols` must contain EVERY method that any paper actually uses.
If a paper's `methods[]` contains "DARTS", then "DARTS" must appear in `paper_method.cols`
and that paper's row must have `1` at the corresponding column index.

**Verification:** For each paper, check that its matrix row has at least one `1` for every
method in its `methods[]` array (excluding papers with empty methods).

### Rule 2: meta.style Must Match HTML data-style (Prevention Rule from M1)
The `meta.style` field in the embedded JSON must equal the `data-style` attribute on `<html>`.
**Prevention:** When generating HTML, set `meta.style` FIRST, then use the same value for
`data-style`. Never set them independently. Write them in the same code block to ensure consistency.

```javascript
// CORRECT: set both in one atomic operation
const styleId = detectStyle(userRequest, domain);
meta.style = styleId;           // JSON data
html.setAttribute('data-style', styleId);  // HTML attribute
// Both are guaranteed to match because they use the same variable.
```

### Rule 3: Graph Nodes Must Cover All Papers
Every paper in `papers[]` should have a corresponding node in `graph.nodes[]` with
`type: "paper"` and matching `id`.

### Rule 4: Cluster Colors Must Be Distinct
No two clusters should share the same color. Avoid using the theme's `--accent-primary`
(near-white in dark themes) for more than one cluster — they become indistinguishable.

## Post-Generation Self-Review

Before delivering the HTML file, run the full checklist from `references/self-review-checklist.md`.
Key checks:
1. Open in browser (file://) — loads without console errors
2. Stats bar shows correct numbers (not '—')
3. Matrix has no all-zero rows for papers that have methods
4. Search + tag filters compose correctly
5. Graph renders and rotates on the Graph tab
6. Detail panel opens with correct data
7. Responsive at 768px, 1024px, 1440px breakpoints
8. `prefers-reduced-motion` respected

## Data JSON Schema

The `<script id="matrix-data">` block must contain:

```json
{
  "meta": {
    "version": "2.1.0",
    "title": "<page title>",
    "subtitle": "<research topic>",
    "style": "<style_id>",
    "generated_at": "<ISO timestamp>",
    "paper_count": "<total papers>",
    "new_count": "<papers added this run>",
    "last_updated": "<ISO date>",
    "sources": ["CrossRef", "PubMed", "arXiv"]
  },
  "papers": [
    {
      "id": "P001",
      "title": "<paper title>",
      "authors": ["<author list>"],
      "venue": "<venue>",
      "year": "<year>",
      "abstract_short": "<first 100 chars>",
      "metrics": { "<metric_name>": "<value>" },
      "methods": ["<method1>", "<method2>"],
      "method_roles": {"<method1>": "use|mention", "<method2>": "use|mention"},
      "datasets": ["<dataset1>", "<dataset2>"],
      "key_concepts": ["<concept1>", "<concept2>"],
      "doi": "<doi or null>",
      "arxiv_id": "<arxiv id or null>",
      "pdf_url": "<pdf url or null>",
      "extraction_source": "full_text_llm | metadata_llm",
      "confidence": "high | low",
      "added_date": "<ISO date>",
      "is_new": true,
      "summary": {
        "problem": "<研究问题>",
        "method": "<方法概述>",
        "results": "<主要结果>",
        "contribution": "<核心贡献>",
        "limitations": "<局限性或 null>",
        "confidence": "high | low"
      }
    }
  ],
  "methods": ["<all unique methods>"],
  "datasets": ["<all unique datasets>"],
  "matrices": {
    "paper_method": {
      "rows": ["P001", "P002"],
      "cols": ["<method1>", "<method2>"],
      "values": [[2, 0], [0, 2]]
    },
    "paper_dataset": {
      "rows": ["P001", "P002"],
      "cols": ["<dataset1>", "<dataset2>"],
      "values": [[2, 2], [2, 0]]
    },
    "paper_similarity": {
      "rows": ["P001", "P002"],
      "cols": ["P001", "P002"],
      "values": [[1.0, 0.6], [0.6, 1.0]]
    }
  },
  "graph": {
    "nodes": [
      {"id":"P001","type":"paper","label":"<title>","group":"T1","size":10,"year":2024},
      {"id":"M_WavLM","type":"method","label":"WavLM","group":"methods","size":15},
      {"id":"D_ASVspoof","type":"dataset","label":"ASVspoof 2019","group":"datasets","size":12}
    ],
    "edges": [
      {"source":"P001","target":"M_WavLM","weight":1,"type":"uses_method"},
      {"source":"P001","target":"D_ASVspoof","weight":1,"type":"uses_dataset"},
      {"source":"P001","target":"P005","weight":0.5,"type":"similarity","relation":"extends"}
    ],
    "clusters": [
      {"id":"T1","label":"<topic 1>","color":"#E6397C"},
      {"id":"T2","label":"<topic 2>","color":"#00F0FF"}
    ]
  }
}
```

### Version Field

The `meta.version` field tracks the JSON schema version for forward compatibility:

| Version | Changes |
|---------|---------|
| `2.1.0` | Current version. 3-level matrix encoding, CSS variable colors, self-contained engines, method_roles, extraction_source, graph edge relations. |
| `2.0.0` | Added summary, graph, incremental fields. |
| `1.0.0` | Original schema (papers, methods, datasets, matrices only). |

When reading data, check `meta.version` to determine which fields are available.
If `version` is missing, treat as `1.0.0`.

### New Fields (v2.0+)

| Field | Since | Purpose |
|-------|-------|---------|
| `meta.version` | v2.1.0 | JSON schema version |
| `meta.style` | v2.0.0 | Style ID used for this page |
| `papers[].method_roles` | v2.1.0 | Per-method role: `"use"` (matrix=2) or `"mention"` (matrix=1) |
| `papers[].extraction_source` | v2.1.0 | `"full_text_llm"` or `"metadata_llm"` |
| `papers[].summary` | v2.0.0 | Structured summary per paper |
| `papers[].summary.confidence` | v2.0.0 | `"high"` or `"low"` |
| `graph` | v2.0.0 | Force-directed graph data (nodes, edges, clusters) |
| `graph.edges[].relation` | v2.1.0 | Semantic relation: `"extends"`, `"competes"`, `"uses"`, `"related"` |
| `matrices.*.values` | v2.1.0 | 3-level encoding: 0=none, 1=mention, 2=use |

### Incremental Fields

| Field | Purpose |
|-------|---------|
| `meta.new_count` | Papers added in this run |
| `meta.last_updated` | Date of most recent addition |
| `papers[].added_date` | When this paper was first added |
| `papers[].is_new` | `true` if added this run |

## Pre-Delivery Checklist

Before delivering the HTML file, verify:

- [ ] HTML validates (no unclosed tags, proper nesting)
- [ ] `data-style` attribute set on `<html>` element
- [ ] All colors use CSS variables (no hardcoded hex in components)
- [ ] Matrix is keyboard-navigable (arrow keys, Enter selects)
- [ ] Responsive at 768px, 1024px, 1440px breakpoints
- [ ] `prefers-reduced-motion` respected (no particles, no animations)
- [ ] Data JSON in `<script id="matrix-data">` parses correctly
- [ ] Page loads under 2 seconds (no heavy external assets)
- [ ] Chinese text renders correctly (Noto Sans SC loaded)
- [ ] Monospace headings render correctly (JetBrains Mono loaded)
- [ ] All interactive elements have hover/focus states
- [ ] Tooltip positioning avoids viewport overflow
- [ ] Card stagger animation works on initial load
- [ ] Matrix color scale matches the heatmap specification
- [ ] Footer shows generation metadata and timestamp
- [ ] Pagination works correctly (12 cards per page)
- [ ] Summary section renders in cards (expandable)
- [ ] Graph renders on canvas (nodes, edges, labels)
- [ ] Graph drag/zoom/pan interactions work
- [ ] Graph cluster filter checkboxes work
- [ ] CSS organized by component sections with comments
- [ ] JS organized by functional modules with comments
- [ ] Tab switching works (matrix / cards / graph)
