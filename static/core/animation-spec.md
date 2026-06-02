# Animation Specification

## Background Particle System

A canvas-based floating particle effect that creates an ambient sci-fi atmosphere.

### Implementation

```javascript
// Particle system configuration
const PARTICLE_CONFIG = {
  count: 50,           // particles per viewport area
  minSize: 1,
  maxSize: 3,
  color: 'rgba(0, 212, 255, 0.15)',
  speed: 0.3,          // pixels per frame (at 60fps)
  opacityMin: 0.05,
  opacityMax: 0.2,
  connectionDistance: 120, // draw lines between nearby particles
  connectionOpacity: 0.05,
};
```

### Delta-Time Animation (Frame-Rate Independent)

**All animations MUST use delta-time** to ensure consistent behavior across different
display refresh rates (60Hz, 120Hz, 144Hz, etc.).

```javascript
// Particle animation loop with delta-time
let lastTime = 0;

function animateParticles(timestamp) {
  // Delta-time normalized to 60fps (16.67ms per frame)
  const delta = lastTime ? (timestamp - lastTime) / 16.67 : 1;
  lastTime = timestamp;

  // Skip if delta is too large (tab was inactive)
  if (delta > 10) {
    requestAnimationFrame(animateParticles);
    return;
  }

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  for (const particle of particles) {
    // Apply delta-time to movement
    particle.x += particle.vx * PARTICLE_CONFIG.speed * delta;
    particle.y += particle.vy * PARTICLE_CONFIG.speed * delta;

    // Wrap around edges
    if (particle.x < 0) particle.x = canvas.width;
    if (particle.x > canvas.width) particle.x = 0;
    if (particle.y < 0) particle.y = canvas.height;
    if (particle.y > canvas.height) particle.y = 0;

    // Opacity oscillation (also delta-time aware)
    particle.opacityPhase += 0.02 * delta;
    particle.opacity = PARTICLE_CONFIG.opacityMin +
      (PARTICLE_CONFIG.opacityMax - PARTICLE_CONFIG.opacityMin) *
      (0.5 + 0.5 * Math.sin(particle.opacityPhase));

    // Draw particle
    ctx.beginPath();
    ctx.arc(particle.x, particle.y, particle.size, 0, Math.PI * 2);
    ctx.fillStyle = PARTICLE_CONFIG.color.replace('0.15', particle.opacity);
    ctx.fill();
  }

  // Connection lines
  for (let i = 0; i < particles.length; i++) {
    for (let j = i + 1; j < particles.length; j++) {
      const dx = particles[i].x - particles[j].x;
      const dy = particles[i].y - particles[j].y;
      const dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < PARTICLE_CONFIG.connectionDistance) {
        const alpha = PARTICLE_CONFIG.connectionOpacity * (1 - dist / PARTICLE_CONFIG.connectionDistance);
        ctx.beginPath();
        ctx.moveTo(particles[i].x, particles[i].y);
        ctx.lineTo(particles[j].x, particles[j].y);
        ctx.strokeStyle = `rgba(0, 212, 255, ${alpha})`;
        ctx.lineWidth = 0.5;
        ctx.stroke();
      }
    }
  }

  requestAnimationFrame(animateParticles);
}
```

### Behavior

- Particles float slowly in random directions
- Each particle oscillates opacity between `opacityMin` and `opacityMax`
- When two particles are within `connectionDistance`, draw a faint line between them
- Particles wrap around viewport edges (no disappearing)
- Canvas sits behind all content (`position: fixed; z-index: 0; pointer-events: none`)

### Reduced Motion

When `prefers-reduced-motion: reduce` is active:
- Disable the particle canvas entirely
- Set `display: none` on the canvas element

---

## Glow Effects

### Neon Glow on Active Elements

```css
/* Active/selected state */
.active-glow {
  box-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
  transition: box-shadow 0.3s ease;
}
```

### Pulse Animation (New/Recommended Items)

```css
@keyframes pulse-glow {
  0%, 100% { box-shadow: 0 0 10px rgba(0, 212, 255, 0.2); }
  50% { box-shadow: 0 0 25px rgba(0, 212, 255, 0.4); }
}

.pulse {
  animation: pulse-glow 2s ease-in-out infinite;
}
```

### Matrix Cell Hover Glow

```css
.matrix-cell {
  transition: background-color 0.15s ease, box-shadow 0.15s ease;
}

.matrix-cell:hover {
  box-shadow: inset 0 0 10px rgba(0, 212, 255, 0.2);
}
```

---

## Transitions

### Card Appear (Staggered Fade-In)

```css
@keyframes card-enter {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.paper-card {
  animation: card-enter 0.3s ease-out forwards;
  opacity: 0;
}

/* Stagger: JS sets animation-delay per card */
/* card.style.animationDelay = `${index * 0.05}s`; */
```

- Duration: 300ms
- Delay between cards: 50ms
- Direction: fade in from bottom (translateY 20px → 0)

### Tab / Filter Switch

```css
.tab-content {
  transition: opacity 0.2s ease;
}

.tab-content.hidden {
  opacity: 0;
  pointer-events: none;
  position: absolute;
}
```

- Crossfade: 200ms
- Old content fades out, new content fades in

### Matrix Cell Hover

```css
.matrix-cell {
  transition: background-color 0.15s ease;
}
```

- Background color transition: 150ms
- Tooltip appear: 200ms fade-in (see interaction-patterns.md)

### Detail Panel Slide-In

```css
@keyframes panel-slide-in {
  from { transform: translateX(100%); }
  to { transform: translateX(0); }
}

.detail-panel {
  animation: panel-slide-in 0.25s ease-out;
}
```

- Slide from right: 250ms ease-out
- Overlay backdrop fades in simultaneously (150ms)

---

## Micro-Interactions

### Matrix Cell Click → Detail Panel

1. Cell receives click event
2. Cell gets `active` class (neon glow)
3. Detail panel slides in from right with matching papers
4. Overlay backdrop appears behind panel
5. Click outside or press Escape closes panel

### Tag Click → Filter

1. Tag receives click event
2. Tag gets `active` class (purple background)
3. Card grid filters: non-matching cards fade out (200ms)
4. Matching cards re-layout with CSS Grid auto-placement
5. Click same tag again to clear filter

### Search Input

1. User types in search field
2. Debounce 300ms
3. Filter cards by title/abstract/method/dataset match
4. Results fade in (staggered, 50ms delay)
5. Empty state shown if no matches

### Sort Control

1. User selects sort option from dropdown
2. Cards exit with fade-out (150ms)
3. JS reorders DOM elements
4. Cards enter with staggered fade-in (300ms, 50ms stagger)

---

## Summary Expand/Collapse

**Important:** Do NOT use the `hidden` attribute for expandable content with CSS
animations. The `hidden` attribute sets `display: none` immediately, which skips
any CSS animation/transition. Use `classList.toggle()` with `style.display` instead.

```javascript
// CORRECT: Use classList + display toggle
function toggleSummary(button) {
  const summary = button.nextElementSibling;
  const isOpen = summary.classList.contains('open');

  if (isOpen) {
    summary.classList.remove('open');
    // Wait for animation to finish before hiding
    summary.addEventListener('animationend', () => {
      summary.style.display = 'none';
    }, { once: true });
  } else {
    summary.style.display = 'block';
    // Force reflow before adding animation class
    summary.offsetHeight;
    summary.classList.add('open');
  }
}
```

```css
@keyframes summary-expand {
  from { opacity: 0; max-height: 0; }
  to { opacity: 1; max-height: 500px; }
}

@keyframes summary-collapse {
  from { opacity: 1; max-height: 500px; }
  to { opacity: 0; max-height: 0; }
}

.card-summary {
  overflow: hidden;
  display: none;  /* hidden by default */
}

.card-summary.open {
  animation: summary-expand 0.2s ease-out forwards;
}

.card-summary.closing {
  animation: summary-collapse 0.2s ease-out forwards;
}
```

---

## Reduced Motion

All animations respect `prefers-reduced-motion: reduce`:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }

  .particle-canvas {
    display: none;
  }

  .pulse {
    animation: none;
  }
}
```

When reduced motion is active:
- No particle background
- No pulse animations
- All transitions are instant (0.01ms)
- Card appear is instant (no stagger)
- Panel slide-in is instant

---

## Graph Animations

### Graph Node Hover

When hovering a node, it scales up and connected edges brighten:

```javascript
function highlightNode(node) {
  // Enlarge hovered node
  node._originalSize = node.size;
  node.size = node.size * 1.3;

  // Brighten connected edges
  edges.forEach(e => {
    if (e.sourceNode === node || e.targetNode === node) {
      e._highlighted = true;
    }
  });
}

function clearHighlight() {
  nodes.forEach(n => { if (n._originalSize) { n.size = n._originalSize; delete n._originalSize; } });
  edges.forEach(e => { delete e._highlighted; });
}
```

### Graph Zoom/Pan

Smooth zoom and pan via transform matrix:

```javascript
// Zoom: mouse wheel → scale factor
// Pan: middle-click drag → translate
// Both update transform object and trigger redraw
```

No CSS transitions — canvas redraws each frame for smooth interaction.

### Tab Switch

```css
@keyframes tab-fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

.tab-panel.active {
  animation: tab-fade-in 0.2s ease-out;
}
```
