# Card Layout Component

## Overview

A blog-style card grid for displaying a list of papers, methods, or findings.
Each card shows paper metadata, key metrics, tags, and a relevance score.
Supports sorting, filtering, and search.

## Data Model

Each card corresponds to one paper object in the data JSON:

```javascript
{
  id: "P001",
  title: "<paper title>",
  authors: ["<author list>"],
  venue: "<venue>",
  year: "<year>",
  abstract_short: "<first 100 chars>",
  metrics: { "<metric_name>": "<value>" },
  methods: ["<method1>", "<method2>"],
  datasets: ["<dataset1>", "<dataset2>"],
  key_concepts: ["<concept1>", "<concept2>"],
  correlation_score: 0.85,
  added_date: "<ISO date>",
  is_new: true
}
```

## Card HTML Structure

```html
<article class="paper-card {is_new ? 'new-paper' : ''}" data-id="{id}" tabindex="0">
  <div class="card-header">
    <h3 class="card-title">{title}</h3>
    <div class="card-badges">
      <span class="badge venue">{venue}</span>
      <span class="badge year">{year}</span>
      {is_new && <span class="badge new-badge">NEW</span>}
    </div>
  </div>
  <div class="card-body">
    <p class="card-authors">{authors_short}</p>
    <p class="card-abstract">{abstract_short}</p>
    <div class="card-metrics">
      <!-- Dynamically render all metrics from the metrics object -->
      {Object.entries(metrics).map(([key, val]) => (
        <div class="metric">
          <span class="metric-label">{key}</span>
          <span class="metric-value">{val}</span>
        </div>
      ))}
    </div>
  </div>
  <div class="card-footer">
    <div class="card-tags">
      {methods.map(m => <span class="tag method" data-filter="method:{m}">{m}</span>)}
      {datasets.map(d => <span class="tag dataset" data-filter="dataset:{d}">{d}</span>)}
    </div>
    <div class="card-score">
      <span class="score-label">关联度</span>
      <span class="score-value">{correlation_score}</span>
    </div>
  </div>
</article>
```

## Card CSS

```css
.paper-card {
  background: var(--glass-bg);
  backdrop-filter: var(--glass-blur);
  -webkit-backdrop-filter: var(--glass-blur);
  border: var(--glass-border);
  border-radius: var(--radius-md);
  padding: var(--space-6);
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  box-shadow: var(--glass-shadow);
}

/* Glass top highlight line */
.paper-card::before {
  content: '';
  position: absolute;
  top: 0; left: 20px; right: 20px;
  height: 1px;
  background: var(--glass-highlight);
  pointer-events: none;
}

.paper-card:hover {
  transform: translateY(-2px);
  border-color: rgba(0, 212, 255, 0.35);
  box-shadow:
    inset 0 1px 0 0 rgba(255, 255, 255, 0.08),
    inset 1px 0 0 0 rgba(255, 255, 255, 0.04),
    0 8px 32px rgba(0, 0, 0, 0.5),
    0 0 20px rgba(0, 212, 255, 0.1);
}

.paper-card:focus {
  outline: 2px solid var(--accent-cyan);
  outline-offset: 2px;
}

/* New paper indicator */
.paper-card.new-paper {
  border-color: rgba(0, 212, 255, 0.3);
  animation: pulse-glow 2s ease-in-out infinite;
}

.badge.new-badge {
  background: rgba(0, 212, 255, 0.2);
  border-color: var(--accent-cyan);
  color: var(--accent-cyan);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

/* Recently added section */
.recently-added {
  margin-bottom: var(--space-8);
}

.recently-added h2 {
  font-family: var(--font-heading);
  font-size: var(--text-xl);
  color: var(--text-primary);
  margin-bottom: var(--space-4);
}

.new-count {
  font-size: var(--text-sm);
  color: var(--accent-cyan);
  font-weight: 400;
}

.new-card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: var(--space-4);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: var(--space-2);
}

.card-title {
  font-family: var(--font-heading);
  font-size: var(--text-lg);
  color: var(--text-primary);
  line-height: 1.3;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-badges {
  display: flex;
  gap: var(--space-1);
  flex-shrink: 0;
}

.badge {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  padding: 2px 8px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--accent-cyan-dim);
  color: var(--accent-cyan);
  white-space: nowrap;
}

.card-authors {
  font-size: var(--text-xs);
  color: var(--text-muted);
}

.card-abstract {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-metrics {
  display: flex;
  gap: var(--space-4);
}

.metric {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.metric-label {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--text-muted);
  text-transform: uppercase;
}

.metric-value {
  font-family: var(--font-mono);
  font-size: var(--text-base);
  font-weight: 600;
  color: var(--accent-cyan);
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: auto;
  padding-top: var(--space-3);
  border-top: 1px solid rgba(0, 212, 255, 0.08);
}

.card-tags {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-1);
}

.tag {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  padding: 2px 6px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background 0.15s ease;
}

.tag.method {
  background: rgba(168, 85, 247, 0.15);
  color: var(--accent-purple);
}

.tag.method:hover,
.tag.method.active {
  background: rgba(168, 85, 247, 0.3);
}

.tag.dataset {
  background: rgba(0, 212, 255, 0.1);
  color: var(--accent-cyan);
}

.tag.dataset:hover,
.tag.dataset.active {
  background: rgba(0, 212, 255, 0.2);
}

.card-score {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 2px;
}

.score-label {
  font-size: var(--text-xs);
  color: var(--text-muted);
}

.score-value {
  font-family: var(--font-mono);
  font-size: var(--text-base);
  font-weight: 700;
  color: var(--success);
}
```

## Sort Controls

```html
<div class="sort-controls">
  <label class="sort-label">排序:</label>
  <select class="sort-select" id="sort-select">
    <option value="year-desc">年份 (新→旧)</option>
    <option value="year-asc">年份 (旧→新)</option>
    <option value="score-desc">关联度 (高→低)</option>
    <option value="eer-asc">EER (低→高)</option>
  </select>
</div>
```

```css
.sort-controls {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.sort-label {
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  color: var(--text-secondary);
}

.sort-select {
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  background: var(--bg-surface);
  color: var(--text-primary);
  border: var(--border-card);
  border-radius: var(--radius-sm);
  padding: var(--space-1) var(--space-2);
  cursor: pointer;
}

.sort-select:focus {
  outline: none;
  border-color: var(--accent-cyan);
}
```

## Filter Controls

Tags in card footers act as filter toggles. Click a tag to filter the grid:

```javascript
// Tag click handler
document.querySelectorAll('.tag').forEach(tag => {
  tag.addEventListener('click', (e) => {
    e.stopPropagation();
    const filterType = tag.dataset.filter; // e.g., "method:WavLM"

    tag.classList.toggle('active');
    applyFilters();
  });
});

function applyFilters() {
  const activeFilters = Array.from(document.querySelectorAll('.tag.active'))
    .map(t => t.dataset.filter);

  document.querySelectorAll('.paper-card').forEach(card => {
    if (activeFilters.length === 0) {
      card.style.display = '';
      card.style.opacity = '1';
      return;
    }

    const cardMethods = card.querySelectorAll('.tag.method');
    const cardDatasets = card.querySelectorAll('.tag.dataset');
    const cardTags = [...cardMethods, ...cardDatasets].map(t => t.dataset.filter);

    const matches = activeFilters.some(f => cardTags.includes(f));

    if (matches) {
      card.style.display = '';
      card.style.opacity = '1';
    } else {
      card.style.opacity = '0';
      setTimeout(() => { card.style.display = 'none'; }, 200);
    }
  });
}
```

## Search

```html
<div class="search-container">
  <input type="text"
         class="search-input"
         id="search-input"
         placeholder="搜索论文标题、方法、数据集..."
         aria-label="Search papers">
</div>
```

```css
.search-input {
  width: 100%;
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  background: var(--bg-surface);
  color: var(--text-primary);
  border: var(--border-card);
  border-radius: var(--radius-md);
  padding: var(--space-2) var(--space-3);
  transition: border-color 0.2s ease;
}

.search-input::placeholder {
  color: var(--text-muted);
}

.search-input:focus {
  outline: none;
  border-color: var(--accent-cyan);
  box-shadow: var(--glow-cyan);
}
```

```javascript
// Debounced search
let searchTimeout;
searchInput.addEventListener('input', () => {
  clearTimeout(searchTimeout);
  searchTimeout = setTimeout(() => {
    const query = searchInput.value.toLowerCase().trim();
    filterBySearch(query);
  }, 300);
});

function filterBySearch(query) {
  document.querySelectorAll('.paper-card').forEach(card => {
    if (!query) {
      card.style.display = '';
      card.style.opacity = '1';
      return;
    }

    const title = card.querySelector('.card-title').textContent.toLowerCase();
    const abstract = card.querySelector('.card-abstract').textContent.toLowerCase();
    const tags = Array.from(card.querySelectorAll('.tag'))
      .map(t => t.textContent.toLowerCase()).join(' ');

    const matches = title.includes(query) ||
                    abstract.includes(query) ||
                    tags.includes(query);

    if (matches) {
      card.style.display = '';
      card.style.opacity = '1';
    } else {
      card.style.opacity = '0';
      setTimeout(() => { card.style.display = 'none'; }, 200);
    }
  });
}
```

## Empty State

When filters or search yield no results:

```html
<div class="empty-state" id="empty-state" style="display: none;">
  <div class="empty-icon">📭</div>
  <p class="empty-text">没有找到匹配的论文</p>
  <p class="empty-hint">尝试调整筛选条件或搜索关键词</p>
</div>
```

```css
.empty-state {
  text-align: center;
  padding: var(--space-16) 0;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: var(--space-4);
}

.empty-text {
  font-size: var(--text-lg);
  color: var(--text-secondary);
  margin-bottom: var(--space-2);
}

.empty-hint {
  font-size: var(--text-sm);
  color: var(--text-muted);
}
```

## Card Appear Animation

Cards use staggered fade-in on initial load:

```javascript
function animateCards() {
  const cards = document.querySelectorAll('.paper-card');
  cards.forEach((card, index) => {
    card.style.animationDelay = `${index * 0.05}s`;
  });
}
```

---

## Summary Section (Expandable)

Each card has a collapsible summary section below the abstract.

### HTML (add inside card-body, after card-abstract)

```html
<button class="summary-toggle" aria-expanded="false" data-id="{id}">
  展开摘要 ▼
</button>
<div class="card-summary" id="summary-{id}" hidden>
  <div class="summary-field">
    <span class="summary-label">问题</span>
    <p class="summary-text">{summary.problem}</p>
  </div>
  <div class="summary-field">
    <span class="summary-label">方法</span>
    <p class="summary-text">{summary.method}</p>
  </div>
  <div class="summary-field">
    <span class="summary-label">结果</span>
    <p class="summary-text">{summary.results}</p>
  </div>
  <div class="summary-field">
    <span class="summary-label">贡献</span>
    <p class="summary-text">{summary.contribution}</p>
  </div>
  {summary.limits && <div class="summary-field">
    <span class="summary-label">局限</span>
    <p class="summary-text">{summary.limitations}</p>
  </div>}
  {summary.confidence === 'low' && <p class="summary-warning">⚠ 摘要基于元数据</p>}
</div>
```

### CSS

```css
.summary-toggle {
  background: none;
  border: none;
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--accent-primary);
  cursor: pointer;
  padding: var(--space-1) 0;
  transition: color 0.2s;
}

.summary-toggle:hover {
  color: var(--accent-secondary);
}

.card-summary {
  padding-top: var(--space-2);
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  animation: summary-expand 0.2s ease-out;
}

@keyframes summary-expand {
  from { opacity: 0; max-height: 0; }
  to { opacity: 1; max-height: 500px; }
}

.summary-field {
  margin-bottom: var(--space-2);
}

.summary-label {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  font-weight: 600;
  color: var(--accent-primary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.summary-text {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  line-height: 1.5;
  margin-top: 2px;
}

.summary-warning {
  font-size: var(--text-xs);
  color: var(--warning);
  margin-top: var(--space-1);
}
```

### JavaScript

```javascript
document.addEventListener('click', (e) => {
  const toggle = e.target.closest('.summary-toggle');
  if (!toggle) return;

  const id = toggle.dataset.id;
  const summary = document.getElementById(`summary-${id}`);
  const expanded = toggle.getAttribute('aria-expanded') === 'true';

  if (expanded) {
    summary.hidden = true;
    toggle.setAttribute('aria-expanded', 'false');
    toggle.textContent = '展开摘要 ▼';
  } else {
    summary.hidden = false;
    toggle.setAttribute('aria-expanded', 'true');
    toggle.textContent = '收起摘要 ▲';
  }
});
```

---

## Pagination

Client-side pagination for the paper card grid. Page size: 12 cards.

### HTML

```html
<nav class="pagination" aria-label="论文列表分页" id="pagination">
  <button class="page-btn prev" aria-label="上一页">&laquo;</button>
  <!-- Page buttons generated by JS -->
  <button class="page-btn next" aria-label="下一页">&raquo;</button>
  <span class="page-info" id="page-info"></span>
</nav>
```

### CSS

```css
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: var(--space-1);
  margin-top: var(--space-6);
  flex-wrap: wrap;
}

.page-btn {
  min-width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  color: var(--text-secondary);
  background: var(--glass-bg);
  border: var(--glass-border);
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all 0.2s;
}

.page-btn:hover {
  color: var(--accent-primary);
  border-color: var(--accent-primary-dim);
}

.page-btn.active {
  background: var(--accent-primary);
  color: var(--bg-deep);
  border-color: var(--accent-primary);
  font-weight: 600;
}

.page-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.page-ellipsis {
  color: var(--text-muted);
  padding: 0 var(--space-1);
}

.page-info {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--text-muted);
  margin-left: var(--space-2);
}
```

### JavaScript

```javascript
const PAGE_SIZE = 12;
let currentPage = 1;
let filteredPapers = [];

function renderPagination(totalPapers) {
  const totalPages = Math.ceil(totalPapers / PAGE_SIZE);
  const pagination = document.getElementById('pagination');
  const pageInfo = document.getElementById('page-info');

  let html = '';
  // Previous
  html += `<button class="page-btn prev" ${currentPage === 1 ? 'disabled' : ''}>&laquo;</button>`;

  // Page numbers with ellipsis
  if (totalPages <= 7) {
    for (let i = 1; i <= totalPages; i++) {
      html += `<button class="page-btn ${i === currentPage ? 'active' : ''}">${i}</button>`;
    }
  } else {
    html += `<button class="page-btn ${1 === currentPage ? 'active' : ''}">1</button>`;
    if (currentPage > 3) html += '<span class="page-ellipsis">...</span>';
    for (let i = Math.max(2, currentPage - 1); i <= Math.min(totalPages - 1, currentPage + 1); i++) {
      html += `<button class="page-btn ${i === currentPage ? 'active' : ''}">${i}</button>`;
    }
    if (currentPage < totalPages - 2) html += '<span class="page-ellipsis">...</span>';
    html += `<button class="page-btn ${totalPages === currentPage ? 'active' : ''}">${totalPages}</button>`;
  }

  // Next
  html += `<button class="page-btn next" ${currentPage === totalPages ? 'disabled' : ''}>&raquo;</button>`;

  // Info
  html += `<span class="page-info">第 ${currentPage}/${totalPages} 页 (共 ${totalPapers} 篇)</span>`;

  pagination.innerHTML = html;

  // Bind events
  pagination.querySelector('.prev')?.addEventListener('click', () => goToPage(currentPage - 1));
  pagination.querySelector('.next')?.addEventListener('click', () => goToPage(currentPage + 1));
  pagination.querySelectorAll('.page-btn:not(.prev):not(.next)').forEach(btn => {
    btn.addEventListener('click', () => goToPage(parseInt(btn.textContent)));
  });
}

function goToPage(page) {
  const totalPages = Math.ceil(filteredPapers.length / PAGE_SIZE);
  currentPage = Math.max(1, Math.min(page, totalPages));
  renderCards(filteredPapers, currentPage);
  renderPagination(filteredPapers.length);
}

function renderCards(papers, page) {
  const grid = document.getElementById('paperGrid');
  const start = (page - 1) * PAGE_SIZE;
  const pagePapers = papers.slice(start, start + PAGE_SIZE);

  grid.innerHTML = '';
  pagePapers.forEach((paper, i) => {
    const card = createCardElement(paper);
    card.style.animationDelay = `${i * 0.05}s`;
    grid.appendChild(card);
  });
}
```

### Integration with Filter/Search

When filters or search change:
```javascript
function onFilterChange() {
  filteredPapers = getFilteredPapers(); // Apply current filters + search
  currentPage = 1;
  renderCards(filteredPapers, 1);
  renderPagination(filteredPapers.length);
}
```
