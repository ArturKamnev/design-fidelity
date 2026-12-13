# Effects recipes

Read only the section you need. Every number here is a **starting point**: replace colours, sizes, blurs and opacities with values measured from your reference (`crop`, `palette`, `sample` across edges). Each recipe is the simplest technique that keeps all the layers; dropping a layer to simplify the code is what makes results look cheap.

## Contents
- Gradient outline with inner glow
- Glass
- Layered shadow and rim light
- Surface lit from a source
- Glow of the active element
- Progress ring and arc
- Grain
- Mesh gradient and haze
- Per-line heading treatment
- One grade for all photos
- Text on a photo without a box
- Photo that flows into a colour
- Hotspots and callouts

## Gradient outline with inner glow

Not a border: **four light layers** — thin stroke → faint halo of the stroke → saturated colour pressed against the inside of the edge → wide haze in deeper tones fading into the fill. One blurred ring of the stroke colours gives a "rainbow border" with muddy pink haze.

```html
<div class="glow-field">
  <span class="l haze" aria-hidden="true"></span><span class="l bloom" aria-hidden="true"></span>
  <span class="l halo" aria-hidden="true"></span><span class="l stroke" aria-hidden="true"></span>
  <!-- content: position: relative -->
</div>
```
```css
.glow-field {
  --h: 120px;                                         /* element height: scale pads/blurs from it */
  /* stroke colours around the perimeter; alpha inside stops fades a side out gradually */
  --ring: conic-gradient(from var(--a, 0deg) at calc(var(--h) / 2) 50%,
          #4a7fe0, #8a5cc8 90deg, #e2585f 170deg, #f3a73b 220deg, #49a86a 300deg, #4a7fe000 340deg, #4a7fe0);
  /* haze: its OWN gradient, deeper and hue-shifted from the stroke */
  --haze: conic-gradient(from var(--a, 0deg) at calc(var(--h) / 2) 50%,
          #2c3f8a, #55308a 90deg, #8c2436 170deg, #9a5214 220deg, #1f6a3a 300deg, #1f6a3a00 340deg, #2c3f8a);
  position: relative; height: var(--h); border-radius: 999px; background: #111219;
  overflow: hidden; isolation: isolate;               /* no glow outside if the reference has none */
}
/* each layer = a ring of width --pad, blurred by --blur. Blur on the wrapper, mask on ::before
   (blur + mask on the same element = hard cut) */
.glow-field .l { position: absolute; inset: 0; border-radius: inherit; pointer-events: none;
  filter: blur(var(--blur, 0)) saturate(var(--sat, 1)); opacity: var(--o, 1); }
.glow-field .l::before { content: ""; position: absolute; inset: 0; border-radius: inherit;
  background: var(--ring); padding: var(--pad);
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor; mask-composite: exclude; }
.l.haze::before, .l.bloom::before { background: var(--haze); }
.l.haze   { --pad: calc(var(--h) * .13); --blur: calc(var(--h) * .08); --o: .45; --sat: 1.2; }
.l.bloom  { --pad: calc(var(--h) * .035); --blur: calc(var(--h) * .03); --o: .45; --sat: 1.3; }
.l.halo   { --pad: 5px; --blur: 2px; --o: .15; --sat: 2; }   /* keep weak or the edge turns grey */
.l.stroke { --pad: max(2px, calc(var(--h) * .008)); --blur: .3px; }
```
Rotate: `@property --a { syntax: "<angle>"; inherits: true; initial-value: 0deg; }` and animate `--a` under `prefers-reduced-motion: no-preference`.
Check: `sample` a line from the edge inward on both images: the peak must sit just inside the stroke, and the haze must reach the same depth (often 25–35% of the height) in the same tone.

## Glass

Glass only reads when there is colour or an image behind it. On an empty background it is just a translucent rectangle — add the light source first.

```css
.glass {
  --tint: 255 255 255; --a: .14;
  background: rgb(var(--tint) / var(--a));
  backdrop-filter: blur(20px) saturate(1.4); -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border-radius: 16px;
  box-shadow: inset 0 1.5px 1px rgb(255 255 255 / .75),   /* rim lit from above */
              inset 0 -1.5px 2px rgb(255 255 255 / .4),   /* softer lower rim */
              inset 0 0 0 1px rgb(255 255 255 / .18),     /* hairline */
              inset 0 0 5px 1px rgb(255 255 255 / .3),    /* frost along the edge */
              0 10px 30px -10px rgb(0 0 0 / .35);
}
.glass--dark { --tint: 2 7 13; --a: .55; backdrop-filter: blur(34px) saturate(1.6); }
@supports not (backdrop-filter: blur(1px)) { .glass { --a: .7; } }
```
Empty-looking glass in the comparison → lower `--a`. Thin rim → raise the frost spread. Max 3–4 glass layers per screen.

## Layered shadow and rim light

One shadow looks flat; real shadows are a tight contact shadow plus growing ambient ones.
```css
.lift { box-shadow: 0 1px 1px #0000000f, 0 2px 4px #0000000f, 0 8px 16px #00000014, 0 24px 48px -8px #00000029; }
.slab { background: linear-gradient(#393b35, #060603);          /* lighter top = light from above */
        border: 1px solid #ffffff14; box-shadow: inset 0 1px 0 #ffffff26, 0 20px 40px -10px #0000008c; }
```
Tint shadows toward the background hue on coloured backgrounds.

## Surface lit from a source

```css
.panel { background: radial-gradient(120% 60% at 50% 0%, #ffffff1f, transparent 60%), #161616;
         border: 1px solid transparent; border-top-color: #ffffff26; }
```
Move the gradient's centre to where the reference's light comes from; sample top vs bottom of the surface for the real difference.

## Glow of the active element

```css
.item[aria-current="page"] { background: linear-gradient(90deg, #282629, #3f36b2); border-radius: 10px; position: relative; }
.item[aria-current="page"]::after { content: ""; position: absolute; right: 0; inset-block: 20%; width: 3px; border-radius: 2px;
  background: #5b4cff; box-shadow: 0 0 12px #5b4cff, 0 0 2px #fff8; }
.cta-glow { background: linear-gradient(#483bda, #3c2bf4); box-shadow: inset 0 1px 0 #ffffff40, 0 8px 24px -6px #3c2bf4aa; }
```

## Progress ring and arc

SVG gives round caps and gradients along the stroke; `conic-gradient` is simpler but has flat ends.
```html
<svg viewBox="0 0 36 36" role="img" aria-label="67%">
  <circle cx="18" cy="18" r="15.5" pathLength="100" fill="none" stroke="#20fa9d22" stroke-width="3"/>
  <circle cx="18" cy="18" r="15.5" pathLength="100" fill="none" stroke="#20fa9d" stroke-width="3"
          stroke-linecap="round" stroke-dasharray="67 100" transform="rotate(-90 18 18)"/>
</svg>
```
A glowing arc is the stroke **plus** a blurred copy (a second stroke with `filter: blur()` or a masked conic glow behind it) **plus** a thin bright core if the reference shows one. Partial arcs (gauges): `stroke-dasharray="<arc> <full>"` and rotate to the start angle.

## Grain

Removes banding on long gradients and reads as material.
```css
.grain::after { content: ""; position: absolute; inset: 0; pointer-events: none; opacity: .08; mix-blend-mode: overlay;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E"); }
```
Strength 0.05–0.12 on dark, 0.03–0.06 on light (or `multiply` with a dark-only noise on paper tones).

## Mesh gradient and haze

```css
.mesh::before { content: ""; position: absolute; inset: -20%; z-index: -1; filter: blur(40px);
  background: radial-gradient(40% 60% at 15% 50%, #4998f9, transparent 70%),
              radial-gradient(35% 50% at 55% 45%, #90bffa, transparent 70%),
              radial-gradient(30% 50% at 90% 40%, #e3d9d0, transparent 70%) #a6c8f5; }
.haze-behind { position: absolute; inset: 30% -10% auto; height: 28%; filter: blur(70px); opacity: .9;
  background: linear-gradient(90deg, #fbbea9, #d5177a 50%, #fcd9b4); }
```
Take the centres and colours from `sample` lines across the reference.

## Per-line heading treatment

A gradient or fade per line, not across the whole block (or the second line turns flat):
```css
.h1 .line { display: block; background: linear-gradient(#f6f8f9, #e2e9ec 55%, #8ea3ad);
  -webkit-background-clip: text; background-clip: text; color: transparent; }
```
Mixed weight in one size: `600` + `300` with the light words at ~60% opacity.

## One grade for all photos

```css
.photo { filter: saturate(.85) contrast(1.05) brightness(.97); }
.tinted { position: relative; } .tinted::after { content: ""; position: absolute; inset: 0; background: #2a8f91; mix-blend-mode: color; opacity: .25; }
```
Better: grade the files once (Pillow `ImageEnhance` + colour overlay) and ship the graded WebP.

## Text on a photo without a box

Pick a crop with a calm area for the text first, then a soft scrim only there:
```css
.hero-photo::before { content: ""; position: absolute; inset: 0;
  background: radial-gradient(60% 45% at 30% 40%, #0000004d, transparent 70%), linear-gradient(#0006, transparent 35%); }
```
Contrast is measured on the worst spot behind the letters, again on the mobile crop.

## Photo that flows into a colour

```css
.card-bleed { background: linear-gradient(transparent 40%, var(--tone) 62%, color-mix(in oklch, var(--tone), #000 25%)),
                          var(--img) top / 100% auto no-repeat; }
```
`--tone` = the average colour of the photo's bottom strip (`sample IMG .1 .95 .9 .95 --n 3`).

## Hotspots and callouts

Points are real buttons; lines are SVG.
```html
<div class="scene" style="position: relative">
  <img src="product.webp" alt="…">
  <button class="hotspot" style="left: 62%; top: 41%" aria-expanded="false" aria-controls="spec-1">Radiator</button>
  <div id="spec-1" class="callout glass" hidden>…</div>
</div>
```
Layers of a refined hotspot: bright core (6–8 px) → soft bloom (~5× the core) → thin ring (~4×) → 1 px leader line drawn with `stroke-dashoffset`. On mobile, callouts become a list under the image. Anchor positions to image coordinates ([assets](assets.md#when-the-images-arrive)).
