# Style: Lime Pink (青柠芭乐)

## Color Pair
- Primary: `#ACFE6C` (青柠绿)
- Secondary: `#FF449E` (芭乐粉)
- Background: Dark

## CSS Override

```css
[data-style="lime-pink"] {
  --bg-deep: #0a0e0a;
  --bg-card: #101810;
  --bg-surface: #182018;
  --bg-hover: #202a20;
  --accent-primary: #ACFE6C;
  --accent-secondary: #FF449E;
  --accent-primary-dim: #8ad44a;
  --accent-secondary-dim: #d4387e;
  --text-primary: #e6f0e6;
  --text-secondary: #a8c0a8;
  --text-muted: #688068;
  --text-accent: #ACFE6C;
  --glass-bg: rgba(16, 24, 16, 0.5);
  --glass-bg-elevated: rgba(24, 32, 24, 0.65);
  --glass-blur: blur(20px) saturate(1.2);
  --glass-border: 1px solid rgba(172, 254, 108, 0.12);
  --glass-shadow: inset 0 1px 0 0 rgba(255,255,255,0.04),
                   inset 1px 0 0 0 rgba(255,255,255,0.02),
                   0 4px 24px rgba(0,0,0,0.5);
  --glass-highlight: linear-gradient(90deg,
                       transparent, rgba(172,254,108,0.25),
                       rgba(255,68,158,0.15), transparent);
  --glow-primary: 0 0 20px rgba(172, 254, 108, 0.3);
  --glow-secondary: 0 0 20px rgba(255, 68, 158, 0.2);
  --success: #ACFE6C;
  --warning: #f59e0b;
  --error: #FF449E;
  --particles: on;
}
```

## Heatmap Stops

| Value | Color | Hex |
|-------|-------|-----|
| 0.0 | Deep dark | `#101810` |
| 0.25 | Dim green | `#1a3a1a` |
| 0.5 | Mid green | `#4a8a3a` |
| 0.75 | Bright green | `#80d050` |
| 1.0 | Lime green | `#ACFE6C` |

## Graph Cluster Colors

```javascript
['#ACFE6C', '#FF449E', '#80d050', '#ff6bb5', '#c8ff8a', '#ff90c8', '#5ac030', '#d4387e']
```
