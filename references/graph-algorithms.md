# Graph Layout Algorithm Reference

## Force-Directed Layout Overview

The literature graph uses a force-directed layout algorithm with four forces:

1. **Repulsion (Coulomb)** — all node pairs repel each other
2. **Attraction (Hooke)** — connected nodes attract
3. **Center gravity** — all nodes pulled toward canvas center
4. **Cluster cohesion** — nodes in same cluster pulled toward cluster centroid

## Force Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `K_REPULSION` | 5000 | Repulsion strength between all node pairs |
| `K_ATTRACTION` | 0.01 | Attraction strength for connected pairs |
| `K_GRAVITY` | 0.02 | Pull toward canvas center |
| `K_CLUSTER` | 0.005 | Pull toward cluster centroid |
| `DAMPING` | 0.9 | Velocity damping per tick |
| `MIN_DIST` | 30 | Minimum distance (avoid singularity) |

## Tuning Guide

**Graph too spread out:** Increase `K_REPULSION` or decrease `K_GRAVITY`
**Graph too compact:** Decrease `K_REPULSION` or increase `K_GRAVITY`
**Clusters not visible:** Increase `K_CLUSTER`
**Slow convergence:** Increase `DAMPING` (e.g., 0.95)
**Oscillation:** Decrease `DAMPING` (e.g., 0.85)

## Performance

- Brute force: O(n²) per tick — fine for < 150 nodes
- For 150+ nodes: use Barnes-Hut quadtree (O(n log n))
- Typical convergence: 200-300 ticks
- Total time: < 100ms for 100 nodes on modern hardware

## Barnes-Hut Quadtree Algorithm

For graphs with 150+ nodes, the brute-force O(n²) repulsion calculation becomes a
bottleneck. The Barnes-Hut algorithm approximates it in O(n log n) by grouping
distant nodes into a single "center of mass".

### When to Use

```javascript
const USE_BARNES_HUT_THRESHOLD = 150; // nodes

function applyForces(nodes, edges, clusters, canvasW, canvasH) {
  if (nodes.length > USE_BARNES_HUT_THRESHOLD) {
    applyForcesBarnesHut(nodes, edges, clusters, canvasW, canvasH);
  } else {
    applyForcesBruteForce(nodes, edges, clusters, canvasW, canvasH);
  }
}
```

### Quadtree Construction

```javascript
class QuadTree {
  constructor(x, y, width, height, capacity = 4) {
    this.boundary = { x, y, width, height };
    this.capacity = capacity;
    this.nodes = [];
    this.divided = false;
    this.centerOfMass = { x: 0, y: 0, mass: 0 };
  }

  insert(node) {
    if (!this.contains(node)) return false;

    this.centerOfMass.x = (this.centerOfMass.x * this.centerOfMass.mass + node.x) / (this.centerOfMass.mass + 1);
    this.centerOfMass.y = (this.centerOfMass.y * this.centerOfMass.mass + node.y) / (this.centerOfMass.mass + 1);
    this.centerOfMass.mass += 1;

    if (!this.divided && this.nodes.length < this.capacity) {
      this.nodes.push(node);
      return true;
    }

    if (!this.divided) this.subdivide();

    return this.ne.insert(node) || this.nw.insert(node) ||
           this.se.insert(node) || this.sw.insert(node);
  }

  contains(node) {
    const b = this.boundary;
    return node.x >= b.x && node.x < b.x + b.width &&
           node.y >= b.y && node.y < b.y + b.height;
  }

  subdivide() {
    const { x, y, width, height } = this.boundary;
    const hw = width / 2, hh = height / 2;
    this.ne = new QuadTree(x + hw, y, hw, hh, this.capacity);
    this.nw = new QuadTree(x, y, hw, hh, this.capacity);
    this.se = new QuadTree(x + hw, y + hh, hw, hh, this.capacity);
    this.sw = new QuadTree(x, y + hh, hw, hh, this.capacity);
    this.divided = true;
    // Re-insert existing nodes
    for (const n of this.nodes) {
      this.ne.insert(n) || this.nw.insert(n) || this.se.insert(n) || this.sw.insert(n);
    }
    this.nodes = [];
  }

  // Approximate repulsion force on a node
  applyForce(node, theta = 0.5) {
    if (this.centerOfMass.mass === 0) return;

    const dx = node.x - this.centerOfMass.x;
    const dy = node.y - this.centerOfMass.y;
    const dist = Math.max(Math.sqrt(dx * dx + dy * dy), MIN_DIST);

    const size = this.boundary.width;
    // If cell is far enough (size/dist < theta), treat as single body
    if (size / dist < theta || !this.divided) {
      const force = K_REPULSION * this.centerOfMass.mass / (dist * dist);
      node.vx += (dx / dist) * force;
      node.vy += (dy / dist) * force;
      return;
    }

    // Otherwise recurse into children
    if (this.ne) this.ne.applyForce(node, theta);
    if (this.nw) this.nw.applyForce(node, theta);
    if (this.se) this.se.applyForce(node, theta);
    if (this.sw) this.sw.applyForce(node, theta);
  }
}
```

### Barnes-Hut Force Application

```javascript
function applyForcesBarnesHut(nodes, edges, clusters, canvasW, canvasH) {
  const cx = canvasW / 2, cy = canvasH / 2;

  // 1. Build quadtree
  const qt = new QuadTree(0, 0, canvasW, canvasH);
  for (const node of nodes) qt.insert(node);

  // 2. Repulsion via Barnes-Hut (O(n log n))
  for (const node of nodes) {
    qt.applyForce(node, 0.5); // theta = 0.5 (balance accuracy/speed)
  }

  // 3. Attraction (unchanged — O(e))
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

  // 4. Center gravity (unchanged — O(n))
  for (const node of nodes) {
    node.vx += (cx - node.x) * K_GRAVITY;
    node.vy += (cy - node.y) * K_GRAVITY;
  }

  // 5. Cluster cohesion (unchanged — O(n))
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

  // 6. Integrate + Damping
  for (const node of nodes) {
    if (node.fx !== undefined) { node.x = node.fx; node.vx = 0; }
    else { node.vx *= DAMPING; node.x += node.vx; }
    if (node.fy !== undefined) { node.y = node.fy; node.vy = 0; }
    else { node.vy *= DAMPING; node.y += node.vy; }
    node.x = Math.max(20, Math.min(canvasW - 20, node.x));
    node.y = Math.max(20, Math.min(canvasH - 20, node.y));
  }
}
```

### Web Worker Migration (Future)

For very large graphs (500+ nodes), the force calculation can be moved to a Web Worker
to avoid blocking the main thread:

```javascript
// Main thread
const worker = new Worker('graph-worker.js');
worker.postMessage({ nodes, edges, clusters, canvasW, canvasH });
worker.onmessage = (e) => {
  const updatedNodes = e.data;
  drawGraph(ctx, updatedNodes, edges, clusters, transform);
};
```

The worker would run the force simulation to convergence and post back the final positions.

## Node Sizing

| Type | Formula | Min | Max |
|------|---------|-----|-----|
| Paper | `6 + connections × 2` | 6 | 20 |
| Method | `8 + usage_count × 1.5` | 8 | 22 |
| Dataset | `8 + usage_count × 1.5` | 8 | 22 |

## Edge Display

| Type | Line Style | Width | Opacity |
|------|-----------|-------|---------|
| uses_method | Solid | 1.5px | 0.15 |
| uses_dataset | Solid | 1.5px | 0.15 |
| similarity | Dashed | 1px | 0.1 + weight × 0.3 |

Only similarity edges with weight > 0.2 are displayed (to reduce clutter).

## Label Collision Avoidance

Simple bounding-box collision check:
1. Render labels in order of node size (largest first)
2. For each label, compute bounding box
3. Skip label if bounding box overlaps any already-rendered label
4. Alternative: show labels only on hover for dense graphs

## Zoom/Pan Transform

```javascript
transform = { x: 0, y: 0, scale: 1 }

// Screen to graph coordinates:
function screenToGraph(sx, sy) {
  return {
    x: (sx - transform.x) / transform.scale,
    y: (sy - transform.y) / transform.scale
  };
}

// Graph to screen coordinates:
function graphToScreen(gx, gy) {
  return {
    x: gx * transform.scale + transform.x,
    y: gy * transform.scale + transform.y
  };
}
```

Scale range: 0.3 to 3.0 (clamped).
