# Design System — Base

## Style Override Mechanism

This file defines the **base design tokens** shared by all style themes.
Each style theme in `static/fragments/styles/` overrides the color-related
CSS custom properties via `[data-style="..."]` selectors.

**How it works:**
1. The HTML output includes `data-style="sweet-dark"` (or other ID) on `<html>`
2. Base CSS variables are set in `:root` (this file)
3. Style-specific CSS overrides are injected after the base, scoped to `[data-style="..."]`
4. Non-color tokens (spacing, typography, radius) are never overridden

---

## Color Tokens (overridden by styles)

These are the **default values** (neon-blue theme). Each style file overrides them.

| Token | Default | Usage |
|-------|---------|-------|
| `--bg-deep` | `#0a0e17` | Page background |
| `--bg-card` | `#111827` | Card background |
| `--bg-surface` | `#1a1f2e` | Elevated surface |
| `--bg-hover` | `#232a3b` | Hover state |
| `--accent-primary` | `#00f0ff` | Primary accent (buttons, links, active) |
| `--accent-secondary` | `#9d00ff` | Secondary accent (badges, highlights) |
| `--accent-primary-dim` | `#0ea5e9` | Subtle primary (borders, muted) |
| `--accent-secondary-dim` | `#7c3aed` | Subtle secondary |
| `--text-primary` | `#e2e8f0` | Main text |
| `--text-secondary` | `#94a3b8` | Subtitles, metadata |
| `--text-muted` | `#64748b` | Timestamps, disabled |
| `--text-accent` | `#00f0ff` | Links, interactive text |
| `--success` | `#22c55e` | Positive indicators |
| `--warning` | `#f59e0b` | Attention badges |
| `--error` | `#ef4444` | Errors, low values |
| `--glass-bg` | `rgba(17,24,39,0.45)` | Glass card background |
| `--glass-bg-elevated` | `rgba(26,31,46,0.6)` | Elevated glass |
| `--glass-blur` | `blur(20px) saturate(1.2)` | Glass blur |
| `--glass-border` | `1px solid rgba(0,240,255,0.12)` | Glass border |
| `--glass-shadow` | *(see below)* | Glass shadow |
| `--glass-highlight` | *(see below)* | Top highlight gradient |
| `--glow-primary` | `0 0 20px rgba(0,240,255,0.3)` | Primary glow |
| `--glow-secondary` | `0 0 20px rgba(157,0,255,0.3)` | Secondary glow |
| `--heatmap-stops` | *(5 colors)* | Matrix heatmap gradient |
| `--graph-cluster` | *(color array)* | Graph cluster colors |

---

## Non-Color Tokens (shared by all styles)

### Typography

```css
--font-heading: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', monospace;
--font-body: 'Inter', 'Noto Sans SC', -apple-system, BlinkMacSystemFont, sans-serif;
--font-mono: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', monospace;
```

### Font Scale (14px base, 1.25 modular)

| Token | Size | Weight | Usage |
|-------|------|--------|-------|
| `text-xs` | 12px | 400 | Captions, badges, metadata |
| `text-sm` | 14px | 400 | Body default, table cells |
| `text-base` | 16px | 400 | Paragraphs, card body |
| `text-lg` | 20px | 600 | Card titles, section subtitles |
| `text-xl` | 25px | 700 | Section headings |
| `text-2xl` | 31px | 700 | Page title |
| `text-3xl` | 39px | 800 | Hero headline |

### Line Heights

- Headings: `1.2`
- Body: `1.6`
- Code blocks: `1.5`

### Spacing System (4px base)

| Token | Value | Usage |
|-------|-------|-------|
| `space-1` | 4px | Tight gaps |
| `space-2` | 8px | Small gaps |
| `space-3` | 12px | List gaps |
| `space-4` | 16px | Grid gaps |
| `space-6` | 24px | Card padding |
| `space-8` | 32px | Section gaps |
| `space-12` | 48px | Major dividers |
| `space-16` | 64px | Hero padding |
| `space-24` | 96px | Page margins |

### Border and Radius

```css
--radius-sm: 4px;
--radius-md: 8px;
--radius-lg: 12px;
--radius-full: 9999px;
```

---

## Glassmorphism Base Classes

Styles control whether glassmorphism is active via the `--glass-bg` token.
Dark styles use semi-transparent backgrounds + blur. Light styles use solid
backgrounds with subtle shadows instead.

```css
.glass {
  background: var(--glass-bg);
  backdrop-filter: var(--glass-blur);
  -webkit-backdrop-filter: var(--glass-blur);
  border: var(--glass-border);
  border-radius: var(--radius-md);
  box-shadow: var(--glass-shadow);
  position: relative;
  overflow: hidden;
}

.glass::before {
  content: '';
  position: absolute;
  top: 0; left: 20px; right: 20px;
  height: 1px;
  background: var(--glass-highlight);
  pointer-events: none;
}

.glass:hover {
  border-color: var(--accent-primary-dim);
  box-shadow: var(--glass-shadow), var(--glow-primary);
}
```

---

## Heatmap Color Scale

Matrix data uses 3-level encoding to distinguish mention from use:

| Value | Meaning | Color | CSS Variable |
|-------|---------|-------|-------------|
| 0 | No relation | Background | `var(--bg-surface)` |
| 1 | Mention/Compare | Dim accent | `var(--accent-primary-dim)` |
| 2 | Use/Propose | Full accent | `var(--accent-primary)` |

```javascript
function getCellColor(value) {
  switch (value) {
    case 0: return 'var(--bg-surface)';
    case 1: return 'var(--accent-primary-dim)';
    case 2: return 'var(--accent-primary)';
    default: return 'var(--bg-surface)';
  }
}
```

Each style theme's `--accent-primary`, `--accent-primary-dim`, and `--bg-surface`
variables automatically provide the correct colors for that theme.

### Continuous Data Support (Future)

For future use with continuous correlation data (0.0 – 1.0), each style defines
5 heatmap stops. The default (neon-blue):

| Value | Color | Hex |
|-------|-------|-----|
| 0.0 | Deep dark | `#111827` |
| 0.25 | Dim blue | `#0c4a6e` |
| 0.5 | Mid blue | `#0369a1` |
| 0.75 | Bright blue | `#0ea5e9` |
| 1.0 | Neon cyan | `#00f0ff` |

To enable continuous mode, use JavaScript HSL interpolation between stops.

---

## Particle System

Dark styles include a canvas particle background. Light styles disable it.

```css
/* Disabled when style sets --particles: off */
@media (prefers-reduced-motion: reduce) {
  #particle-canvas { display: none; }
}
```

The particle system is defined in `animation-spec.md`. Each style fragment
specifies whether particles are enabled via a `--particles` flag.

---

## CSS Custom Properties Summary

```css
:root {
  /* Backgrounds */
  --bg-deep: #0a0e17;
  --bg-card: #111827;
  --bg-surface: #1a1f2e;
  --bg-hover: #232a3b;

  /* Accents */
  --accent-primary: #00f0ff;
  --accent-secondary: #9d00ff;
  --accent-primary-dim: #0ea5e9;
  --accent-secondary-dim: #7c3aed;

  /* Semantic */
  --success: #22c55e;
  --warning: #f59e0b;
  --error: #ef4444;

  /* Text */
  --text-primary: #e2e8f0;
  --text-secondary: #94a3b8;
  --text-muted: #64748b;
  --text-accent: #00f0ff;

  /* Typography */
  --font-heading: 'JetBrains Mono', 'Fira Code', monospace;
  --font-body: 'Inter', 'Noto Sans SC', sans-serif;
  --font-mono: 'JetBrains Mono', 'Fira Code', monospace;

  /* Spacing */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-6: 24px;
  --space-8: 32px;
  --space-12: 48px;
  --space-16: 64px;
  --space-24: 96px;

  /* Border */
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 12px;

  /* Glassmorphism */
  --glass-bg: rgba(17, 24, 39, 0.45);
  --glass-bg-elevated: rgba(26, 31, 46, 0.6);
  --glass-blur: blur(20px) saturate(1.2);
  --glass-border: 1px solid rgba(0, 240, 255, 0.12);
  --glass-shadow: inset 0 1px 0 0 rgba(255,255,255,0.05),
                   inset 1px 0 0 0 rgba(255,255,255,0.03),
                   0 4px 24px rgba(0,0,0,0.4);
  --glass-highlight: linear-gradient(90deg,
                       transparent, rgba(0,240,255,0.3),
                       rgba(157,0,255,0.2), transparent);

  /* Glows */
  --glow-primary: 0 0 20px rgba(0, 240, 255, 0.3);
  --glow-secondary: 0 0 20px rgba(157, 0, 255, 0.3);

  /* Particles */
  --particles: on;
}
```
