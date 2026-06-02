# Self-Review Checklist

Generated from real-world errors encountered during development. Organized by severity.

---

## CRITICAL (blocks functionality)

### C1. Data Property Name Mismatch
**Error:** JS reads `p.venues` (plural) but data has `p.venue` (singular).
**Fix:** Always verify property names match between data schema and JS accessors.
**Check:** `grep -r "\.venues\b" js/` should return 0 results if data uses `venue`.

### C2. Matrix Columns Missing Methods
**Error:** `paper_method.cols` had 19 entries but `methods` array had 23. Papers using
the missing 4 methods (DARTS, SAM优化器, 信息瓶颈, 三元组损失) showed all-zero rows.
**Fix:** Matrix `cols` must be the EXACT union of all methods actually used by papers.
**Check:** For each paper, verify at least one `1` exists in its matrix row if it has methods.

### C3. `file://` CORS Blocks fetch()
**Error:** `fetch('data/matrix-data.json')` fails silently with CORS error when opened locally.
**Fix:** Always embed data inline as `<script id="matrix-data" type="application/json">`.
Read via `JSON.parse(document.getElementById('matrix-data').textContent)`.
**Check:** Open the HTML file directly in browser (file://) — data must load.

---

## MEDIUM (degraded experience)

### M1. meta.style Mismatch
**Error:** HTML has `data-style="deep-sea"` but embedded JSON has `"style": "neon-blue"`.
**Fix:** When rebuilding HTML, always sync `meta.style` in JSON with the HTML attribute.

### M2. Search and Tag Filters Don't Compose
**Error:** Search resets from full dataset (ignoring tags). Tag click resets from full dataset
(ignoring search). User searches, then clicks tag → search discarded.
**Fix:** Use unified filter function that applies BOTH search query AND tag filters sequentially.
Maintain `currentSearchQuery` and `currentTagFilters` state variables.

### M3. Tag Filter Leaks from Detail Panel
**Error:** `document.querySelectorAll('.tag.active')` selects tags in the detail panel too.
Clicking a tag in the detail panel inadvertently filters the card list.
**Fix:** Scope tag query to `#paperGrid .tag.active` only.

### M4. No Empty State for Cards
**Error:** When search/filter returns zero results, the grid is blank with no message.
**Fix:** Check `pagePapers.length === 0` and render empty state HTML.

### M5. Detail Panel No Responsive Width
**Error:** `.detail-panel` has fixed `width: 380px`, overflows on mobile.
**Fix:** Use `width: min(380px, 100vw)` and add `@media(max-width:767px){width:100vw}`.

### M6. Key Concepts Wrong CSS Class
**Error:** Key concepts use `class="tag dataset"` — semantically wrong, visually misleading.
**Fix:** Create `.tag.concept` class with distinct color (e.g., `rgba(90,122,224,0.15)`).

### M7. Graph Tooltip No Viewport Bounds Check
**Error:** Graph tooltip always at `(clientX+12, clientY+12)`, gets clipped at edges.
**Fix:** Check `if (x + width > window.innerWidth)` and flip position like matrix tooltip.

### M8. Particle Animation Runs When Hidden
**Error:** Particle `requestAnimationFrame` loop continues when canvas is `display:none`
(due to `prefers-reduced-motion` or `visibilitychange`).
**Fix:** Check `prefers-reduced-motion` at init. Listen to `visibilitychange` to pause/resume.

### M9. Frame-Rate Dependent Animation
**Error:** Graph rotation and particle speed assume 60fps. On 144Hz displays, everything
moves 2.4x faster.
**Fix:** Use `requestAnimationFrame` timestamp delta-time: `delta = (now - lastTime) / 16.67`.

### M10. Summary Animation vs hidden Attribute
**Error:** `.card-summary` has CSS animation but JS toggles `hidden` attribute. Animation
never plays because `hidden` → `display:none` skips animation.
**Fix:** Use `style.display` toggle instead of `hidden`, or remove the animation.

### M11. External Links Missing rel="noopener"
**Error:** `target="_blank"` links lack `rel="noopener noreferrer"`.
**Fix:** Always add `rel="noopener noreferrer"` to external links.

### M12. Detail Panel No Scroll Reset
**Error:** Opening a new paper while scrolled down in the detail panel preserves scroll.
**Fix:** Set `detailPanel.scrollTop = 0` in `openDetailPanel()`.

---

## LOW (polish issues)

### L1. Hardcoded CSS Colors
**Error:** `rgba(59,92,200,...)` hardcoded in CSS instead of using CSS variables.
**Fix:** Use `var(--accent-secondary)` with opacity, or define additional variables.

### L2. Dead Data File
**Error:** `data/matrix-data.json` exists but is never loaded (data is inline).
**Fix:** Keep as reference but document it's unused. Or remove.

### L3. No Data Validation
**Error:** `initApp(DATA)` assumes full structure exists. Missing keys → crash.
**Fix:** Validate `DATA.papers`, `DATA.matrices`, `DATA.graph` before use.

### L4. Unused Variables
**Error:** `methodMap` in matrix.js is created but never used.
**Fix:** Remove dead code.

### L5. Hardcoded JS Colors
**Error:** Particle colors hardcoded as `rgba(245,239,234,...)` in JS.
**Fix:** Read CSS variables via `getComputedStyle` for theme-aware rendering.

### L6. Color Scale Overbuilt
**Error:** 5-stop gradient for binary (0/1) matrix data. Only endpoints used.
**Fix:** Simplify to binary color function, or keep for future continuous data.

### L7. Pagination No Ellipsis
**Error:** All page numbers rendered even with many pages.
**Fix:** Implement ellipsis logic when totalPages > 7.

### L8. Canvas Font Hardcoded
**Error:** `ctx.font = '10px Inter, sans-serif'` in graph.js.
**Fix:** Read from CSS variable or accept as parameter.

### L9. Graph Zoom Only Modifies Z
**Error:** Wheel handler only multiplies `z3d`, not true perspective zoom.
**Fix:** Scale FOV or all three axes proportionally.

---

## Cross-File Consistency Checks

### X1. Matrix Values Match Paper Methods
For each paper, verify its matrix row has `1` at every column matching its `methods` array.

### X2. Graph Nodes Cover All Papers
Every paper in `papers[]` should have a corresponding node in `graph.nodes[]`.

### X3. Cluster Colors Are Distinct
No two clusters should share the same color. Avoid using `--accent-primary` (near-white)
for multiple clusters — they become indistinguishable.

### X4. Style Theme Consistency
All hardcoded colors in CSS/JS must match the active theme. After changing themes,
grep for old theme color values and replace.

---

## Post-Generation Checklist

Run this after generating any dashboard:

1. [ ] Open in browser (file://) — page loads without errors
2. [ ] Check console for JS errors
3. [ ] Verify stats bar shows correct numbers (not '—')
4. [ ] Switch to Cards tab — cards render with correct data
5. [ ] Search for a term — results filter correctly
6. [ ] Click a tag — filter applies, search preserved
7. [ ] Switch to Graph tab — graph renders and rotates
8. [ ] Click a node — detail panel opens with correct data
9. [ ] Resize to mobile width — layout adapts
10. [ ] Check `prefers-reduced-motion` — no particles, no animations
