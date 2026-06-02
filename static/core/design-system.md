# Design System — Base Tokens

## Architecture

CSS is split into 4 layers, each a separate file:

| Layer | File | Responsibility |
|-------|------|----------------|
| 1. Tokens | `css/design-tokens.css` | CSS custom properties: colors, spacing, typography, radii, shadows |
| 2. Base | `css/base.css` | Reset, typography defaults, focus rings, selection, scrollbar |
| 3. Layout | `css/layout.css` | Page structure: header, nav, sections, footer, responsive breakpoints |
| 4. Components | `css/components.css` | Matrix, cards, tags, graph, detail panel, pagination, tooltips |

## Design Token Reference

### Colors

```css
:root {
  /* Background layers */
  --bg-root: #0b0f19;        /* Page background */
  --bg-surface: #131a2b;     /* Elevated surfaces, inputs */
  --bg-card: #182032;         /* Card backgrounds */
  --bg-hover: #1e2a40;        /* Hover states */
  --bg-elevated: #1c2840;     /* Tooltips, dropdowns */

  /* Accent (blue) */
  --accent: #4f8fff;          /* Primary accent: active states, matrix "use" cells */
  --accent-soft: #3b6fd4;     /* Muted accent: matrix "mention" cells, borders */
  --accent-glow: rgba(79, 143, 255, 0.15);
  --accent-text: #7aafff;     /* Links, accent-colored text */

  /* Semantic */
  --success: #34d399;
  --warning: #fbbf24;
  --danger: #f87171;

  /* Text */
  --text-primary: #e8edf5;    /* Headings, body */
  --text-secondary: #9aa4b8;  /* Subtitles, metadata */
  --text-muted: #5c6880;      /* Timestamps, disabled, captions */
  --text-inverse: #0b0f19;    /* Text on accent background */

  /* Borders */
  --border-default: rgba(255, 255, 255, 0.06);
  --border-strong: rgba(255, 255, 255, 0.10);
  --border-accent: rgba(79, 143, 255, 0.25);
}
```

### Typography

```css
--font-heading: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
--font-body: 'Inter', 'Noto Sans SC', -apple-system, system-ui, sans-serif;
--font-mono: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
```

### Spacing (4px base)

```css
--sp-1: 4px;   --sp-2: 8px;   --sp-3: 12px;  --sp-4: 16px;
--sp-5: 24px;  --sp-6: 32px;  --sp-8: 48px;  --sp-10: 64px;  --sp-12: 80px;
```

### Radii & Shadows

```css
--radius-sm: 6px;   --radius-md: 10px;   --radius-lg: 16px;

--shadow-card: 0 1px 3px rgba(0, 0, 0, 0.3), 0 1px 2px rgba(0, 0, 0, 0.2);
--shadow-elevated: 0 4px 16px rgba(0, 0, 0, 0.4), 0 1px 4px rgba(0, 0, 0, 0.2);
--shadow-glow: 0 0 24px var(--accent-glow);
```

### Motion

```css
--ease-out: cubic-bezier(0.16, 1, 0.3, 1);
--ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);
--dur-fast: 150ms;
--dur-normal: 250ms;
--dur-slow: 400ms;
```

### Layout

```css
--max-width: 1040px;
```

## Style Variants (Themes)

Style variants override only the **color tokens** (background, accent, text families). All spacing, typography, radii, and layout tokens are shared.

Each variant is a separate CSS file that is loaded AFTER `design-tokens.css` and overrides the `:root` variables:

```css
/* Example: css/theme-neon-blue.css */
:root {
  --bg-root: #0a0e17;
  --bg-surface: #1a1f2e;
  --bg-card: #111827;
  --accent: #00f0ff;
  --accent-soft: #0ea5e9;
  --accent-text: #00f0ff;
  /* ... etc */
}
```

To apply a theme, add a `<link>` after design-tokens.css in index.html.

### Available Themes

| ID | Accent | Background | Vibe |
|----|--------|-----------|------|
| `neon-blue` | #4f8fff / #00f0ff | #0b0f19 deep dark | Clean blue (default) |
| `sweet-dark` | #E6397C | #1A1A1D | Charcoal + pink |
| `neon-purple` | #7B2CBF | #0d0d1a | Imperial purple |
| `lime-pink` | #ACFE6C | #0a0f0a | Lime green |
| `deep-sea` | #122E8A | #0a0e14 | Deep navy |
| `tea-red` | #E72D48 | #fafafa (light) | Camellia red |
| `clear-blue` | #91CFD5 | #0a1620 | Teal |
| `sakura-green` | #FFB7C5 | #0a1a0a | Pink + dark green |

See `static/fragments/styles/` for individual theme token files.

## Heatmap Color Scale

Matrix cells use 3-level encoding:

| Value | Meaning | Color |
|-------|---------|-------|
| 0 | No relation | `var(--bg-surface)` |
| 1 | Mention/Compare | `var(--accent-soft)` |
| 2 | Use/Propose | `var(--accent)` |

```javascript
function cellColor(value) {
  if (value === 2) return 'var(--accent)';
  if (value === 1) return 'var(--accent-soft)';
  return 'var(--bg-surface)';
}
```

## Particles

A `<canvas id="particle-canvas">` positioned fixed behind all content provides subtle animated particles with connection lines. Disabled when `prefers-reduced-motion: reduce`.

## glass-morphism (Removed in v2.2)

Previous versions used `backdrop-filter: blur()` extensively. v2.2 removes glassmorphism in favor of solid dark backgrounds with clean borders — simpler, faster, and more consistent across browsers.
