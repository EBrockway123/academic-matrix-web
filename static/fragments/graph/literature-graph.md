# Literature Graph Component

## Overview

A force-directed graph visualization showing paper relationships, method connections,
dataset usage, and topic clustering. Uses D3.js (CDN) for force simulation layout,
rendered on a Canvas element for performance.

### Dependencies

```html
<!-- D3.js for force simulation only (not for DOM manipulation) -->
<script src="https://d3js.org/d3.v7.min.js"></script>
```

D3.js is used exclusively for the force-directed layout algorithm (`d3-force`).
All rendering is done on Canvas. All DOM manipulation is vanilla JS.

## Data Structure

```json
{
  "graph": {
    "nodes": [
      {"id":"P001","type":"paper","label":"<title>","group":"T1","size":10,"year":2024},
      {"id":"M_WavLM","type":"method","label":"WavLM","group":"methods","size":15},
      {"id":"D_ASVspoof","type":"dataset","label":"ASVspoof 2019","group":"datasets","size":12}
    ],
    "edges": [
      {"source":"P001","target":"M_WavLM","weight":1,"type":"uses_method"},
      {"source":"P001","target":"D_ASVspoof","weight":1,"type":"uses_dataset"},
      {"source":"P001","target":"P005","weight":0.5,"type":"similarity"}
    ],
    "clusters": [
      {"id":"T1","label":"<topic 1>","color":"#E6397C"},
      {"id":"T2","label":"<topic 2>","color":"#00F0FF"}
    ]
  }
}
```

## Node Types

| Type | Shape | Size Formula | Color |
|------|-------|-------------|-------|
| `paper` | Circle | `6 + connections × 2` (min 6, max 20) | Cluster color |
| `method` | Diamond | `8 + usage_count × 1.5` (min 8, max 22) | Style `--accent-secondary` |
| `dataset` | Square | `8 + usage_count × 1.5` (min 8, max 22) | Style `--accent-primary-dim` |

## Edge Types

| Type | Style | Weight | Display |
|------|-------|--------|---------|
| `uses_method` | Solid line | 1 | Always |
| `uses_dataset` | Solid line | 1 | Always |
| `similarity` | Dashed line | Jaccard (0-1) | Only if weight > 0.2 |

### Semantic Relation Types (v2.2+)

Paper-to-paper edges can include a `relation` field for richer semantic information:

| Relation | Meaning | Example |
|----------|---------|---------|
| `extends` | B extends/improves A's method | "We improve upon X by adding..." |
| `competes` | A and B solve same problem differently | "Unlike X, we propose..." |
| `uses` | B uses A's method as component | "We adopt X's architecture for..." |
| `related` | General topical similarity | Default for Jaccard similarity edges |

```json
{
  "source": "P001",
  "target": "P005",
  "weight": 0.6,
  "type": "similarity",
  "relation": "extends"
}
```

**Extraction:** The `relation` field is extracted by reader-engine from paper text:
- "We improve upon [A]..." → `extends`
- "Unlike [A], we propose..." → `competes`
- "We adopt [A]'s method..." → `uses`
- Default: `related` (or omit field)

## HTML Structure

```html
<section class="graph-section">
  <div class="graph-controls">
    <div class="cluster-filters">
      <!-- Checkbox per cluster -->
      <label class="cluster-filter">
        <input type="checkbox" checked data-cluster="T1">
        <span class="cluster-dot" style="background: #E6397C"></span>
        <span>语音伪造检测</span>
      </label>
      <!-- ... more clusters ... -->
    </div>
    <div class="graph-legend">
      <span class="legend-item"><span class="legend-circle"></span> 论文</span>
      <span class="legend-item"><span class="legend-diamond"></span> 方法</span>
      <span class="legend-item"><span class="legend-square"></span> 数据集</span>
    </div>
  </div>
  <div class="graph-canvas-container">
    <canvas id="literature-graph" role="img" aria-label="文献关系图谱"></canvas>
  </div>
</section>
```

## CSS

```css
.graph-section {
  margin-bottom: var(--space-8);
}

.graph-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-4);
  flex-wrap: wrap;
  gap: var(--space-2);
}

.cluster-filters {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
}

.cluster-filter {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-xs);
  color: var(--text-secondary);
  cursor: pointer;
}

.cluster-filter input[type="checkbox"] {
  accent-color: var(--accent-primary);
}

.cluster-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  display: inline-block;
}

.graph-legend {
  display: flex;
  gap: var(--space-4);
}

.legend-item {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-xs);
  color: var(--text-muted);
}

.legend-circle {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  border: 1px solid var(--text-muted);
}

.legend-diamond {
  width: 10px;
  height: 10px;
  transform: rotate(45deg);
  border: 1px solid var(--text-muted);
}

.legend-square {
  width: 10px;
  height: 10px;
  border: 1px solid var(--text-muted);
}

.graph-canvas-container {
  width: 100%;
  aspect-ratio: 16 / 9;
  background: var(--glass-bg);
  backdrop-filter: var(--glass-blur);
  -webkit-backdrop-filter: var(--glass-blur);
  border: var(--glass-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--glass-shadow);
  position: relative;
  overflow: hidden;
}

@media (max-width: 767px) {
  .graph-canvas-container {
    aspect-ratio: 4 / 3;
  }
}

#literature-graph {
  width: 100%;
  height: 100%;
  cursor: grab;
}

#literature-graph:active {
  cursor: grabbing;
}

.graph-tooltip {
  position: fixed;
  background: var(--glass-bg-elevated);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: var(--glass-border);
  border-radius: var(--radius-md);
  padding: var(--space-2) var(--space-3);
  font-size: var(--text-xs);
  color: var(--text-primary);
  max-width: 280px;
  pointer-events: none;
  z-index: 100;
  box-shadow: var(--glass-shadow);
  opacity: 0;
  transition: opacity 0.15s ease;
}

.graph-tooltip.visible {
  opacity: 1;
}
```

## Force-Directed Layout (D3.js)

Use D3.js `d3-force` for the force simulation. This provides optimized Barnes-Hut
quadtree automatically — no need for manual O(n²) or Barnes-Hut implementation.

### D3.js Force Simulation

```javascript
function initGraph(graphData, canvas) {
  const nodes = graphData.nodes.map(n => ({ ...n }));
  const links = graphData.edges.map(e => ({ ...e }));

  const simulation = d3.forceSimulation(nodes)
    .force('charge', d3.forceManyBody().strength(-300))  // repulsion
    .force('link', d3.forceLink(links).id(d => d.id).distance(100))  // attraction
    .force('center', d3.forceCenter(canvas.width / 2, canvas.height / 2))  // gravity
    .force('cluster', forceCluster(graphData.clusters))  // cluster cohesion
    .alphaDecay(0.02)  // convergence speed
    .velocityDecay(0.4);  // damping

  // Run to convergence
  simulation.tick(300);
  simulation.stop();

  return { nodes, links, simulation };
}

// Custom cluster force
function forceCluster(clusters) {
  let nodes;
  const strength = 0.005;

  function force(alpha) {
    const centroids = {};
    for (const cluster of clusters) {
      const members = nodes.filter(n => n.group === cluster.id);
      if (members.length > 0) {
        centroids[cluster.id] = {
          x: members.reduce((s, n) => s + n.x, 0) / members.length,
          y: members.reduce((s, n) => s + n.y, 0) / members.length
        };
      }
    }
    for (const node of nodes) {
      const centroid = centroids[node.group];
      if (centroid) {
        node.vx += (centroid.x - node.x) * strength * alpha;
        node.vy += (centroid.y - node.y) * strength * alpha;
      }
    }
  }

  force.initialize = function(_nodes) { nodes = _nodes; };
  return force;
}
```

### Initialization (Legacy — for reference only)

```javascript
function initGraph(graphData, canvas) {
  const nodes = graphData.nodes.map((n, i) => ({
    ...n,
    x: canvas.width / 2 + Math.cos(2 * Math.PI * i / graphData.nodes.length) * 200,
    y: canvas.height / 2 + Math.sin(2 * Math.PI * i / graphData.nodes.length) * 200,
    vx: 0,
    vy: 0
  }));

  const edges = graphData.edges.map(e => ({
    ...e,
    sourceNode: nodes.find(n => n.id === e.source),
    targetNode: nodes.find(n => n.id === e.target)
  }));

  return { nodes, edges };
}
```

### Forces (per tick)

```javascript
const K_REPULSION = 5000;   // Repulsion constant
const K_ATTRACTION = 0.01;  // Attraction constant
const K_GRAVITY = 0.02;     // Center gravity
const K_CLUSTER = 0.005;    // Cluster cohesion
const DAMPING = 0.9;        // Velocity damping
const MIN_DIST = 30;        // Minimum distance (avoid singularity)

function applyForces(nodes, edges, clusters, canvasW, canvasH) {
  const cx = canvasW / 2, cy = canvasH / 2;

  // 1. Repulsion (all pairs)
  for (let i = 0; i < nodes.length; i++) {
    for (let j = i + 1; j < nodes.length; j++) {
      const dx = nodes[i].x - nodes[j].x;
      const dy = nodes[i].y - nodes[j].y;
      const dist = Math.max(Math.sqrt(dx * dx + dy * dy), MIN_DIST);
      const force = K_REPULSION / (dist * dist);
      const fx = (dx / dist) * force;
      const fy = (dy / dist) * force;
      nodes[i].vx += fx; nodes[i].vy += fy;
      nodes[j].vx -= fx; nodes[j].vy -= fy;
    }
  }

  // 2. Attraction (connected pairs)
  for (const edge of edges) {
    const s = edge.sourceNode, t = edge.targetNode;
    const dx = t.x - s.x, dy = t.y - s.y;
    const dist = Math.sqrt(dx * dx + dy * dy);
    const restLen = 100 / Math.max(edge.weight, 0.1);
    const force = K_ATTRACTION * (dist - restLen);
    const fx = (dx / dist) * force;
    const fy = (dy / dist) * force;
    s.vx += fx; s.vy += fy;
    t.vx -= fx; t.vy -= fy;
  }

  // 3. Center gravity
  for (const node of nodes) {
    node.vx += (cx - node.x) * K_GRAVITY;
    node.vy += (cy - node.y) * K_GRAVITY;
  }

  // 4. Cluster cohesion
  const clusterCentroids = {};
  for (const cluster of clusters) {
    const members = nodes.filter(n => n.group === cluster.id);
    if (members.length > 0) {
      clusterCentroids[cluster.id] = {
        x: members.reduce((s, n) => s + n.x, 0) / members.length,
        y: members.reduce((s, n) => s + n.y, 0) / members.length
      };
    }
  }
  for (const node of nodes) {
    const centroid = clusterCentroids[node.group];
    if (centroid) {
      node.vx += (centroid.x - node.x) * K_CLUSTER;
      node.vy += (centroid.y - node.y) * K_CLUSTER;
    }
  }

  // 5. Integrate + Damping
  for (const node of nodes) {
    if (node.fx !== undefined) { node.x = node.fx; node.vx = 0; }
    else { node.vx *= DAMPING; node.x += node.vx; }
    if (node.fy !== undefined) { node.y = node.fy; node.vy = 0; }
    else { node.vy *= DAMPING; node.y += node.vy; }
    // Keep within bounds
    node.x = Math.max(20, Math.min(canvasW - 20, node.x));
    node.y = Math.max(20, Math.min(canvasH - 20, node.y));
  }
}
```

### Convergence

Run for 200-300 ticks or until total kinetic energy < threshold:

```javascript
function kineticEnergy(nodes) {
  return nodes.reduce((sum, n) => sum + n.vx * n.vx + n.vy * n.vy, 0);
}

// In animation loop:
for (let tick = 0; tick < 300; tick++) {
  applyForces(nodes, edges, clusters, canvasW, canvasH);
  if (kineticEnergy(nodes) < 0.5) break;
}
```

## Rendering

```javascript
function drawGraph(ctx, nodes, edges, clusters, transform) {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.save();
  ctx.translate(transform.x, transform.y);
  ctx.scale(transform.scale, transform.scale);

  // Draw edges
  for (const edge of edges) {
    const s = edge.sourceNode, t = edge.targetNode;
    if (!s.visible || !t.visible) continue;
    ctx.beginPath();
    ctx.moveTo(s.x, s.y);
    ctx.lineTo(t.x, t.y);
    // Use CSS variables for edge colors (theme-aware)
    const edgeDefault = style.getPropertyValue('--text-muted').trim() || 'rgba(255,255,255,0.15)';
    ctx.strokeStyle = edge.type === 'similarity'
      ? `rgba(255,255,255,${0.1 + edge.weight * 0.3})`
      : edgeDefault;
    ctx.lineWidth = edge.type === 'similarity' ? 1 : 1.5;
    if (edge.type === 'similarity') ctx.setLineDash([4, 4]);
    else ctx.setLineDash([]);
    ctx.stroke();
  }

  // Draw nodes
  for (const node of nodes) {
    if (!node.visible) continue;
    const r = node.size / 2;
    ctx.beginPath();

    if (node.type === 'paper') {
      ctx.arc(node.x, node.y, r, 0, Math.PI * 2);
    } else if (node.type === 'method') {
      // Diamond
      ctx.moveTo(node.x, node.y - r);
      ctx.lineTo(node.x + r, node.y);
      ctx.lineTo(node.x, node.y + r);
      ctx.lineTo(node.x - r, node.y);
      ctx.closePath();
    } else {
      // Square
      ctx.rect(node.x - r, node.y - r, r * 2, r * 2);
    }

    // Read colors from CSS variables for theme-aware rendering
    const style = getComputedStyle(document.documentElement);
    const cluster = clusters.find(c => c.id === node.group);
    ctx.fillStyle = cluster ? cluster.color : style.getPropertyValue('--text-muted').trim();
    ctx.fill();
    ctx.strokeStyle = style.getPropertyValue('--glass-border').trim() || 'rgba(255,255,255,0.3)';
    ctx.lineWidth = 1;
    ctx.stroke();
  }

  // Draw labels (only for large nodes)
  // Read font from CSS variable for consistency
  const labelFont = style.getPropertyValue('--font-body').trim() || 'Inter, sans-serif';
  ctx.font = `10px ${labelFont}`;
  ctx.textAlign = 'center';
  const renderedLabels = [];
  for (const node of nodes) {
    if (!node.visible || node.size < 10) continue;
    const label = node.label.length > 20 ? node.label.slice(0, 18) + '...' : node.label;
    const tx = node.x, ty = node.y + node.size / 2 + 12;
    // Collision check
    const bbox = { x: tx - 40, y: ty - 6, w: 80, h: 12 };
    if (renderedLabels.some(r => rectsOverlap(bbox, r))) continue;
    renderedLabels.push(bbox);
    ctx.fillStyle = 'rgba(255,255,255,0.7)';
    ctx.fillText(label, tx, ty);
  }

  ctx.restore();
}
```

## Interactions

### Hover

```javascript
canvas.addEventListener('mousemove', (e) => {
  const { x, y } = screenToGraph(e.clientX, e.clientY, transform);
  const hovered = nodes.find(n => {
    const dx = n.x - x, dy = n.y - y;
    return Math.sqrt(dx * dx + dy * dy) < n.size / 2 + 3;
  });

  if (hovered) {
    canvas.style.cursor = 'pointer';
    showTooltip(e.clientX, e.clientY, hovered);
    highlightNode(hovered);
  } else {
    canvas.style.cursor = 'grab';
    hideTooltip();
    clearHighlight();
  }
});
```

### Click → Detail

```javascript
canvas.addEventListener('click', (e) => {
  const { x, y } = screenToGraph(e.clientX, e.clientY, transform);
  const clicked = nodes.find(n => {
    const dx = n.x - x, dy = n.y - y;
    return Math.sqrt(dx * dx + dy * dy) < n.size / 2 + 3;
  });

  if (clicked) {
    openDetailPanel(clicked);
  }
});
```

### Drag

```javascript
let dragging = null;

canvas.addEventListener('mousedown', (e) => {
  const { x, y } = screenToGraph(e.clientX, e.clientY, transform);
  dragging = nodes.find(n => {
    const dx = n.x - x, dy = n.y - y;
    return Math.sqrt(dx * dx + dy * dy) < n.size / 2 + 5;
  });
  if (dragging) {
    dragging.fx = dragging.x;
    dragging.fy = dragging.y;
  }
});

canvas.addEventListener('mousemove', (e) => {
  if (dragging) {
    const { x, y } = screenToGraph(e.clientX, e.clientY, transform);
    dragging.fx = x;
    dragging.fy = y;
  }
});

canvas.addEventListener('mouseup', () => {
  if (dragging) {
    delete dragging.fx;
    delete dragging.fy;
    dragging = null;
  }
});
```

### Zoom / Pan

```javascript
let transform = { x: 0, y: 0, scale: 1 };

canvas.addEventListener('wheel', (e) => {
  e.preventDefault();
  const delta = e.deltaY > 0 ? 0.9 : 1.1;
  transform.scale = Math.max(0.3, Math.min(3, transform.scale * delta));
});

// Middle-click drag for pan
let panning = false, panStart = { x: 0, y: 0 };
canvas.addEventListener('mousedown', (e) => {
  if (e.button === 1) { panning = true; panStart = { x: e.clientX, y: e.clientY }; }
});
canvas.addEventListener('mousemove', (e) => {
  if (panning) {
    transform.x += e.clientX - panStart.x;
    transform.y += e.clientY - panStart.y;
    panStart = { x: e.clientX, y: e.clientY };
  }
});
canvas.addEventListener('mouseup', (e) => { if (e.button === 1) panning = false; });
```

## Cluster Filter

```javascript
document.querySelectorAll('.cluster-filter input').forEach(cb => {
  cb.addEventListener('change', () => {
    const visibleClusters = new Set(
      Array.from(document.querySelectorAll('.cluster-filter input:checked'))
        .map(el => el.dataset.cluster)
    );
    nodes.forEach(n => {
      n.visible = visibleClusters.has(n.group);
    });
  });
});
```

## Reduced Motion

When `prefers-reduced-motion: reduce`:
- Skip animation loop
- Run layout to convergence synchronously
- Render once (static)
- No drag/zoom transitions
