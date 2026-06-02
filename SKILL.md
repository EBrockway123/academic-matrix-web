---
name: academic-matrix-web
description: >-
  Full-stack academic workflow skill. Given a research topic, searches literature,
  downloads PDFs, reads and extracts data, generates structured summaries, builds
  correlation matrices, and renders an interactive webpage with multiple style
  themes, pagination, and a force-directed literature graph. Supports 8 color
  themes, 3 output modes, and 5 workflow modes. All operations are self-contained —
  no external skill dependencies.
version: 2.1.0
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
2. **Style overrides** — apply style fragment's CSS custom properties via `[data-style="..."]`
3. **Layout rules** — build the page skeleton with CSS Grid
4. **Animation spec** — add particle canvas, glow effects, transitions
5. **Component fragment(s)** — implement matrix, card, and/or graph components
6. **Output contract** — embed data JSON, validate structure

**Choose output mode based on workflow:**

- `render-only` / `enhance-existing` → **Mode A**: single self-contained HTML file
  - All CSS/JS inline, data embedded in `<script id="matrix-data">`
  - Output: `matrix-dashboard.html`

- `full-pipeline` / `document-analysis` / `search-only` → **Mode B**: structured project directory
  - `index.html` + `css/style.css` + `js/*.js` + `data/matrix-data.json`
  - Downloaded PDFs in `references/`
  - Pipeline state in `pipeline-state.json`
  - Output: `{output_dir}/` directory

Both modes use the same HTML structure, CSS tokens, and JS logic. The only difference
is whether assets are inline or in separate files.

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

| Format | Description | Workflows |
|--------|-------------|-----------|
| **Mode A** | Single self-contained HTML file | render-only, enhance-existing |
| **Mode B** | Structured project directory (index.html + css/ + js/ + data/ + serve script) | full-pipeline, document-analysis, search-only |

**Invalid combinations:**
- `search-only` + `literature-graph` — no extraction data to build graph
- `search-only` + `correlation-matrix` — no extraction data to build matrix
- `render-only` without graph data + `literature-graph` — missing graph.nodes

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
