# Style: Neon Purple (霓虹帝王)

## Color Pair
- Primary: `#7B2CBF` (帝王紫)
- Secondary: `#FFF000` (柠檬黄)
- Background: Dark

## CSS Override

```css
[data-style="neon-purple"] {
  --bg-deep: #0a0a14;
  --bg-card: #12101e;
  --bg-surface: #1a1728;
  --bg-hover: #231f35;
  --accent-primary: #7B2CBF;
  --accent-secondary: #FFF000;
  --accent-primary-dim: #9d4edd;
  --accent-secondary-dim: #d4c800;
  --text-primary: #eae6f0;
  --text-secondary: #b0a8c0;
  --text-muted: #706880;
  --text-accent: #9d4edd;
  --glass-bg: rgba(18, 16, 30, 0.5);
  --glass-bg-elevated: rgba(26, 23, 40, 0.65);
  --glass-blur: blur(20px) saturate(1.2);
  --glass-border: 1px solid rgba(123, 44, 191, 0.12);
  --glass-shadow: inset 0 1px 0 0 rgba(255,255,255,0.04),
                   inset 1px 0 0 0 rgba(255,255,255,0.02),
                   0 4px 24px rgba(0,0,0,0.5);
  --glass-highlight: linear-gradient(90deg,
                       transparent, rgba(123,44,191,0.25),
                       rgba(255,240,0,0.1), transparent);
  --glow-primary: 0 0 20px rgba(123, 44, 191, 0.3);
  --glow-secondary: 0 0 20px rgba(255, 240, 0, 0.15);
  --success: #22c55e;
  --warning: #FFF000;
  --error: #ef4444;
  --particles: on;
}
```

## Heatmap Stops

| Value | Color | Hex |
|-------|-------|-----|
| 0.0 | Deep dark | `#12101e` |
| 0.25 | Dim purple | `#2d1450` |
| 0.5 | Mid purple | `#5a2890` |
| 0.75 | Bright purple | `#7B2CBF` |
| 1.0 | Neon purple | `#9d4edd` |

## Graph Cluster Colors

```javascript
['#7B2CBF', '#9d4edd', '#FFF000', '#c77dff', '#e0aaff', '#d4c800', '#b56cff', '#ffe066']
```
