# Style Guide: Creating New Themes

## How Styles Work

1. `design-system.md` defines base tokens (spacing, typography, radius)
2. Each style file in `static/fragments/styles/` overrides color-related CSS variables
3. The HTML output uses `data-style="..."` on `<html>` to scope overrides
4. Style CSS is injected after base CSS using `[data-style="..."]` selectors

## Creating a New Style

### 1. Choose a Color Pair

Pick a primary color (accent, highlights) and a secondary color (background tone).
Decide if the theme is dark or light.

### 2. Create the Style File

Create `static/fragments/styles/{your-style-id}.md`:

```markdown
# Style: {Name} ({中文名})

## Color Pair
- Primary: `{hex}` ({name})
- Secondary: `{hex}` ({name})
- Background: Dark | Light

## CSS Override

\```css
[data-style="{your-style-id}"] {
  --bg-deep: {background color};
  --bg-card: {card background};
  --bg-surface: {elevated surface};
  --bg-hover: {hover state};
  --accent-primary: {primary color};
  --accent-secondary: {secondary color};
  --accent-primary-dim: {muted primary};
  --accent-secondary-dim: {muted secondary};
  --text-primary: {main text};
  --text-secondary: {subtitle text};
  --text-muted: {disabled text};
  --text-accent: {link text};
  --glass-bg: {glass background};
  --glass-bg-elevated: {elevated glass};
  --glass-blur: {blur value};
  --glass-border: {border};
  --glass-shadow: {shadow};
  --glass-highlight: {top highlight gradient};
  --glow-primary: {primary glow};
  --glow-secondary: {secondary glow};
  --success: {green};
  --warning: {yellow};
  --error: {red};
  --particles: on | off;
}
\```

## Heatmap Stops
...

## Graph Cluster Colors
...
```

### 3. Register in Manifest

Add the new style to `manifest.yaml` under `axes.style.values`:

```yaml
axes:
  style:
    values:
      your-style-id: static/fragments/styles/your-style-id.md
```

### 4. Update SKILL.md

Add the new style to the Quick Reference style table.

## Color Token Reference

| Token | Purpose | Dark Theme | Light Theme |
|-------|---------|-----------|-------------|
| `--bg-deep` | Page background | Dark (#0a0e17 range) | Light (#fafafa range) |
| `--bg-card` | Card background | Slightly lighter than bg-deep | White or near-white |
| `--bg-surface` | Elevated surface | Lighter than bg-card | White |
| `--bg-hover` | Hover state | Lighter than bg-surface | Light gray |
| `--accent-primary` | Main accent | Bright color | Saturated color |
| `--accent-secondary` | Secondary accent | Complementary | Complementary |
| `--text-primary` | Main text | Light (#e2e8f0 range) | Dark (#1a1a2e range) |
| `--text-secondary` | Subtitles | Medium gray | Medium gray |
| `--text-muted` | Disabled | Darker gray | Lighter gray |
| `--glass-bg` | Glass background | Semi-transparent dark | Semi-transparent white |
| `--glass-blur` | Blur effect | `blur(20px) saturate(1.2)` | `blur(12px) saturate(1.1)` or `none` |
| `--particles` | Particle canvas | `on` | `off` |

## Light Theme Notes

For light themes:
- Set `--glass-bg` to `rgba(255,255,255,0.85)` (not transparent)
- Set `--glass-blur` to `blur(12px)` (less blur)
- Set `--glass-shadow` to subtle `0 1px 3px rgba(0,0,0,0.06)`
- Set `--glass-highlight` to `none` or very subtle
- Set `--particles` to `off` (particles look bad on light backgrounds)
- Use darker text colors for contrast (WCAG AA: 4.5:1 minimum)

## Heatmap Stops

Each style defines 5 stops for the matrix heatmap gradient:
- Stop 0: empty cell color (matches bg-card)
- Stop 0.25: low value
- Stop 0.5: mid value
- Stop 0.75: high value
- Stop 1.0: max value (matches accent-primary)

## Graph Cluster Colors

Define 8+ colors for graph clusters. Use the primary and secondary colors
as the first two, then derive complementary/analagous colors.
