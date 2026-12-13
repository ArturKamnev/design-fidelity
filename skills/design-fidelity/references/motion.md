# Motion

## Roles

| Role | Job | Examples |
|---|---|---|
| Functional | confirm an action, connect two states | expand, toggle, toast, selected state |
| Expressive | carry the brand's character, draw the eye once | slow glow drift, rotating outline, flicker of a flame |
| Narrative | reveal content in steps | scroll story, scrubbed video, step-by-step diagram |

A calm, static page with crisp state changes is a valid choice. Motion that only decorates gets removed.

## Choose the simplest mechanism that works

1. **CSS transitions** — hover, focus, open/close: 150–250 ms, `cubic-bezier(.2,.8,.2,1)`.
2. **CSS scroll-driven animations** (`animation-timeline: view()/scroll()`) — reveals, parallax, progress. Wrap in `@supports (animation-timeline: view())` so content is visible without support.
3. **View Transitions API** — view or page swaps, card → detail morphs.
4. **A motion library** (Motion, GSAP + ScrollTrigger) — pinning, long sequences, several objects in sync. Read the library's current docs first.
5. **Scrubbed video or frame sequence** — "detail → whole" product stories: sticky stage, `currentTime = progress * duration` in `requestAnimationFrame`, frequent keyframes in the encode.
6. **Canvas / WebGL** — only when the object reacts to pointer or scroll and that reaction is the point.

## Rules

- Assign motion by role; most elements stay still. No identical fade-up on every block.
- Reveals never hide content when JS or the feature fails: set the hidden start state only when supported.
- Scroll stories: storyboard 0 / 25 / 50 / 75 / 100 %, one progress source, test reverse and fast scrolling. No scroll hijacking.
- `prefers-reduced-motion: reduce` removes movement, scale, parallax and autoplay, and shows final states.
- Pause infinite animations off-screen (IntersectionObserver) and under reduced motion.
- Animate `transform`, `opacity`, `filter`, custom properties registered with `@property`.

## Snippets

```css
@supports (animation-timeline: view()) {
  @media (prefers-reduced-motion: no-preference) {
    .reveal { animation: rise linear both; animation-timeline: view(); animation-range: entry 10% cover 30%; }
  }
}
@keyframes rise { from { opacity: 0; translate: 0 24px; } }

@property --a { syntax: "<angle>"; inherits: true; initial-value: 0deg; }
@media (prefers-reduced-motion: no-preference) { .spin { animation: spin 10s linear infinite; } }
@keyframes spin { to { --a: 360deg; } }
```

Pointer parallax and tilt: read the pointer once per frame in `requestAnimationFrame`, write CSS variables (`--px`, `--py`), and let CSS do the transforms. Lerp toward the target (`cur += (target - cur) * .08`) for weight.

## Verification

See [verification §6](verification.md#6-motion): start/middle/end frames or a recording, interruption, reverse, resize, reduced motion, console.
