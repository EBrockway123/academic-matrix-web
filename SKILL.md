---
name: academic-matrix-web
description: >-
  Full-stack academic workflow skill. Given a research topic, searches literature,
  downloads PDFs, reads and extracts data, generates structured summaries, builds
  correlation matrices, and renders an interactive webpage with modular CSS/JS
  architecture, ES modules, D3 SVG graph with zoom/pan, pagination, and multiple
  style themes. Supports 8 color themes and 5 workflow modes. All operations are
  self-contained — no external skill dependencies.
version: 2.2.0
---

# Academic Matrix Web

## Router

This skill uses a static/dynamic split architecture with **three routing axes**.
The `static/core/` files are always loaded. The `static/fragments/` and
`static/workflows/` files are loaded conditionally based on detected axes.

**Self-contained design:** All search, download, reading, and citation operations
are handled by internalized engine modules in `static/core/` — no external skill
dependencies.

---

## Routing Protocol (6 Steps)

### Step 1 — Load Manifest and Core

Read `manifest.yaml` first. Then load every file listed under `always_load`:

- `static/core/design-system.md` — base design tokens, style override mechanism
- `static/core/layout-rules.md` — grid system, responsive breakpoints, component layout
- `static/core/animation-spec.md` — particle system, transitions, micro-interactions
- `static/core/output-contract.md` — data JSON schema, HTML template, deliverable spec
- `static/core/search-engine.md` — multi-source literature search (MCP tools)
- `static/core/download-engine.md` — batch PDF download with validation
- `static/core/reader-engine.md` — PDF extraction + structured summarization
- `static/core/citation-engine.md` — BibTeX/RIS generation
- `references/self-review-checklist.md` — real-world error checklist

### Step 2 — Detect Workflow Axis

Use the detection logic defined in `manifest.yaml` under `axes.workflow.detect`.
The priority order is:

1. `render-only` — ONLY if input is explicitly pre-computed JSON with "meta" and "papers" keys
2. `document-analysis` — if input is a research document (.md, .pdf, .docx, or long text with research structure)
3. `full-pipeline` — if input is a short topic string (≤200 chars)
4. `search-only` — if user explicitly wants only search/download without rendering
5. `enhance-existing` — if user has an existing library or pipeline-state.json

**Critical rule: NEVER default to `render-only` unless the input is explicitly pre-computed JSON data.**

Load the matching workflow fragment from `static/workflows/` and execute the agent
workflow (see `agents/academic-matrix-agent.md`).

### Step 3 — Detect Style Axis

Map the user's request to the style axis using `manifest.yaml` under `axes.style.detect`:

| Signal | Axis Value |
|--------|------------|
| User explicitly names a style | That style |
| User says "默认" or no style specified | `auto` |

If `auto`, the agent selects based on research domain:
- Speech/Audio → `neon-blue`
- Vision/CV → `lime-pink`
- NLP/Text → `neon-purple`
- Security/Adversarial → `sweet-dark`
- Other → `neon-blue` (fallback)

Load the matching style fragment from `static/fragments/styles/`.

### Step 4 — Detect Output Mode Axis

Map the user's request to one or more output modes using `manifest.yaml` under `axes.output_mode.detect`:

| Signal | Axis Value(s) |
|--------|---------------|
| User wants matrix/heatmap | `correlation-matrix` |
| User wants card list/blog | `blog-card-list` |
| User wants graph/network | `literature-graph` |
| User wants "everything" or unspecified | All three |

Default: `correlation-matrix` + `blog-card-list`

Load matching fragment(s) from `static/fragments/`.

### Step 5 — Build the Webpage

Layer the loaded materials in order:

1. **Design system** — set base color variables, font stacks, spacing tokens
2. **Layout rules** — build the page skeleton with sticky nav, sections
3. **Component fragment(s)** — implement matrix, card, and/or graph components
4. **Output contract** — generate modular files, validate structure

**All workflows produce a structured project directory:**

```
{output_dir}/
├── index.html                    # Entry point (~120 lines)
├── css/
│   ├── design-tokens.css         # CSS custom properties
│   ├── base.css                  # Reset & typography
│   ├── layout.css                # Page structure
│   └── components.css            # All components
├── js/
│   ├── main.js                   # Entry (ES module)
│   ├── state.js                  # Centralized state
│   ├── data.js                   # Data loading
│   ├── utils.js                  # Escaping, filtering, debounce
│   ├── particles.js              # Canvas background
│   ├── matrix-view.js            # Matrix rendering
│   ├── card-view.js              # Card grid + pagination
│   ├── graph-view.js             # D3 SVG graph + zoom/pan
│   ├── detail-panel.js           # Slide-out panel
│   ├── filters.js                # Tag filters
│   └── interactions.js           # All event bindings
├── data/
│   └── matrix-data.json          # Papers, methods, datasets, matrices, graph
├── references/                   # Downloaded PDFs
├── pipeline-state.json
├── serve.bat
└── README.md
```

**Key architectural decisions:**
- ES modules with explicit `import`/`export` — no global scope pollution
- CSS split into 4 layers: tokens → base → layout → components
- Data loaded via `fetch('data/matrix-data.json')`
- Graph renders lazily (only when tab is activated) to avoid zero-size layout
- D3 SVG (not Canvas) for graph — simpler, supports CSS styling, zoom via d3.zoom()
- All user text escaped via `esc()` before `innerHTML`
- State centralized in `state.js` shared object

### Step 6 — Self-Review

After generating the HTML, invoke the review-agent to validate:
- HTML structure, CSS validity, JS correctness
- Data integrity, matrix dimensions, graph node references
- Accessibility (aria labels, keyboard nav, contrast)
- Style consistency (CSS variables, no hardcoded colors)
- Pagination correctness, graph rendering

The review-agent auto-fixes issues it can, and reports the rest.
Only deliver the final file after review passes.

---

## Quick Reference

### Workflow Modes

| Mode | Input | Actions | Output |
|------|-------|---------|--------|
| `document-analysis` | Research document (.md/.pdf) | Extract keywords → Search → Download → Read → Summarize → Build → Render | Structured project + HTML |
| `full-pipeline` | Topic string | Search → Download → Read → Summarize → Build → Render | HTML + PDFs + Citations |
| `search-only` | Topic string | Search → Download → Citation | PDFs + BibTeX + RIS |
| `render-only` | JSON data | Render | HTML |
| `enhance-existing` | Topic + existing library | Add summaries/graph → Re-render | Updated HTML |

### Style Themes

| ID | Name | Primary | Secondary | Background |
|----|------|---------|-----------|------------|
| `sweet-dark` | 炭黑甜酷 | #E6397C | #1A1A1D | Dark |
| `neon-purple` | 霓虹帝王 | #7B2CBF | #FFF000 | Dark |
| `lime-pink` | 青柠芭乐 | #ACFE6C | #FF449E | Dark |
| `neon-blue` | 霓虹电光 | #00F0FF | #9D00FF | Dark |
| `deep-sea` | 深海柔白 | #122E8A | #F5EFEA | Dark |
| `tea-red` | 茶花无白 | #E72D48 | #F1DDDF | Light |
| `clear-blue` | 清水捣蓝 | #91CFD5 | #113056 | Dark |
| `sakura-green` | 樱花墨绿 | #FFB7C5 | #014421 | Dark |
| `auto` | 自动 | Domain-based | — | — |

### View Modes (Visual Components)

| Mode | Component | Key Features |
|------|-----------|--------------|
| `correlation-matrix` | N×N heatmap | 3-level color encoding, tooltip, click-to-detail |
| `blog-card-list` | Paper cards | Sort, filter, search, pagination, expandable summaries |
| `literature-graph` | Force-directed graph | Drag, zoom, cluster filter, click-to-detail |

### Output Format (File Organization)

All workflows produce a **structured project directory** with separated CSS, JS, and data files.
ES modules require HTTP serving — use the generated `serve.bat` to start a local server.

```
{output_dir}/
├── index.html          # Skeleton (~120 lines)
├── css/                # 4-layer CSS (tokens, base, layout, components)
├── js/                 # 11 ES modules
├── data/               # matrix-data.json
├── references/         # Downloaded PDFs
├── serve.bat           # python -m http.server 8080
└── README.md
```

**Invalid combinations:**
- `search-only` + `literature-graph` — no extraction data to build graph
- `search-only` + `correlation-matrix` — no extraction data to build matrix

### Agent Dependencies

| Agent | Path | Role |
|-------|------|------|
| academic-matrix-agent | `agents/academic-matrix-agent.md` | Full pipeline execution |
| review-agent | `agents/review-agent.md` | Output validation and auto-fix |

### Language Strategy

| Context | Language |
|---------|----------|
| UI labels (tabs, buttons, badges) | 中文 |
| Code comments | English |
| Data schema keys | English |
| Paper content (title, abstract, summary) | Preserve original language |
| Skill documentation | English (with Chinese examples where helpful) |

### Internalized Engine Modules

| Module | File | Purpose |
|--------|------|---------|
| search-engine | `static/core/search-engine.md` | Multi-source literature search via MCP tools |
| download-engine | `static/core/download-engine.md` | Batch PDF download with validation |
| reader-engine | `static/core/reader-engine.md` | PDF extraction + structured summarization |
| citation-engine | `static/core/citation-engine.md` | BibTeX/RIS generation |

### Skill Dependencies

**None.** All operations are self-contained using the internalized engine modules.
