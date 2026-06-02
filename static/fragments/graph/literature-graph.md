# Literature Graph Component (v2.2)

## Overview

A force-directed graph rendered as **SVG via D3.js v7**. All rendering is done by D3
(SVG elements), not Canvas. The graph supports:

- **Zoom**: scroll wheel (0.25x–6x), drag background to pan
- **Node drag**: reposition individual nodes
- **Click-to-detail**: clicking a paper node opens the detail panel
- **Lazy rendering**: graph only renders when its tab is first activated
- **ResizeObserver**: auto-adjusts viewBox when container size changes
- **Cluster legend**: shows what each color means
- **Shape legend**: circle=paper, square=method, rectangle=dataset

## Dependencies

```html
<!-- D3.js v7 from CDN -->
<script src="https://d3js.org/d3.v7.min.js"></script>
```

D3 is loaded as a global script before the ES module entry point.

## Data Structure

Same as v2.1 schema:

```json
{
  "graph": {
    "nodes": [
      {"id":"P001","type":"paper","label":"<title>","group":"C1","size":10,"year":2025},
      {"id":"M_WavLM","type":"method","label":"WavLM","group":"methods","size":15},
      {"id":"D_ASVspoof","type":"dataset","label":"ASVspoof 2019","group":"datasets","size":12}
    ],
    "edges": [
      {"source":"P001","target":"M_WavLM","weight":1,"type":"uses_method"},
      {"source":"P001","target":"D_ASVspoof","weight":1,"type":"uses_dataset"}
    ],
    "clusters": [
      {"id":"C1","label":"SSL-based Detection","color":"#4f8fff"},
      {"id":"C2","label":"Anti-spoofing Methods","color":"#a855f7"}
    ]
  }
}
```

## Node Types & Shapes

| Type | Shape | Color Source |
|------|-------|-------------|
| `paper` | Circle | `clusters[].color` (by `group`) |
| `method` | Small square (rotated) | `#a855f7` (purple) |
| `dataset` | Small square | `#34d399` (green) |

## HTML Structure

```html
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
```

## Graph Legend

The legend is populated dynamically with two sections:

1. **Cluster colors** (from `graph.clusters[]`): shows paper grouping colors and labels
2. **Shape legend**: circle=论文, square=方法, square=数据集

```javascript
// In graph-view.js doRender():
const legendEl = document.getElementById('graphLegend');
let html = '<span style="...">论文分类:</span>';
for (const c of clusters) {
  html += `<span class="graph-legend-item">
    <span class="graph-legend-dot" style="background:${c.color}"></span>${c.label}
  </span>`;
}
html += '<span>|</span>';
html += [
  { color: 'var(--accent)', label: '论文' },
  { color: '#a855f7', label: '方法' },
  { color: '#34d399', label: '数据集' }
].map(d => `<span class="graph-legend-item">
  <span class="graph-legend-dot" style="background:${d.color}"></span>${d.label}
</span>`).join('');
```

## Lazy Rendering Strategy

The graph panel starts `display: none` (matrix is the default tab). Rendering in zero-size space produces broken layouts. The solution:

```javascript
// graph-view.js
let simulation = null;
let graphData = null;
let hasRendered = false;

export function activateGraph(data) {
  graphData = data || graphData;
  if (!graphData?.graph) return;

  const panel = document.getElementById('panel-graph');
  if (!panel.classList.contains('is-active')) return;

  // Double rAF: wait for browser to compute layout after display:block
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      if (!hasRendered) {
        doRender();
        hasRendered = true;
        setupResizeObserver();
      } else {
        simulation?.alpha(0.3).restart();  // reheat on subsequent visits
      }
    });
  });
}

function getSize() {
  const wrap = document.querySelector('.graph-wrap');
  const r = wrap.getBoundingClientRect();
  return {
    w: Math.round(Math.max(r.width || wrap.clientWidth || 960, 300)),
    h: Math.round(Math.max(r.height || wrap.clientHeight || 600, 250))
  };
}
```

**In interactions.js**, `switchTab('graph')` calls `requestAnimationFrame(() => activateGraph(data))`.

**In main.js**, NO graph rendering is called at boot — it's entirely lazy.

## D3 Force Simulation

```javascript
simulation = d3.forceSimulation(nodes)
  .force('link', d3.forceLink(edges).id(d => d.id).distance(55))
  .force('charge', d3.forceManyBody().strength(-180))
  .force('center', d3.forceCenter(w / 2, h / 2))
  .force('collision', d3.forceCollide().radius(20))
  .force('x', d3.forceX(w / 2).strength(0.015))
  .force('y', d3.forceY(h / 2).strength(0.015))
  .alphaDecay(0.02);  // slower decay → more spread
```

Forces are tuned for ~30 papers + methods + datasets (~55 nodes total):
- Stronger charge (-180) for good spread
- Weak x/y gravitational pull keeps nodes from drifting
- Slow alpha decay gives the simulation time to converge properly

## D3 Zoom

```javascript
const zoom = d3.zoom()
  .scaleExtent([0.25, 6])
  .on('zoom', (ev) => root.attr('transform', ev.transform));

svg.call(zoom);
svg.on('dblclick.zoom', null);  // disable double-click zoom
```

All elements (edges + nodes) are in a single `<g>` root group that receives the zoom transform.

## Node Drag

```javascript
nodeGroup.call(d3.drag()
  .on('start', (e, d) => {
    if (!e.active) simulation.alphaTarget(0.2).restart();
    d.fx = d.x; d.fy = d.y;
  })
  .on('drag', (e, d) => { d.fx = e.x; d.fy = e.y; })
  .on('end', (e, d) => {
    if (!e.active) simulation.alphaTarget(0);
    d.fx = null; d.fy = null;
  })
);
```

## Click → Detail Panel

Graph nodes dispatch a CustomEvent to avoid circular imports:

```javascript
nodeGroup.on('click', (e, d) => {
  if (d.type === 'paper') {
    const paper = graphData.papers.find(p => p.id === d.id);
    if (paper) {
      document.dispatchEvent(new CustomEvent('open-detail', { detail: paper }));
    }
  }
});
```

In `interactions.js`:
```javascript
document.addEventListener('open-detail', (e) => openDetailPanel(e.detail));
```

## ResizeObserver

```javascript
resizeObserver = new ResizeObserver(() => {
  if (!simulation) return;
  const panel = document.getElementById('panel-graph');
  if (!panel?.classList.contains('is-active')) return;
  const { w, h } = getSize();
  d3.select('#graphSvg').attr('viewBox', `0 0 ${w} ${h}`);
  simulation.force('center', d3.forceCenter(w / 2, h / 2));
  simulation.alpha(0.2).restart();
});
resizeObserver.observe(document.querySelector('.graph-wrap'));
```

## CSS

```css
.graph-wrap {
  width: 100%; aspect-ratio: 16 / 9; min-height: 420px;
  background: radial-gradient(ellipse at center, rgba(79,143,255,0.03), transparent 70%), var(--bg-card);
  border: 1px solid var(--border-default); border-radius: var(--radius-md);
  overflow: hidden; cursor: grab;
}
.graph-wrap:active { cursor: grabbing; }
.graph-wrap svg { display: block; width: 100%; height: 100%; }

.graph-legend {
  display: flex; flex-wrap: wrap; align-items: center; gap: var(--sp-3);
  margin-bottom: var(--sp-4); padding: var(--sp-2) var(--sp-3);
  background: var(--bg-surface); border-radius: var(--radius-sm);
  border: 1px solid var(--border-default);
}
.graph-legend-item {
  display: flex; align-items: center; gap: 4px;
  font-family: var(--font-mono); font-size: 0.6875rem; color: var(--text-secondary);
}
.graph-legend-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }

.graph-zoom-hint {
  text-align: center; margin-top: var(--sp-2);
  font-family: var(--font-mono); font-size: 0.6875rem; color: var(--text-muted);
}
```

## Reduced Motion

When `prefers-reduced-motion: reduce`:
- The simulation runs to convergence synchronously (`.tick(300).stop()`)
- No ongoing animation
- Particle canvas is hidden
