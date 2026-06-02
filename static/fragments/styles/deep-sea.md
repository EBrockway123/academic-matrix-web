# Style: Deep Sea (深海柔白)

## Color Pair
- Primary: `#122E8A` (深海蓝)
- Secondary: `#F5EFEA` (柔奶白)
- Background: Dark

## CSS Override

```css
[data-style="deep-sea"] {
  --bg-deep: #0a1020;
  --bg-card: #0f1830;
  --bg-surface: #142040;
  --bg-hover: #1a2850;
  --accent-primary: #F5EFEA;
  --accent-secondary: #3b5cc8;
  --accent-primary-dim: #d0c8c0;
  --accent-secondary-dim: #2a4490;
  --text-primary: #F5EFEA;
  --text-secondary: #b0b8c8;
  --text-muted: #7080a0;
  --text-accent: #F5EFEA;
  --glass-bg: rgba(15, 24, 48, 0.5);
  --glass-bg-elevated: rgba(20, 32, 64, 0.65);
  --glass-blur: blur(20px) saturate(1.2);
  --glass-border: 1px solid rgba(245, 239, 234, 0.08);
  --glass-shadow: inset 0 1px 0 0 rgba(255,255,255,0.03),
                   inset 1px 0 0 0 rgba(255,255,255,0.01),
                   0 4px 24px rgba(0,0,0,0.5);
  --glass-highlight: linear-gradient(90deg,
                       transparent, rgba(245,239,234,0.15),
                       rgba(59,92,200,0.1), transparent);
  --glow-primary: 0 0 20px rgba(245, 239, 234, 0.15);
  --glow-secondary: 0 0 20px rgba(59, 92, 200, 0.2);
  --success: #22c55e;
  --warning: #f59e0b;
  --error: #ef4444;
  --particles: on;
}
```

## Heatmap Stops

| Value | Color | Hex |
|-------|-------|-----|
| 0.0 | Deep dark | `#0f1830` |
| 0.25 | Dim navy | `#1a2d5a` |
| 0.5 | Mid blue | `#2a4490` |
| 0.75 | Bright blue | `#3b5cc8` |
| 1.0 | Sea blue | `#122E8A` |

## Graph Cluster Colors

```javascript
['#122E8A', '#3b5cc8', '#F5EFEA', '#5a7ae0', '#8090f0', '#2a4490', '#6080d0', '#a0b0f0']
```
