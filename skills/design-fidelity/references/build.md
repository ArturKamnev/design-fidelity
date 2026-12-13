# Building it

## Order

1. Tokens from measurements: colour roles, type scale, spacing, radii, shadows.
2. Skeleton at the reference viewport. Check the geometry with `compare` before styling: a misplaced block makes every colour comparison meaningless.
3. The hardest signature detail, alone, at the reference size. Capture it and run `compare --region … --shot-region …` plus `sample … --vs … --align`. Express glow radii and pads relative to the element (`calc(var(--h) * .13)`) so the detail survives scaling.
4. Remaining surfaces, then type polish, then states.
5. Mobile as a recomposition, not a shrink ([verify](verify.md#mobile)).

## Layer stacking

- Order: background → atmosphere → spill → object → glass/cards → text → texture.
- One element per layer when properties conflict. `filter: blur()` and `mask` on the same element give a hard cut: blur the wrapper, mask the pseudo-element.
- A glow gets its **own** gradient, usually deeper and hue-shifted from the line that casts it, plus `saturate()`. Re-blurring the line's colours gives muddy grey-pink.
- Fade with alpha inside the gradient stops; a single transparent stop leaves a visible cut.
- Clip inner glows with `overflow: hidden` when the reference shows none outside.
- Add 3–8% grain to long dark gradients: it removes banding.
- Every light has a source, and highlights, rims and shadows agree on its direction.

## Choosing the technique

Use the simplest technique that keeps **all** the measured layers:

| Need | Technique |
|---|---|
| gradient outline, glowing edges | stacked masked rings, each padded and blurred differently ([effects](effects.md#gradient-outline-with-inner-glow)) |
| arcs, gauges, ticks, curved text | inline SVG (`pathLength`, `stroke-dasharray`, gradients) |
| glass | `backdrop-filter` + multi-inset rim ([effects](effects.md#glass)) |
| light reacting to pointer or scroll, particles, liquid | canvas 2D or WebGL, only when that behaviour is the point |
| photographic, 3D or material-rich objects | an image ([assets](assets.md)) |
| a product the user rotates | `<model-viewer>` with a glTF, or a frame sequence |

## Fonts

| Looks like | Free candidates |
|---|---|
| Neo-grotesque (Helvetica, SF, Aeonik) | Inter Tight, Inter Display, Geist, Manrope |
| Geometric (Gilroy, Satoshi, Circular) | Outfit, Plus Jakarta Sans, Onest, Urbanist |
| Humanist sans | Work Sans, Source Sans 3, Figtree |
| Narrow high-contrast serif | Instrument Serif, Bodoni Moda, Playfair Display, Prata |
| Soft / old-style serif | Fraunces, Newsreader, Lora, Cormorant |
| Mono | JetBrains Mono, IBM Plex Mono, Geist Mono, DM Mono |
| Pixel | Pixelify Sans, VT323 |

Check Cyrillic and other scripts if the content needs them. Display type usually wants `letter-spacing: -0.02…-0.05em` and `line-height: .85–1.05`. Tune until the overlay of a heading matches its line width within ±5%. Wait for `document.fonts.ready` before capturing.

## Tokens and states

Measured values go into custom properties or the project's token file. States are part of the build: hover, focus-visible, active/selected, disabled, loading, error, empty. When the reference shows only one state, derive the rest from its light logic (selected = brighter, lifted or glowing; pressed = darker or lower) and say that they are derived.

## Extending an existing system

The system is the reference: new work must look as if it had always been there.
- Read the tokens and two or three components first. Note colour roles, type styles, spacing, radii, rules, shadows, motion and signature moves.
- Build from the existing patterns; a new pattern copies the anatomy of its nearest neighbour.
- Every new colour, size or radius uses a token, or adds one in the system's naming scheme. Grep the new CSS for raw hex values, px sizes and font names.
- States follow the system's language. Alignment and rhythm match the neighbours; measure them with bounding boxes, not by eye.

## Motion

Motion has a role: functional (confirms or connects), expressive (brand character, drawing the eye once) or narrative (reveals in steps). Most elements stay still. Pick the simplest mechanism:
- a CSS transition (150–250 ms);
- a CSS scroll-driven animation inside `@supports (animation-timeline: view())`;
- the View Transitions API;
- a motion library (read its current docs first);
- a scrubbed video;
- canvas/WebGL.

Reveals never hide content when JS or the feature fails. `prefers-reduced-motion: reduce` shows final states. Pause infinite loops off-screen. Animate `transform`, `opacity`, `filter` and registered `@property` values. For pointer parallax, read the pointer once per frame, write CSS variables, and lerp (`cur += (target - cur) * .08`).

```css
@property --a { syntax: "<angle>"; inherits: true; initial-value: 0deg; }
@media (prefers-reduced-motion: no-preference) { .spin { animation: spin 10s linear infinite; } }
@keyframes spin { to { --a: 360deg; } }
```

## Technical floor

- Never `transition: all`. Fix overflow at its source: `minmax(0, 1fr)` in grids; `overflow-wrap: anywhere; min-width: 0` on huge headings.
- Visible `:focus-visible` on everything interactive. Targets ≥ 24 px, primary ≥ 44 px.
- Text contrast ≥ 4.5:1 (≥ 3:1 at ≥ 24 px) at the worst spot behind the text.
- Content stays visible without JS. Add `@supports` fallbacks for `backdrop-filter`, `animation-timeline` and `mask-composite`.
