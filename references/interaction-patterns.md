# Interaction Patterns

## Tooltip Positioning

### Algorithm

1. Get cursor position from mouse event (`clientX`, `clientY`)
2. Place tooltip at cursor + 12px offset (right and below)
3. Measure tooltip dimensions (`getBoundingClientRect()`)
4. If tooltip overflows viewport right edge: flip to left of cursor
5. If tooltip overflows viewport bottom: flip to above cursor
6. Apply position via `style.left` and `style.top`

### Edge Cases

- **Matrix cells near right edge**: tooltip flips to left side
- **Matrix cells near bottom row**: tooltip flips above cursor
- **Very long content**: tooltip has `max-width: 280px` and wraps text
- **Rapid hover**: previous tooltip is cleared before showing new one

---

## Detail Panel Behavior

### Open Sequence

1. User clicks a matrix cell
2. Cell receives `active` class (neon glow highlight)
3. Overlay backdrop fades in (150ms)
4. Panel slides in from right (250ms ease-out)
5. Panel content populates with paper list for that correlation
6. Focus moves to panel close button

### Close Sequence

1. User clicks close button, overlay, or presses Escape
2. Panel slides out to right (200ms ease-in)
3. Overlay fades out (150ms)
4. Cell loses `active` class
5. Focus returns to the originating cell

### Panel Content

```html
<div class="detail-panel">
  <div class="panel-header">
    <h3>{row_name} × {col_name}</h3>
    <button class="panel-close">&times;</button>
  </div>
  <div class="panel-score">
    <span class="score-label">关联强度</span>
    <span class="score-bar" style="--score: {value}"></span>
    <span class="score-num">{value}</span>
  </div>
  <div class="panel-papers">
    <!-- For each paper with this correlation -->
    <div class="panel-paper-item">
      <span class="paper-title">{title}</span>
      <span class="paper-venue">{venue} {year}</span>
      <span class="paper-evidence">{evidence_text}</span>
    </div>
  </div>
</div>
```

---

## Keyboard Navigation

### Matrix Grid

| Key | Action |
|-----|--------|
| `↑` | Move focus to cell in same column, previous row |
| `↓` | Move focus to cell in same column, next row |
| `←` | Move focus to cell in same row, previous column |
| `→` | Move focus to cell in same row, next column |
| `Enter` / `Space` | Open detail panel for focused cell |
| `Escape` | Close detail panel if open |

### Tab Order

1. Tab bar (navigation tabs)
2. Search input
3. Sort controls
4. Matrix cells (left to right, top to bottom)
5. Card grid cards (left to right, top to bottom)
6. Footer links

### Focus Indicator

```css
.matrix-cell:focus-visible {
  outline: 2px solid var(--accent-cyan);
  outline-offset: -2px;
  z-index: 1;
}

.paper-card:focus-visible {
  outline: 2px solid var(--accent-cyan);
  outline-offset: 2px;
}
```

---

## Touch Device Adaptations

### Matrix Cells

- **Tap**: Opens detail panel (equivalent to click)
- **Long press** (500ms): Shows tooltip as a positioned popup (not hover-based)

### Cards

- **Tap**: Opens detail panel or expands card inline
- **Swipe left on card**: Could reveal action buttons (optional)

### Panel

- **Swipe right on panel**: Closes panel (dismiss gesture)

### Responsive Touch Targets

All interactive elements must have minimum 44×44px touch targets:

```css
@media (pointer: coarse) {
  .matrix-cell {
    min-width: 44px;
    min-height: 44px;
  }

  .tag {
    padding: 6px 10px;
  }

  .panel-close {
    width: 44px;
    height: 44px;
  }
}
```

---

## Filter Interaction Flow

1. User clicks a tag on any card or in the filter bar
2. Tag receives `active` class (purple background intensifies)
3. All non-matching cards fade out (opacity 0, then `display: none`)
4. Matching cards remain visible and re-flow via CSS Grid
5. Empty state shown if zero matches
6. Click same tag again to deactivate → all cards return
7. Multiple tags can be active simultaneously (OR logic)

---

## Search Interaction Flow

1. User focuses search input (cyan border glow)
2. Types query text
3. After 300ms debounce, filter runs
4. Matching cards stay visible, non-matching fade out
5. If input is cleared, all cards return
6. Search combines with active tag filters (AND logic between search and tags)
