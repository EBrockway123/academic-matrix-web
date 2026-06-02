# Layout Rules

Design philosophy: **content-first, typography-driven, minimal chrome.**
The page should feel like a well-structured technical article or a developer blog
(e.g., Vercel blog, Stripe documentation, Linear changelog) — not a data dashboard.

---

## Grid System

### Page Layout

```css
.page-container {
  max-width: 960px;      /* narrower for readability, not 1280px */
  margin: 0 auto;
  padding: 0 var(--space-6);
}
```

**Why 960px?** Wider layouts (1280px+) feel like dashboards. 960px is the sweet spot
for reading-heavy content — it keeps lines at ~70 characters, which is optimal for
scanability.

### Card Grid

```css
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: var(--space-5);   /* 20px — slightly tighter than dashboard style */
}
```

### Matrix Container

```css
.matrix-container {
  width: 100%;
  overflow-x: auto;
  overflow-y: hidden;
  -webkit-overflow-scrolling: touch;
}

.matrix-grid {
  display: grid;
  gap: 1px;
  min-width: fit-content;
}
```

---

## Responsive Breakpoints

| Breakpoint | Target | Card columns | Layout adjustment |
|------------|--------|--------------|-------------------|
| < 768px | Mobile | 1 column | Full-width, stacked |
| 768px – 1023px | Tablet | 2 columns | Slightly wider cards |
| ≥ 1024px | Desktop | 2-3 columns | Optimal reading width |

```css
@media (max-width: 767px) {
  .card-grid { grid-template-columns: 1fr; }
  .page-container { padding: 0 var(--space-4); }
}

@media (min-width: 768px) and (max-width: 1023px) {
  .card-grid { grid-template-columns: repeat(2, 1fr); }
}

@media (min-width: 1024px) {
  .card-grid { grid-template-columns: repeat(2, 1fr); }
  /* 2 columns on desktop for wider, more readable cards */
}
```

---

## Page Structure

The page follows a clean vertical rhythm. No hero banner, no stat cards, no excessive
badges. Just content.

### 1. Header (Minimal)

```html
<header class="page-header">
  <div class="header-meta">
    <span class="meta-topic">{topic}</span>
    <span class="meta-divider">·</span>
    <span class="meta-count">{n} papers</span>
    <span class="meta-divider">·</span>
    <time class="meta-date">{last_updated}</time>
  </div>
  <h1 class="page-title">{title}</h1>
  <p class="page-subtitle">{subtitle}</p>
</header>
```

```css
.page-header {
  padding: var(--space-12) 0 var(--space-8);
  border-bottom: 1px solid var(--bg-hover);
  margin-bottom: var(--space-8);
}

.header-meta {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--text-muted);
  margin-bottom: var(--space-3);
}

.meta-divider {
  opacity: 0.4;
}

.page-title {
  font-family: var(--font-heading);
  font-size: var(--text-2xl);
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  margin: 0 0 var(--space-2);
}

.page-subtitle {
  font-size: var(--text-base);
  color: var(--text-secondary);
  margin: 0;
  max-width: 600px;
}
```

**What changed from v2.0:**
- Removed emoji badges (📚 ✨ 📅 🎨)
- Removed stat cards grid
- Metadata is inline text, not badges
- Title uses tighter letter-spacing
- Subtitle has max-width for readability

### 2. Navigation / Tab Bar

```html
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
```

```css
.tab-bar {
  position: sticky;
  top: 0;
  z-index: 50;
  background: var(--bg-deep);
  border-bottom: 1px solid var(--bg-hover);
  padding: var(--space-3) 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
  max-width: 960px;
  margin: 0 auto;
}

.tab-group {
  display: flex;
  gap: var(--space-1);
}

.tab {
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  font-weight: 500;
  padding: var(--space-2) var(--space-3);
  background: none;
  border: none;
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  cursor: pointer;
  transition: color 0.15s, background 0.15s;
}

.tab:hover {
  color: var(--text-primary);
  background: var(--bg-hover);
}

.tab.active {
  color: var(--text-primary);
  background: var(--bg-surface);
}

.search-input {
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  padding: var(--space-2) var(--space-3);
  background: var(--bg-surface);
  border: 1px solid var(--bg-hover);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  width: 200px;
  outline: none;
  transition: border-color 0.15s;
}

.search-input:focus {
  border-color: var(--accent-primary-dim);
}

.search-input::placeholder {
  color: var(--text-muted);
}
```

**What changed from v2.0:**
- Removed emoji from tab labels (📊 📋 🕸️ → Matrix / Papers / Graph)
- Removed glassmorphism from tab bar (solid background)
- Search input is smaller, more integrated
- Tag filters moved inside the Papers tab (not in the nav bar)

### 3. Matrix Section

```html
<section class="section" id="panel-matrix" role="tabpanel">
  <div class="section-header">
    <h2 class="section-title">Paper × Method</h2>
    <div class="matrix-legend">
      <span class="legend-item">
        <span class="legend-swatch" style="background: var(--bg-surface)"></span>
        None
      </span>
      <span class="legend-item">
        <span class="legend-swatch" style="background: var(--accent-primary-dim)"></span>
        Mentioned
      </span>
      <span class="legend-item">
        <span class="legend-swatch" style="background: var(--accent-primary)"></span>
        Used
      </span>
    </div>
  </div>
  <div class="matrix-container" id="methodMatrix"></div>
</section>
```

```css
.section {
  margin-bottom: var(--space-12);
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: var(--space-4);
  flex-wrap: wrap;
  gap: var(--space-2);
}

.section-title {
  font-family: var(--font-heading);
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.matrix-legend {
  display: flex;
  gap: var(--space-4);
}

.legend-item {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--text-muted);
}

.legend-swatch {
  width: 12px;
  height: 12px;
  border-radius: 2px;
}
```

### 4. Card Grid Section

```html
<section class="section" id="panel-cards" role="tabpanel">
  <div class="section-header">
    <h2 class="section-title">Papers</h2>
    <div class="sort-controls">
      <select class="sort-select" aria-label="Sort papers">
        <option value="year">Year</option>
        <option value="relevance">Relevance</option>
      </select>
    </div>
  </div>

  <!-- Tag filters (scoped to this section) -->
  <div class="tag-filters" id="tagFilters">
    <button class="tag-filter active" data-tag="all">All</button>
    <button class="tag-filter" data-tag="WavLM">WavLM</button>
    <!-- ... more tags ... -->
  </div>

  <div class="paper-grid" id="paperGrid">
    <!-- Paper cards rendered by JS -->
  </div>

  <nav class="pagination" id="pagination"></nav>
</section>
```

```css
.sort-select {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  padding: var(--space-1) var(--space-2);
  background: var(--bg-surface);
  border: 1px solid var(--bg-hover);
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  cursor: pointer;
}

.tag-filters {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-1);
  margin-bottom: var(--space-4);
}

.tag-filter {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  padding: var(--space-1) var(--space-2);
  background: var(--bg-surface);
  border: 1px solid var(--bg-hover);
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  cursor: pointer;
  transition: all 0.15s;
}

.tag-filter:hover {
  color: var(--text-secondary);
  border-color: var(--text-muted);
}

.tag-filter.active {
  color: var(--accent-primary);
  border-color: var(--accent-primary-dim);
  background: rgba(0, 240, 255, 0.05);
}
```

---

## Card Component Spec

### Structure

```html
<article class="paper-card">
  <div class="card-header">
    <time class="card-year">{year}</time>
    <span class="card-venue">{venue}</span>
  </div>
  <h3 class="card-title">{title}</h3>
  <p class="card-authors">{authors_short}</p>
  <p class="card-abstract">{abstract_short}</p>
  <div class="card-methods">
    <span class="method-tag">{method}</span>
  </div>
</article>
```

### CSS

```css
.paper-card {
  background: var(--bg-card);
  border: 1px solid var(--bg-hover);
  border-radius: var(--radius-md);
  padding: var(--space-5);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.paper-card:hover {
  border-color: var(--text-muted);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.card-header {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.card-year {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  font-weight: 600;
  color: var(--accent-primary);
}

.card-venue {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--text-muted);
}

.card-title {
  font-family: var(--font-heading);
  font-size: var(--text-base);
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-authors {
  font-size: var(--text-xs);
  color: var(--text-muted);
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-abstract {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-methods {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-1);
  margin-top: auto;
}

.method-tag {
  font-family: var(--font-mono);
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 3px;
  background: var(--bg-surface);
  color: var(--text-muted);
  border: 1px solid var(--bg-hover);
}
```

**What changed from v2.0:**
- Removed glassmorphism (no backdrop-filter, no glass highlight)
- Removed hover lift animation (just border color change)
- Removed score/relevance display
- Year is prominent (accent color), venue is muted
- Authors line added
- Methods are subtle tags, not colorful badges
- Card feels like a content block, not a widget

---

## Footer

```html
<footer class="page-footer">
  <p>
    Generated {date} ·
    <span>{n} papers</span> ·
    <span>{methods} methods</span> ·
    <span>{datasets} datasets</span>
  </p>
</footer>
```

```css
.page-footer {
  margin-top: var(--space-16);
  padding: var(--space-6) 0;
  border-top: 1px solid var(--bg-hover);
  text-align: center;
}

.page-footer p {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--text-muted);
  margin: 0;
}
```

---

## Graph Container

```css
.graph-canvas-container {
  width: 100%;
  aspect-ratio: 16 / 9;
  background: var(--bg-card);
  border: 1px solid var(--bg-hover);
  border-radius: var(--radius-md);
  position: relative;
  overflow: hidden;
}

@media (max-width: 767px) {
  .graph-canvas-container {
    aspect-ratio: 4 / 3;
  }
}
```

---

## Pagination

```css
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: var(--space-1);
  margin-top: var(--space-8);
}

.pagination button {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  padding: var(--space-1) var(--space-2);
  background: var(--bg-surface);
  border: 1px solid var(--bg-hover);
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  cursor: pointer;
  transition: all 0.15s;
}

.pagination button:hover {
  border-color: var(--text-muted);
  color: var(--text-secondary);
}

.pagination button.active {
  background: var(--accent-primary);
  border-color: var(--accent-primary);
  color: var(--bg-deep);
}
```

---

## Detail Panel

```css
.detail-panel {
  position: fixed;
  top: 0;
  right: 0;
  width: min(420px, 100vw);
  height: 100vh;
  background: var(--bg-card);
  border-left: 1px solid var(--bg-hover);
  z-index: 2000;
  transform: translateX(100%);
  transition: transform 0.2s ease-out;
  overflow-y: auto;
  padding: var(--space-6);
}

.detail-panel.open {
  transform: translateX(0);
}

.detail-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  z-index: 1999;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.15s ease;
}

.detail-overlay.visible {
  opacity: 1;
  pointer-events: auto;
}
```

---

## New Paper Visual Markers

Papers with `is_new: true` should be visually distinguished in all views:

| View | Marker |
|------|--------|
| Header | New count shown in meta line: `· +5 new` |
| Matrix | New paper rows have a 2px left border in `--accent-primary` |
| Cards | Year shown with accent color + dot indicator |
| Graph | New paper nodes have a subtle pulse animation |

---

## Search + Tag Filter Composition (Prevention Rule from M2)

**Critical:** Search and tag filters MUST compose correctly. They are applied sequentially,
not independently.

```javascript
let currentSearchQuery = '';
let currentTagFilters = new Set();

function getFilteredPapers(allPapers) {
  let filtered = allPapers;

  if (currentSearchQuery) {
    const q = currentSearchQuery.toLowerCase();
    filtered = filtered.filter(p =>
      p.title.toLowerCase().includes(q) ||
      p.authors?.some(a => a.toLowerCase().includes(q)) ||
      p.abstract_short?.toLowerCase().includes(q) ||
      p.methods?.some(m => m.toLowerCase().includes(q)) ||
      p.datasets?.some(d => d.toLowerCase().includes(q))
    );
  }

  if (currentTagFilters.size > 0) {
    filtered = filtered.filter(p =>
      [...currentTagFilters].every(tag =>
        (p.methods || []).includes(tag) ||
        (p.datasets || []).includes(tag) ||
        (p.key_concepts || []).includes(tag)
      )
    );
  }

  return filtered;
}
```

**Scope rule (Prevention from M3):** Tag queries MUST be scoped to `#paperGrid .tag.active`,
NOT `document.querySelectorAll('.tag.active')`. Tags in the detail panel should not affect
the card grid filter.
