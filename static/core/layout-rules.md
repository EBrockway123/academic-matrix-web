# Layout Rules

Design philosophy: **content-first, typography-driven, clean dark UI.**

## Page Container

```css
.page-wrap {
  max-width: var(--max-width);   /* 1040px */
  margin: 0 auto;
  padding: 0 var(--sp-5);        /* 24px side padding */
}
```

## 1. Header

Minimal header with metadata line, title, and subtitle.

```css
.site-header {
  padding: var(--sp-8) 0 var(--sp-5) 0;
  border-bottom: 1px solid var(--border-default);
}
.header-meta {
  display: flex; align-items: center; gap: var(--sp-2);
  font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-muted);
}
.site-title {
  font-family: var(--font-heading); font-size: 1.875rem; font-weight: 700;
  letter-spacing: -0.02em;
}
.site-subtitle {
  font-size: 1rem; color: var(--text-secondary); max-width: 640px;
}
```

## 2. Tab Navigation (Sticky)

```css
.tab-nav {
  position: sticky; top: 0; z-index: 100;
  display: flex; align-items: center; justify-content: space-between;
  padding: var(--sp-2) 0;
  background: rgba(11, 15, 25, 0.82);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border-default);
  max-width: var(--max-width); margin: 0 auto var(--sp-5);
}
.tab-btn {
  font-family: var(--font-mono); font-size: 0.8125rem; font-weight: 500;
  padding: var(--sp-2) var(--sp-4); border: none; border-radius: var(--radius-sm);
  color: var(--text-muted); background: none; cursor: pointer;
}
.tab-btn.is-active {
  color: var(--text-primary); background: var(--bg-surface);
}
.search-field {
  font-family: var(--font-mono); font-size: 0.8125rem;
  padding: var(--sp-2) var(--sp-3);
  background: var(--bg-surface); border: 1px solid var(--border-default);
  border-radius: var(--radius-sm); color: var(--text-primary); width: 200px;
}
.search-field:focus { border-color: var(--border-accent); }
```

## 3. Tab Panels

```css
.tab-panel { display: none; }
.tab-panel.is-active { display: block; }
```

## 4. Section Headers

```css
.section { margin-bottom: var(--sp-8); }
.section-hd {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: var(--sp-4); flex-wrap: wrap; gap: var(--sp-3);
}
.section-title { font-size: 1.25rem; font-weight: 600; }
```

## 5. Card Grid

```css
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: var(--sp-4);
}
.paper-card {
  background: var(--bg-card); border: 1px solid var(--border-default);
  border-radius: var(--radius-md); padding: var(--sp-5);
  display: flex; flex-direction: column; gap: var(--sp-3);
  cursor: pointer;
  transition: border-color var(--dur-fast), box-shadow var(--dur-fast), transform var(--dur-fast);
  animation: card-in 0.35s ease-out both;
}
.paper-card:hover {
  border-color: var(--border-accent);
  box-shadow: var(--shadow-card), 0 0 0 1px var(--border-accent);
  transform: translateY(-2px);
}
@keyframes card-in {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}
```

Cards feature: year badge, venue, title (2-line clamp), authors (1-line), abstract (3-line clamp), method/dataset tags, expandable summary.

## 6. Matrix

```css
.matrix-scroll { width: 100%; overflow-x: auto; overflow-y: hidden; }
.matrix-grid { display: grid; gap: 2px; min-width: fit-content; }
.matrix-cell {
  aspect-ratio: 1; min-width: 32px; min-height: 32px; border-radius: 4px;
  cursor: pointer; transition: transform 0.1s ease, box-shadow 0.15s ease;
}
.matrix-cell:hover {
  transform: scale(1.15); z-index: 2;
  box-shadow: 0 0 0 3px var(--accent), 0 0 16px var(--accent-glow);
}
.matrix-cell[data-value="0"] { cursor: default; opacity: 0.25; }
.matrix-cell[data-value="0"]:hover { transform: none; box-shadow: none; }
```

## 7. Graph Container

```css
.graph-wrap {
  width: 100%; aspect-ratio: 16 / 9; min-height: 420px;
  background: radial-gradient(ellipse at center, rgba(79,143,255,0.03), transparent 70%), var(--bg-card);
  border: 1px solid var(--border-default); border-radius: var(--radius-md);
  overflow: hidden; cursor: grab;
}
.graph-wrap:active { cursor: grabbing; }
.graph-wrap svg { display: block; width: 100%; height: 100%; }
```

Graph legend shows cluster colors AND node type shapes. Zoom hint text below the graph.

## 8. Detail Panel (Slide-out)

```css
.detail-panel {
  position: fixed; top: 0; right: 0;
  width: min(440px, 100vw); height: 100vh;
  background: var(--bg-card); border-left: 1px solid var(--border-default);
  z-index: 3000; transform: translateX(100%);
  transition: transform var(--dur-slow) var(--ease-out);
  overflow-y: auto; padding: var(--sp-6); box-shadow: var(--shadow-elevated);
}
.detail-panel.is-open { transform: translateX(0); }
.detail-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,0.5);
  backdrop-filter: blur(2px); z-index: 2999;
  opacity: 0; pointer-events: none; transition: opacity var(--dur-normal);
}
.detail-overlay.is-visible { opacity: 1; pointer-events: auto; }
```

## 9. Pagination

```css
.pagination {
  display: flex; justify-content: center; align-items: center;
  gap: 4px; margin-top: var(--sp-8); flex-wrap: wrap;
}
.page-btn {
  min-width: 34px; height: 34px; display: flex; align-items: center; justify-content: center;
  font-family: var(--font-mono); font-size: 0.8125rem;
  color: var(--text-secondary); background: var(--bg-surface);
  border: 1px solid var(--border-default); border-radius: var(--radius-sm); cursor: pointer;
}
.page-btn.is-active {
  background: var(--accent); border-color: var(--accent); color: var(--text-inverse);
}
```

## 10. Footer

```css
.site-footer {
  margin-top: var(--sp-10); padding: var(--sp-5) 0;
  border-top: 1px solid var(--border-default); text-align: center;
}
.site-footer p { font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-muted); }
```

## Responsive Breakpoints

| Breakpoint | Target | Behavior |
|------------|--------|----------|
| < 768px | Mobile | Single column cards, full-width detail panel, wrapped tab bar |
| 768–1023px | Tablet | 2-column card grid |
| ≥ 1024px | Desktop | 2-3 column card grid, optimal reading width |

```css
@media (max-width: 767px) {
  .card-grid { grid-template-columns: 1fr; }
  .page-wrap { padding: 0 var(--sp-4); }
  .site-title { font-size: 1.5rem; }
  .tab-nav { flex-wrap: wrap; }
  .search-field { width: 100%; }
  .detail-panel { width: 100vw; }
}
```

## Search + Tag Filter Composition

Search and tag filters are applied sequentially (AND logic):

```javascript
function getFilteredPapers(state, data) {
  let filtered = data.papers;
  // 1. Search query
  const q = state.searchQuery.toLowerCase().trim();
  if (q) {
    filtered = filtered.filter(p =>
      (p.title || '').toLowerCase().includes(q) ||
      (p.authors || []).some(a => a.toLowerCase().includes(q)) ||
      (p.abstract_short || '').toLowerCase().includes(q) ||
      (p.methods || []).some(m => m.toLowerCase().includes(q)) ||
      (p.datasets || []).some(d => d.toLowerCase().includes(q)) ||
      (p.key_concepts || []).some(c => c.toLowerCase().includes(q))
    );
  }
  // 2. Tag filters (all selected tags must match)
  if (state.tagFilters.size > 0) {
    filtered = filtered.filter(p =>
      [...state.tagFilters].every(tag =>
        (p.methods || []).includes(tag) ||
        (p.datasets || []).includes(tag) ||
        (p.key_concepts || []).includes(tag)
      )
    );
  }
  return getSortedPapers(filtered);
}
```
