# Accessibility

## WCAG 2.1 AA Compliance

### Color Contrast Ratios

All text must meet minimum contrast ratios against their backgrounds:

| Element | Background | Text Color | Ratio | Pass |
|---------|------------|------------|-------|------|
| Body text | `#0a0e17` | `#e2e8f0` | 15.8:1 | AAA |
| Secondary text | `#0a0e17` | `#94a3b8` | 7.2:1 | AAA |
| Muted text | `#0a0e17` | `#64748b` | 4.6:1 | AA |
| Card title | `#111827` | `#e2e8f0` | 12.6:1 | AAA |
| Card body | `#111827` | `#94a3b8` | 5.7:1 | AAA |
| Badge text | `#111827` | `#00d4ff` | 8.1:1 | AAA |
| Tag text | `#111827` | `#a855f7` | 4.5:1 | AA |

### Large Text (≥18px or ≥14px bold)

Large text only needs 3:1 contrast ratio. All heading sizes pass this easily.

---

## Focus Indicators

All interactive elements must have visible focus indicators:

```css
/* Global focus style */
*:focus-visible {
  outline: 2px solid var(--accent-cyan);
  outline-offset: 2px;
}

/* Matrix cell focus (inset to avoid overlap) */
.matrix-cell:focus-visible {
  outline: 2px solid var(--accent-cyan);
  outline-offset: -2px;
  z-index: 1;
}

/* Card focus */
.paper-card:focus-visible {
  outline: 2px solid var(--accent-cyan);
  outline-offset: 2px;
}

/* Button focus */
button:focus-visible,
select:focus-visible,
input:focus-visible {
  outline: 2px solid var(--accent-cyan);
  outline-offset: 2px;
}
```

---

## Screen Reader Labels

### Matrix Cells

Each matrix cell must convey its meaning:

```html
<div class="matrix-cell"
     role="gridcell"
     aria-label="WavLM × ASVspoof2019: correlation 0.95"
     tabindex="0">
</div>
```

### Matrix Grid

```html
<div class="matrix-grid"
     role="grid"
     aria-label="Paper-Method Correlation Matrix"
     aria-rowcount="{n_rows}"
     aria-colcount="{n_cols}">
</div>
```

### Cards

```html
<article class="paper-card"
         aria-label="{title}, {venue} {year}, EER {eer}%">
</article>
```

### Detail Panel

```html
<div class="detail-panel"
     role="dialog"
     aria-label="Correlation details"
     aria-modal="true">
</div>
```

### Legend

```html
<div class="matrix-legend"
     aria-label="Color scale: 0 means no correlation, 1 means maximum correlation">
</div>
```

---

## Prefers-Reduced-Motion

When the user has `prefers-reduced-motion: reduce` enabled:

```css
@media (prefers-reduced-motion: reduce) {
  /* Disable all animations */
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }

  /* Hide particle canvas */
  #particle-canvas {
    display: none !important;
  }

  /* Remove pulse effects */
  .pulse {
    animation: none !important;
  }

  /* Instant card appear */
  .paper-card {
    opacity: 1 !important;
    transform: none !important;
  }

  /* Instant panel open/close */
  .detail-panel {
    transition: none !important;
  }

  .panel-overlay {
    transition: none !important;
  }
}
```

JavaScript check:

```javascript
const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

if (prefersReducedMotion) {
  // Skip particle canvas initialization
  // Set all cards to visible immediately
  // Disable stagger delays
}
```

---

## Semantic HTML

Use proper HTML5 semantic elements:

| Element | Usage |
|---------|-------|
| `<header>` | Hero section |
| `<nav>` | Tab bar, navigation |
| `<main>` | Primary content area |
| `<section>` | Matrix section, card section |
| `<article>` | Individual paper cards |
| `<footer>` | Page footer |
| `<h1>` | Page title (one per page) |
| `<h2>` | Section titles |
| `<h3>` | Card titles |
| `<button>` | All clickable actions |
| `<select>` | Sort dropdown |
| `<input>` | Search field |

---

## Keyboard-Only Navigation

The entire page must be usable without a mouse:

1. All interactive elements are reachable via Tab
2. Matrix cells support arrow key navigation
3. Detail panel traps focus when open (Tab cycles within panel)
4. Escape closes any open panel/modal
5. No keyboard traps anywhere on the page
