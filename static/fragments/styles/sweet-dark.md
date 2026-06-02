# Style: Sweet Dark (炭黑甜酷)

## Color Pair
- Primary: `#E6397C` (甜酷粉)
- Secondary: `#1A1A1D` (炭黑)
- Background: Dark

## CSS Override

```css
[data-style="sweet-dark"] {
  --bg-deep: #1A1A1D;
  --bg-card: #222225;
  --bg-surface: #2a2a2e;
  --bg-hover: #333338;
  --accent-primary: #E6397C;
  --accent-secondary: #ff6b9d;
  --accent-primary-dim: #c42860;
  --accent-secondary-dim: #b84d73;
  --text-primary: #f0e6ea;
  --text-secondary: #b8a0aa;
  --text-muted: #806874;
  --text-accent: #E6397C;
  --glass-bg: rgba(26, 26, 29, 0.5);
  --glass-bg-elevated: rgba(34, 34, 37, 0.65);
  --glass-blur: blur(20px) saturate(1.2);
  --glass-border: 1px solid rgba(230, 57, 124, 0.12);
  --glass-shadow: inset 0 1px 0 0 rgba(255,255,255,0.04),
                   inset 1px 0 0 0 rgba(255,255,255,0.02),
                   0 4px 24px rgba(0,0,0,0.5);
  --glass-highlight: linear-gradient(90deg,
                       transparent, rgba(230,57,124,0.25),
                       rgba(255,107,157,0.15), transparent);
  --glow-primary: 0 0 20px rgba(230, 57, 124, 0.3);
  --glow-secondary: 0 0 20px rgba(255, 107, 157, 0.2);
  --success: #22c55e;
  --warning: #f59e0b;
  --error: #ef4444;
  --particles: on;
}
```

## Heatmap Stops

| Value | Color | Hex |
|-------|-------|-----|
| 0.0 | Deep dark | `#222225` |
| 0.25 | Dim pink | `#5c1a3a` |
| 0.5 | Mid pink | `#9e2b5e` |
| 0.75 | Bright pink | `#d44080` |
| 1.0 | Sweet pink | `#E6397C` |

## Graph Cluster Colors

```javascript
['#E6397C', '#ff6b9d', '#ff9db8', '#ffb8cb', '#c42860', '#9e2b5e', '#ff4080', '#d46ea0']
```
