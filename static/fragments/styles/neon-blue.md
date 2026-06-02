# Style: Neon Blue (霓虹电光)

## Color Pair
- Primary: `#00F0FF` (霓虹蓝)
- Secondary: `#9D00FF` (电光紫)
- Background: Dark

## CSS Override

```css
[data-style="neon-blue"] {
  --bg-deep: #0a0e17;
  --bg-card: #111827;
  --bg-surface: #1a1f2e;
  --bg-hover: #232a3b;
  --accent-primary: #00F0FF;
  --accent-secondary: #9D00FF;
  --accent-primary-dim: #0ea5e9;
  --accent-secondary-dim: #7c3aed;
  --text-primary: #e2e8f0;
  --text-secondary: #94a3b8;
  --text-muted: #64748b;
  --text-accent: #00F0FF;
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
  --glow-primary: 0 0 20px rgba(0, 240, 255, 0.3);
  --glow-secondary: 0 0 20px rgba(157, 0, 255, 0.3);
  --success: #22c55e;
  --warning: #f59e0b;
  --error: #ef4444;
  --particles: on;
}
```

## Heatmap Stops

| Value | Color | Hex |
|-------|-------|-----|
| 0.0 | Deep dark | `#111827` |
| 0.25 | Dim blue | `#0c4a6e` |
| 0.5 | Mid blue | `#0369a1` |
| 0.75 | Bright blue | `#0ea5e9` |
| 1.0 | Neon cyan | `#00F0FF` |

## Graph Cluster Colors

```javascript
['#00F0FF', '#9D00FF', '#0ea5e9', '#c084fc', '#22d3ee', '#a78bfa', '#06b6d4', '#7c3aed']
```
