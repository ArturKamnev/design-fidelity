# Reproducing a design in code

## Contents
1. Build order
2. Isolate the signature detail
3. Layer stacking rules
4. Choosing the technique
5. Fonts
6. Tokens and states
7. Images and renders
8. Technical floor

## 1. Build order

1. Tokens from measurements (colour roles, type scale, spacing, radii, shadows).
2. Page/component skeleton at the reference viewport; check proportions with an overlay (`compare`) *before* styling details. Geometry first: a misplaced block makes every colour comparison meaningless.
3. The hardest signature detail, alone (§2).
4. The remaining surfaces, then type polish, then states.
5. Responsive recomposition (not shrinking: see [verification](verification.md#mobile)).

## 2. Isolate the signature detail

Build the detail on a test page or a clearly separated block, at the reference size. Capture it, then:
```
refkit compare REF SHOT --region <ref box> --shot-region <build box>
refkit sample REF <line across the edge> --n 15 --radius 0 --vs SHOT
```
Line coordinates are fractions of each image; when the two frames differ in size, crop both to the same box first (`crop … -o`) and sample the crops. Fix the missing layer before reusing the detail anywhere. A detail that passes at the wrong size will fail when it is scaled: express glow radii and pads relative to the element (`calc(var(--h) * .13)`).

## 3. Layer stacking rules

- Order: background → atmosphere → spill → object → glass/cards → text → texture.
- One element per layer when properties conflict. `filter: blur()` and `mask` on the same element produce a hard cut (the mask clips what blur spread). Blur the wrapper, mask the pseudo-element.
- Glows use their **own** gradient, usually deeper and shifted in hue from the line that casts them, plus `saturate()`. Re-using the outline colours, blurred, gives a muddy grey-pink.
- Fade with alpha inside gradient stops, not with a single transparent stop (that creates a visible cut).
- Clip inner glows with `overflow: hidden` when the reference shows none outside.
- Add 3–8% grain on long dark gradients: it removes banding and reads as material.
- Every light has a source. Highlights, rims and shadows agree on direction.

## 4. Choosing the technique

Use the simplest technique that reproduces **all** measured layers:

| Need | Technique |
|---|---|
| gradient outline, glowing edges | stacked rings: `conic-/linear-gradient` + `mask-composite: exclude`, each ring padded and blurred differently ([effects](effects.md#gradient-outline-with-inner-glow)) |
| arcs, gauges, ticks, curved text | inline SVG (`pathLength`, `stroke-dasharray`, gradients) |
| glass | `backdrop-filter` + multi-inset rim ([effects](effects.md#glass)) |
| complex light reacting to pointer/scroll, particles, liquid | canvas 2D or WebGL; only when the behaviour is the point |
| photographic, 3D, material-rich objects | an image ([assets](assets.md)) |
| rotating product the user controls | `<model-viewer>` with a glTF, or a frame sequence |

Recipes: [effects](effects.md). Movement: [motion](motion.md).

## 5. Fonts

| Class (looks like) | Free candidates |
|---|---|
| Neo-grotesque (Helvetica, SF, Aeonik) | Inter Tight, Inter Display, Geist, Manrope |
| Geometric (Gilroy, Satoshi, Circular) | Outfit, Plus Jakarta Sans, Onest, Urbanist |
| Humanist sans | Work Sans, Source Sans 3, Figtree |
| Narrow high-contrast serif (posters) | Instrument Serif, Bodoni Moda, Playfair Display, Prata |
| Soft / old-style serif | Fraunces, Newsreader, Lora, Cormorant |
| Mono | JetBrains Mono, IBM Plex Mono, Geist Mono, DM Mono |
| Pixel | Pixelify Sans, VT323 |

Check Cyrillic, Greek or other scripts if the content needs them. Large display type usually wants `letter-spacing: -0.02…-0.05em` and `line-height: .85–1.05`. Wait for fonts before capturing (`document.fonts.ready`).

## 6. Tokens and states

Put measured values in custom properties (`:root` or the project's token file). States are part of the reproduction: hover, focus-visible, active/selected, disabled, loading, error, empty. When the reference shows only one state, derive the others from its light logic (selected = brighter, lifted, glowing; pressed = darker, lower) and say they are derived.

## 7. Images and renders

Photos, realistic 3D objects, product renders and illustrated scenes are images: run the asset gate ([assets §1](assets.md#1-the-asset-gate)). When reproducing a reference that contains such an image and nobody can generate one, say so in the Brief and report it as an open **loss**, rather than drawing a stand-in.

## 8. Technical floor

- Animate `transform`, `opacity`, `filter`; never `transition: all`.
- Fix overflow at its source; images in grids need `minmax(0, 1fr)`, huge headings `overflow-wrap: anywhere; min-width: 0`.
- Visible `:focus-visible` on everything interactive; targets ≥ 24 px (primary ≥ 44 px).
- Text contrast ≥ 4.5:1 (≥ 3:1 for ≥ 24 px) measured on the worst pixel behind the text.
- Respect `prefers-reduced-motion`; content visible without JS.
- `@supports` fallbacks for `backdrop-filter`, `animation-timeline`, `mask-composite`.
