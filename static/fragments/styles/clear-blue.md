# Style: Clear Blue (清水捣蓝)

## Color Pair
- Primary: `#91CFD5` (清水蓝)
- Secondary: `#113056` (捣蓝色)
- Background: Dark

## CSS Override

```css
[data-style="clear-blue"] {
  --bg-deep: #0a1520;
  --bg-card: #0e1e30;
  --bg-surface: #142840;
  --bg-hover: #1a3050;
  --accent-primary: #91CFD5;
  --accent-secondary: #113056;
  --accent-primary-dim: #70b0b8;
  --accent-secondary-dim: #0c2440;
  --text-primary: #e0f0f2;
  --text-secondary: #a0c0c8;
  --text-muted: #608898;
  --text-accent: #91CFD5;
  --glass-bg: rgba(14, 30, 48, 0.5);
  --glass-bg-elevated: rgba(20, 40, 64, 0.65);
  --glass-blur: blur(20px) saturate(1.2);
  --glass-border: 1px solid rgba(145, 207, 213, 0.12);
  --glass-shadow: inset 0 1px 0 0 rgba(255,255,255,0.04),
                   inset 1px 0 0 0 rgba(255,255,255,0.02),
                   0 4px 24px rgba(0,0,0,0.5);
  --glass-highlight: linear-gradient(90deg,
                       transparent, rgba(145,207,213,0.2),
                       rgba(17,48,86,0.15), transparent);
  --glow-primary: 0 0 20px rgba(145, 207, 213, 0.25);
  --glow-secondary: 0 0 20px rgba(17, 48, 86, 0.2);
  --success: #22c55e;
  --warning: #f59e0b;
  --error: #ef4444;
  --particles: on;
}
```

## Heatmap Stops

| Value | Color | Hex |
|-------|-------|-----|
| 0.0 | Deep dark | `#0e1e30` |
| 0.25 | Dim teal | `#1a4050` |
| 0.5 | Mid teal | `#3a7880` |
| 0.75 | Bright teal | `#70b0b8` |
| 1.0 | Clear blue | `#91CFD5` |

## Graph Cluster Colors

```javascript
['#91CFD5', '#113056', '#70b0b8', '#2a5080', '#b0e0e8', '#1a4060', '#50a0b0', '#0c2440']
```
