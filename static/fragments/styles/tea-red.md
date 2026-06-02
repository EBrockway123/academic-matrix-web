# Style: Tea Red (茶花无白)

## Color Pair
- Primary: `#E72D48` (茶花红)
- Secondary: `#F1DDDF` (无白色)
- Background: Light

## CSS Override

```css
[data-style="tea-red"] {
  --bg-deep: #F1DDDF;
  --bg-card: #ffffff;
  --bg-surface: #f8f0f1;
  --bg-hover: #f0e0e2;
  --accent-primary: #E72D48;
  --accent-secondary: #b8203a;
  --accent-primary-dim: #c42840;
  --accent-secondary-dim: #9e1c30;
  --text-primary: #2a1a1e;
  --text-secondary: #6a5058;
  --text-muted: #9a8088;
  --text-accent: #E72D48;
  --glass-bg: rgba(255, 255, 255, 0.85);
  --glass-bg-elevated: rgba(255, 255, 255, 0.95);
  --glass-blur: blur(12px) saturate(1.1);
  --glass-border: 1px solid rgba(231, 45, 72, 0.1);
  --glass-shadow: 0 1px 3px rgba(0,0,0,0.06),
                   0 4px 12px rgba(0,0,0,0.04);
  --glass-highlight: linear-gradient(90deg,
                       transparent, rgba(231,45,72,0.08),
                       rgba(184,32,58,0.05), transparent);
  --glow-primary: 0 0 12px rgba(231, 45, 72, 0.12);
  --glow-secondary: 0 0 12px rgba(184, 32, 58, 0.1);
  --success: #16a34a;
  --warning: #d97706;
  --error: #dc2626;
  --particles: off;
}
```

## Heatmap Stops

| Value | Color | Hex |
|-------|-------|-----|
| 0.0 | Light base | `#ffffff` |
| 0.25 | Dim pink | `#f8d0d6` |
| 0.5 | Mid red | `#e8607a` |
| 0.75 | Bright red | `#E72D48` |
| 1.0 | Deep red | `#b8203a` |

## Graph Cluster Colors

```javascript
['#E72D48', '#b8203a', '#ff5070', '#ff8098', '#c42840', '#9e1c30', '#e06080', '#d04060']
```

## Notes
- Light background: no particle canvas, no glassmorphism blur
- Cards use white background with subtle shadows
- Text is dark on light background
