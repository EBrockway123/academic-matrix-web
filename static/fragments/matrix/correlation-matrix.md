# Correlation Matrix Component

## Overview

An interactive N-by-N grid where rows and columns represent papers, methods, datasets,
or attack types. Cell values encode correlation strength, co-occurrence, or performance
metrics using a color scale from deep dark to neon cyan.

## Grid Rendering

### Building the Matrix (Prevention Rule from C2)

**Critical:** Matrix columns MUST be the exact union of all methods/datasets actually used by papers.

```javascript
function buildMatrixCols(papers, field) {
  // field = 'methods' or 'datasets'
  const allValues = new Set();
  for (const paper of papers) {
    for (const val of (paper[field] || [])) {
      allValues.add(val);
    }
  }
  return [...allValues].sort();
}

// WRONG: using a hardcoded or pre-defined list of methods
// const cols = ['WavLM', 'BEATs', ...]; // ❌ may miss methods

// CORRECT: derive from actual paper data
const methodCols = buildMatrixCols(papers, 'methods'); // ✅
const datasetCols = buildMatrixCols(papers, 'datasets'); // ✅
```

**Verification:** For each paper, check that its matrix row has at least one non-zero
value for every method/dataset in its array. If a paper has `methods: ["DARTS"]` but
"DARTS" is not in the matrix columns, this is a CRITICAL bug (C2).

### Dynamic Column Count

The grid columns are set dynamically based on the number of column entities:

```javascript
matrixGrid.style.gridTemplateColumns = `repeat(${cols.length}, minmax(40px, 1fr))`;
```

### Cell Color Encoding

Matrix data uses 3-level encoding to distinguish mention from use:

| Value | Meaning | Color | CSS Variable |
|-------|---------|-------|-------------|
| 0 | No relation | Background | `var(--bg-surface)` |
| 1 | Mention/Compare (mentioned in Related Work or compared as baseline) | Dim accent | `var(--accent-primary-dim)` |
| 2 | Use/Propose (used as core method or proposed by the paper) | Full accent | `var(--accent-primary)` |

```javascript
function getCellColor(value) {
  switch (value) {
    case 0: return 'var(--bg-surface)';
    case 1: return 'var(--accent-primary-dim)';  // mention/compare
    case 2: return 'var(--accent-primary)';       // use/propose
    default: return 'var(--bg-surface)';
  }
}
```

**Why 3-level?** A paper that uses WavLM as its core architecture and a paper that
only mentions WavLM in Related Work should not look identical in the matrix. The
3-level encoding captures this distinction. Colors use CSS variables for automatic
theme adaptation.

### Cell HTML

```html
<div class="matrix-cell"
     data-row="{row_id}"
     data-col="{col_id}"
     data-value="{value}"
     style="background-color: {color};"
     tabindex="0"
     role="gridcell"
     aria-label="{row_name} × {col_name}: {value}">
</div>
```

### Cell CSS

```css
.matrix-cell {
  aspect-ratio: 1;
  min-width: 40px;
  min-height: 40px;
  border-radius: 2px;
  cursor: pointer;
  transition: background-color 0.15s ease, box-shadow 0.15s ease;
  position: relative;
}

.matrix-cell:hover,
.matrix-cell:focus {
  box-shadow: inset 0 0 12px rgba(0, 212, 255, 0.25);
  outline: 2px solid var(--accent-cyan);
  outline-offset: -2px;
  z-index: 1;
}

.matrix-cell[data-value="0"] {
  cursor: default;
  opacity: 0.3;
}
```

## Axis Labels

### Row Labels (Left Side)

```html
<div class="matrix-row-label" title="{full_name}">
  {truncated_name}
</div>
```

```css
.matrix-row-label {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--text-secondary);
  text-align: right;
  padding-right: var(--space-2);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 120px;
}
```

### Column Labels (Top, Rotated 45°)

```html
<div class="matrix-col-label" title="{full_name}">
  {truncated_name}
</div>
```

```css
.matrix-col-label {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--text-secondary);
  transform: rotate(-45deg);
  transform-origin: bottom left;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 100px;
  height: 60px;
  vertical-align: bottom;
}
```

## Tooltip

On hover, show a tooltip with detailed information:

```html
<div class="matrix-tooltip" role="tooltip">
  <div class="tooltip-title">{row_name} × {col_name}</div>
  <div class="tooltip-value">Score: {value}</div>
  <div class="tooltip-evidence">{evidence_text}</div>
</div>
```

```css
.matrix-tooltip {
  position: fixed;
  background: var(--bg-surface);
  border: var(--border-card);
  border-radius: var(--radius-md);
  padding: var(--space-3);
  font-size: var(--text-xs);
  color: var(--text-primary);
  pointer-events: none;
  z-index: 1000;
  max-width: 280px;
  box-shadow: var(--glow-cyan);
  opacity: 0;
  transition: opacity 0.2s ease;
}

.matrix-tooltip.visible {
  opacity: 1;
}
```

### Tooltip Positioning

Position the tooltip near the cursor, avoiding viewport overflow:

```javascript
function positionTooltip(tooltip, event) {
  const rect = tooltip.getBoundingClientRect();
  const padding = 12;

  let x = event.clientX + padding;
  let y = event.clientY + padding;

  // Prevent overflow right
  if (x + rect.width > window.innerWidth) {
    x = event.clientX - rect.width - padding;
  }

  // Prevent overflow bottom
  if (y + rect.height > window.innerHeight) {
    y = event.clientY - rect.height - padding;
  }

  tooltip.style.left = `${x}px`;
  tooltip.style.top = `${y}px`;
}
```

## Legend Bar

A horizontal gradient bar showing the color scale with min/max labels:

```html
<div class="matrix-legend">
  <span class="legend-label">0 (无关联)</span>
  <div class="legend-bar legend-3level"></div>
  <span class="legend-label">2 (使用/提出)</span>
</div>
<div class="legend-legend-items">
  <span class="legend-item"><span class="legend-dot" style="background: var(--bg-surface)"></span> 无关联</span>
  <span class="legend-item"><span class="legend-dot" style="background: var(--accent-primary-dim)"></span> 提及/对比</span>
  <span class="legend-item"><span class="legend-dot" style="background: var(--accent-primary)"></span> 使用/提出</span>
</div>
```

```css
.matrix-legend {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin-bottom: var(--space-4);
}

.legend-bar {
  width: 200px;
  height: 12px;
  border-radius: var(--radius-sm);
  background: linear-gradient(to right, var(--bg-surface), var(--accent-primary-dim), var(--accent-primary));
}

.legend-label {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--text-muted);
}
```

## Click → Detail Panel

When a cell is clicked, expand a detail panel showing all papers that establish
this correlation:

```html
<div class="detail-panel" id="detail-panel">
  <div class="panel-header">
    <h3>{row_name} × {col_name}</h3>
    <button class="panel-close" aria-label="Close">&times;</button>
  </div>
  <div class="panel-body">
    <div class="panel-score">Correlation: {value}</div>
    <div class="panel-papers">
      <!-- List of papers with this correlation -->
    </div>
  </div>
</div>
<div class="panel-overlay" id="panel-overlay"></div>
```

```css
.detail-panel {
  position: fixed;
  top: 0;
  right: 0;
  width: 380px;
  height: 100vh;
  background: var(--bg-surface);
  border-left: var(--border-card);
  z-index: 2000;
  transform: translateX(100%);
  transition: transform 0.25s ease-out;
  overflow-y: auto;
  padding: var(--space-6);
}

.detail-panel.open {
  transform: translateX(0);
}

.panel-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 1999;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.15s ease;
}

.panel-overlay.visible {
  opacity: 1;
  pointer-events: auto;
}
```

## Keyboard Navigation

| Key | Action |
|-----|--------|
| Arrow keys | Move focus between cells |
| Enter / Space | Select cell (open detail panel) |
| Escape | Close detail panel |
| Tab | Move to next interactive element |

```javascript
matrixGrid.addEventListener('keydown', (e) => {
  const cell = e.target.closest('.matrix-cell');
  if (!cell) return;

  const row = parseInt(cell.dataset.row);
  const col = parseInt(cell.dataset.col);

  let nextCell;
  switch (e.key) {
    case 'ArrowUp':    nextCell = getCell(row - 1, col); break;
    case 'ArrowDown':  nextCell = getCell(row + 1, col); break;
    case 'ArrowLeft':  nextCell = getCell(row, col - 1); break;
    case 'ArrowRight': nextCell = getCell(row, col + 1); break;
    case 'Enter':
    case ' ':
      e.preventDefault();
      openDetailPanel(cell);
      return;
    case 'Escape':
      closeDetailPanel();
      return;
  }

  if (nextCell) {
    e.preventDefault();
    nextCell.focus();
  }
});
```
