# Output Contract

## Output Mode — Always Structured Project

The skill now produces a **structured project directory** for ALL workflows.
Single-file "Mode A" is deprecated — it produced unmaintainable 4000+ line files.

```
{output_dir}/
├── index.html                    # Entry point (~120 lines, skeleton only)
├── css/
│   ├── design-tokens.css         # CSS custom properties & theme variables
│   ├── base.css                  # Reset, typography, utilities
│   ├── layout.css                # Page structure, header, nav, footer
│   └── components.css            # Matrix, cards, graph, detail panel, pagination, tags
├── js/
│   ├── main.js                   # Entry point (DOMContentLoaded → boot)
│   ├── state.js                  # Centralized app state
│   ├── data.js                   # fetch() matrix-data.json
│   ├── utils.js                  # esc(), debounce(), filter/sort helpers
│   ├── particles.js              # Canvas particle background
│   ├── matrix-view.js            # Matrix grid rendering
│   ├── card-view.js              # Card grid + pagination
│   ├── graph-view.js             # D3 force-directed graph + zoom/pan
│   ├── detail-panel.js           # Slide-out detail panel
│   ├── filters.js                # Tag filter rendering & logic
│   └── interactions.js           # Tab switching, search, click delegation, keyboard nav
├── data/
│   └── matrix-data.json          # Structured data (papers, methods, datasets, matrices, graph)
├── references/                   # Downloaded PDFs (if available)
│   ├── P001.pdf
│   └── ...
├── pipeline-state.json           # Pipeline metadata
├── serve.bat                     # Convenience: python -m http.server 8080
└── README.md                     # Project description
```

**Why structured only?**
- ES modules require HTTP serving — `file://` protocol is not supported for `import`/`export`
- CSS/JS can be independently edited, reviewed, and versioned
- Data JSON can be updated without touching HTML
- References (PDFs) are organized alongside the dashboard
- Pipeline state enables incremental updates
- Produces clean, professional output suitable for GitHub pages or any static host

## Constraints

| Requirement | Specification |
|-------------|---------------|
| Dependencies | No external JS/CSS frameworks. D3.js v7 (CDN) for graph force layout only |
| Fonts | Google Fonts CDN: `JetBrains Mono`, `Inter`, `Noto Sans SC` |
| Data | External `data/matrix-data.json`, loaded via `fetch()` |
| JS Architecture | ES modules (`<script type="module">`) with explicit `import`/`export` |
| CSS Architecture | 4-layer: tokens → base → layout → components |
| HTML | Semantic HTML5: `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<aside>`, `<footer>` |
| Encoding | UTF-8, `<meta charset="UTF-8">` |
| Viewport | `<meta name="viewport" content="width=device-width, initial-scale=1.0">` |
| Language | `<html lang="zh-CN">` with bilingual UI (Chinese labels) |

## index.html Template

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{page_title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&family=Noto+Sans+SC:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/design-tokens.css">
<link rel="stylesheet" href="css/base.css">
<link rel="stylesheet" href="css/layout.css">
<link rel="stylesheet" href="css/components.css">
</head>
<body>

<canvas id="particle-canvas" aria-hidden="true"></canvas>

<header class="site-header">
  <div class="page-wrap">
    <div class="header-meta">
      <span class="header-topic">{topic}</span>
      <span class="dot">&middot;</span>
      <span id="paperCount">— papers</span>
      <span class="dot">&middot;</span>
      <time>{last_updated}</time>
    </div>
    <h1 class="site-title">{title}</h1>
    <p class="site-subtitle">{subtitle}</p>
  </div>
</header>

<nav class="tab-nav page-wrap" role="tablist">
  <div class="tab-group">
    <button class="tab-btn is-active" data-tab="matrix" role="tab">矩阵</button>
    <button class="tab-btn" data-tab="cards" role="tab">论文</button>
    <button class="tab-btn" data-tab="graph" role="tab">图谱</button>
  </div>
  <input type="text" class="search-field" placeholder="搜索论文…" aria-label="搜索论文">
</nav>

<main class="page-wrap">

  <!-- Matrix Panel -->
  <section class="tab-panel is-active" id="panel-matrix" role="tabpanel">
    <div class="section">
      <div class="section-hd">
        <h2 class="section-title">Paper &times; Method</h2>
        <div class="matrix-legend">
          <span class="legend-item"><span class="legend-swatch" style="background:var(--bg-surface)"></span> 无关联</span>
          <span class="legend-item"><span class="legend-swatch" style="background:var(--accent-soft)"></span> 提及/对比</span>
          <span class="legend-item"><span class="legend-swatch" style="background:var(--accent)"></span> 使用/提出</span>
        </div>
      </div>
      <div class="matrix-scroll" id="methodMatrix"></div>
    </div>
    <div class="section">
      <div class="section-hd">
        <h2 class="section-title">Paper &times; Dataset</h2>
      </div>
      <div class="matrix-scroll" id="datasetMatrix"></div>
    </div>
  </section>

  <!-- Cards Panel -->
  <section class="tab-panel" id="panel-cards" role="tabpanel">
    <div class="section">
      <div class="section-hd">
        <h2 class="section-title">论文列表</h2>
        <div class="sort-controls">
          <select class="sort-select" id="sortSelect" aria-label="排序">
            <option value="year-desc">年份 (新→旧)</option>
            <option value="year-asc">年份 (旧→新)</option>
          </select>
        </div>
      </div>
      <div class="tag-filters" id="tagFilters"></div>
      <div class="card-grid" id="paperGrid"></div>
      <div class="empty-state" id="emptyState" style="display:none">
        <div class="empty-icon">📭</div>
        <p class="empty-title">没有找到匹配的论文</p>
        <p class="empty-hint">尝试调整筛选条件或搜索关键词</p>
      </div>
      <nav class="pagination" id="pagination" aria-label="论文列表分页"></nav>
    </div>
  </section>

  <!-- Graph Panel -->
  <section class="tab-panel" id="panel-graph" role="tabpanel">
    <div class="section">
      <div class="section-hd">
        <h2 class="section-title">文献图谱</h2>
      </div>
      <div class="graph-legend" id="graphLegend"></div>
      <div class="graph-wrap">
        <svg id="graphSvg" width="100%" height="100%"></svg>
      </div>
      <p class="graph-zoom-hint">🖱 滚轮缩放 · 拖拽背景平移 · 拖拽节点调整位置 · 点击论文查看详情</p>
    </div>
  </section>

</main>

<aside class="detail-panel" id="detailPanel">
  <button class="detail-close" id="detailClose" aria-label="关闭">&times;</button>
  <div class="detail-content" id="detailContent"></div>
</aside>
<div class="detail-overlay" id="detailOverlay"></div>

<footer class="site-footer">
  <p id="footerText">—</p>
</footer>

<div class="matrix-tip" id="matrixTip"></div>

<script src="https://d3js.org/d3.v7.min.js"></script>
<script type="module" src="js/main.js"></script>

</body>
</html>
```

## CSS Architecture

### design-tokens.css — Variables & Theme

```css
:root {
  --bg-root: #0b0f19;
  --bg-surface: #131a2b;
  --bg-card: #182032;
  --bg-hover: #1e2a40;
  --bg-elevated: #1c2840;
  --accent: #4f8fff;
  --accent-soft: #3b6fd4;
  --accent-glow: rgba(79, 143, 255, 0.15);
  --accent-text: #7aafff;
  --success: #34d399;
  --warning: #fbbf24;
  --danger: #f87171;
  --text-primary: #e8edf5;
  --text-secondary: #9aa4b8;
  --text-muted: #5c6880;
  --text-inverse: #0b0f19;
  --border-default: rgba(255, 255, 255, 0.06);
  --border-strong: rgba(255, 255, 255, 0.10);
  --border-accent: rgba(79, 143, 255, 0.25);
  --font-heading: 'JetBrains Mono', ui-monospace, monospace;
  --font-body: 'Inter', 'Noto Sans SC', -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, monospace;
  --sp-1: 4px; --sp-2: 8px; --sp-3: 12px; --sp-4: 16px;
  --sp-5: 24px; --sp-6: 32px; --sp-8: 48px; --sp-10: 64px; --sp-12: 80px;
  --radius-sm: 6px; --radius-md: 10px; --radius-lg: 16px;
  --shadow-card: 0 1px 3px rgba(0,0,0,0.3);
  --shadow-elevated: 0 4px 16px rgba(0,0,0,0.4);
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-fast: 150ms; --dur-normal: 250ms; --dur-slow: 400ms;
  --max-width: 1040px;
}
```

Style variants replace only the accent/background/text color variables. All spacing, typography, and layout tokens are shared.

### base.css — Reset & Typography

CSS reset, focus rings, selection colors, scrollbar styling. See `static/core/design-system.md` for full reference.

### layout.css — Page Structure

Header, sticky nav bar with backdrop blur, tab panels, sections, footer. See `static/core/layout-rules.md` for full reference.

### components.css — All Components

Matrix grid, cards, tags, pagination, graph container, detail panel, tooltips, empty states. See individual fragment files for each component.

## JS Architecture — ES Modules

All JS uses ES module syntax. The dependency graph:

```
main.js
├── state.js         (no deps)
├── data.js          (no deps)
├── utils.js         → state.js
├── particles.js     (no deps)
├── matrix-view.js   → utils.js
├── card-view.js     → state.js, utils.js
├── graph-view.js    (d3 global)
├── detail-panel.js  → utils.js
├── filters.js       → state.js, utils.js, card-view.js
└── interactions.js  → state.js, utils.js, detail-panel.js, card-view.js, graph-view.js
```

**Key rules:**
- `state.js` exports a mutable `state` object shared by all modules
- `d3` is a global (loaded via `<script>` before the module)
- Graph renders lazily — only when its tab is first activated
- All user-supplied text goes through `esc()` before `innerHTML`
- Data is fetched from `data/matrix-data.json`

### main.js Entry Point

```javascript
import { state } from './state.js';
import { loadData } from './data.js';
import { initParticles } from './particles.js';
import { renderAllMatrices } from './matrix-view.js';
import { renderCards } from './card-view.js';
import { renderTagFilters } from './filters.js';
import { initInteractions } from './interactions.js';

async function boot() {
  const data = await loadData();
  if (!data || !data.papers) return;
  state.data = data;
  // Update header/footer stats...
  initParticles();
  renderAllMatrices(data);
  renderTagFilters(data);
  renderCards(data);
  initInteractions(data);
  // Graph renders lazily when its tab is activated
}

document.addEventListener('DOMContentLoaded', boot);
```

### State Module Pattern

```javascript
export const state = {
  data: null,
  currentPage: 1,
  pageSize: 12,
  searchQuery: '',
  tagFilters: new Set(),
  sortOrder: 'year-desc',
  currentTab: 'matrix'
};

export function resetPage() { state.currentPage = 1; }
```

### Graph Lazy Rendering

The graph panel is initially `display: none` (matrix tab is active). Rather than rendering in zero-size space:

1. `main.js` does NOT call any graph render function at boot
2. `switchTab('graph')` calls `activateGraph(data)` inside a `requestAnimationFrame`
3. `activateGraph()` waits two frames (double rAF) for the browser to compute layout
4. Then `doRender()` reads `getBoundingClientRect()` for actual pixel dimensions
5. `ResizeObserver` handles subsequent container size changes
6. D3 zoom is applied for pan (drag background) and scale (scroll wheel, 0.25x–6x)
7. Cluster colors are displayed in the graph legend alongside shape legend

## Data JSON Schema

See the Data Integrity Rules section below. The schema remains the same as v2.1.0.

The `data/matrix-data.json` file must contain:

```json
{
  "meta": { "version": "2.2.0", "title": "...", "style": "...", ... },
  "papers": [ { "id": "P001", "title": "...", "methods": [...], "datasets": [...], "summary": {...}, ... } ],
  "methods": ["..."], "datasets": ["..."],
  "matrices": { "paper_method": {...}, "paper_dataset": {...} },
  "graph": { "nodes": [...], "edges": [...], "clusters": [...] }
}
```

## Data Integrity Rules

### Rule 1: Matrix Columns Must Match Methods/Datasets
`paper_method.cols` must contain EVERY method that any paper actually uses.
Derive columns from paper data, never hardcode.

### Rule 2: Graph Nodes Must Cover All Papers
Every paper in `papers[]` must have a corresponding node in `graph.nodes[]` with `type: "paper"`.

### Rule 3: Cluster Colors Must Be Distinct
No two clusters should share the same color.

### Rule 4: Graph Edges Must Reference Valid Node IDs
Every edge `source` and `target` must exist in `graph.nodes[]`.

## Post-Generation Self-Review

Before delivery, verify:
- [ ] All CSS files load without 404
- [ ] All JS modules import correctly (no console errors)
- [ ] `data/matrix-data.json` is valid JSON and fetchable
- [ ] Matrix renders with correct cell colors
- [ ] Cards render with pagination (12/page)
- [ ] Search + tag filters compose correctly
- [ ] Graph renders when tab is activated (nodes spread, zoom works)
- [ ] Detail panel opens/closes correctly
- [ ] Keyboard navigation works (arrow keys in matrix, Escape closes panel)
- [ ] Responsive at 768px, 1024px, 1440px
- [ ] `prefers-reduced-motion` respected (no particles, no animations)
- [ ] `serve.bat` starts HTTP server correctly
