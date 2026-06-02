# Style: Sakura Green (樱花墨绿)

## Color Pair
- Primary: `#FFB7C5` (樱花粉)
- Secondary: `#014421` (墨绿色)
- Background: Dark

## CSS Override

```css
[data-style="sakura-green"] {
  --bg-deep: #0a1410;
  --bg-card: #0e2018;
  --bg-surface: #142a20;
  --bg-hover: #1a3428;
  --accent-primary: #FFB7C5;
  --accent-secondary: #014421;
  --accent-primary-dim: #e09098;
  --accent-secondary-dim: #026030;
  --text-primary: #f0e8ea;
  --text-secondary: #b0c0b8;
  --text-muted: #708878;
  --text-accent: #FFB7C5;
  --glass-bg: rgba(14, 32, 24, 0.5);
  --glass-bg-elevated: rgba(20, 42, 32, 0.65);
  --glass-blur: blur(20px) saturate(1.2);
  --glass-border: 1px solid rgba(255, 183, 197, 0.1);
  --glass-shadow: inset 0 1px 0 0 rgba(255,255,255,0.04),
                   inset 1px 0 0 0 rgba(255,255,255,0.02),
                   0 4px 24px rgba(0,0,0,0.5);
  --glass-highlight: linear-gradient(90deg,
                       transparent, rgba(255,183,197,0.15),
                       rgba(1,68,33,0.1), transparent);
  --glow-primary: 0 0 20px rgba(255, 183, 197, 0.2);
  --glow-secondary: 0 0 20px rgba(1, 68, 33, 0.2);
  --success: #22c55e;
  --warning: #f59e0b;
  --error: #ef4444;
  --particles: on;
}
```

## Heatmap Stops

| Value | Color | Hex |
|-------|-------|-----|
| 0.0 | Deep dark | `#0e2018` |
| 0.25 | Dim green | `#1a4030` |
| 0.5 | Mid green | `#026030` |
| 0.75 | Bright pink | `#e09098` |
| 1.0 | Sakura pink | `#FFB7C5` |

## Graph Cluster Colors

```javascript
['#FFB7C5', '#014421', '#e09098', '#026030', '#ffd0d8', '#038040', '#c07080', '#22c55e']
```
