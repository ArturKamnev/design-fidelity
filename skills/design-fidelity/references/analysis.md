# Analysing a reference

Goal: a spec precise enough that two different agents would build the same thing. Write what you *see and measure*, never a guess about how the original was coded — a guess becomes the spec and quietly simplifies the result.

## Contents
1. Separate the design from its frame
2. Layout
3. Type
4. Colour roles
5. Light, material, texture — the layer decomposition
6. Signature details and traps
7. Components and states
8. Motion from stills
9. What not to copy

## 1. Separate the design from its frame

Dribbble shots and presentations wrap the design in a device, a backdrop, a tilt or a second screen. Crop to the design itself first (`crop`), note its real pixel size, and measure inside that crop. Proportions taken from the presentation frame are wrong for the page.

Note what the image cannot tell you: hidden states, the part of the page below the crop, the real font. Mark those as assumptions in the Brief.

## 2. Layout

Run `grid IMG` and read, as % of the design width/height:
- outer margins, column count and gutter, max text width;
- position and size of each major block, overlaps and what crosses which edge;
- alignment axes (what lines up with what) and the vertical rhythm between groups;
- line breaks of large headings — a headline that breaks into 2 lines in the reference must break into 2 lines in the build at that width.

Convert to the target: `% of 1440` → px or `clamp()`. Keep relations (e.g. "object is 34% of width, card top at 24% of height") rather than absolute pixels when the viewport differs.

## 3. Type

The font is almost never known. Match the **class and metrics**, not the name:
1. `crop` the heading ×3–4. Class: neo-grotesque, geometric, humanist, narrow high-contrast serif, soft serif, mono, pixel.
2. Measure: cap or x-height as % of width, heading : body ratio, line-height (line pitch / size), tracking (tight, normal, open), weight (stroke thickness vs size).
3. Pick the closest free font (table in [reproduction](reproduction.md#fonts)), then tune `letter-spacing`, `line-height`, weight and optical size until the overlay of a heading matches line width within ±5%.
4. Record special moves: mixed weights in one line, italic accents, per-line gradients, case, numerals style.

## 4. Colour roles

`palette IMG` gives dominant colours and small saturated accents. Assign roles: background, surface(s), text levels, accent, data colours, shadow tint. Then check what the palette cannot show:
- **Gradients**: `sample` along the gradient direction for real stops, not two end colours.
- **Shadows** are tinted (often toward the background hue or the light's complement), rarely neutral black.
- **Text over images**: sample the worst area behind the letters for contrast.

## 5. Light, material, texture — the layer decomposition

Every rich surface is a stack. Zoom (`crop --scale 4`) and name the layers that exist, from back to front:

| Layer | What to look for |
|---|---|
| Background / atmosphere | flat, gradient, mesh, haze behind objects, vignette |
| Light source | where is it? brighter side of surfaces, direction of highlights and shadows |
| Spill | coloured light cast by a bright element onto its surroundings |
| Body | the surface fill: flat, gradient, glass (needs something behind it to show) |
| Edge | rim highlight (usually top), darker lower edge, hairline outline, inner glow pressed against the edge |
| Contact | contact shadow (tight, dark) + ambient shadow (wide, soft) |
| Specular | small hot highlight on curved or glossy forms |
| Texture | grain, noise, halftone, paper, scanlines — often what removes banding |

**Profile edges and glows across, not along.** `sample IMG x1 y1 x2 y2 --n 15 --radius 0` across the edge gives the real structure: e.g. *bright hairline → saturated colour pressed inside → darker, deeper-toned haze → background at ~30% of the height*. One blurred shadow cannot produce that profile. For a thin line use `--radius 0`; for a wide haze use the default averaging. Also sample along the edge: glows usually fade unevenly (top fades faster than bottom, one side dies out).

## 6. Signature details and traps

Pick the 2–4 details that make the reference recognisable — the ones a viewer would miss first if they were gone. For each, write:

```
Detail: <name, where, crop box>
Layers (measured): <layer 1 → layer n with colours/sizes from sample>
Trap: <the obvious cheaper technique> → loses <the visible property>
Check: <crop/region/sample line that will prove it in the build>
```

Typical traps:

| Seen | Cheap substitute | What is lost |
|---|---|---|
| gradient outline with inner glow | `border-image` or one blurred ring | the saturated inner edge, deeper haze tones, uneven fade |
| lit glass panel | `rgba(255,255,255,.1)` + border | coloured light behind, top rim, inner frost |
| 3D product or render | CSS/SVG drawing | material, perspective, believable light |
| rich dark surface | flat `#111` | top light, tinted gradient, grain |
| soft object shadow | one `box-shadow` | contact vs ambient separation |
| per-line heading treatment | one gradient on the whole block | the second line turns flat grey |
| photo grade | raw stock photo | single colour story across the page |

## 7. Components and states

List each component with: size relative to its container, radius, border/edge treatment, padding, icon size and stroke, type style, and every state you can infer (default, hover, active/selected, focus, disabled, error, empty). Selected states in references are usually carried by *light* (a glow, a brighter fill) more than by colour alone — measure it.

## 8. Motion from stills

A still image allows only a **hypothesis** about motion: write it as such ("arc likely rotates slowly; glow brightens on focus"). If a video, GIF or live page exists, step through frames and measure trigger, order, duration, easing feel and which elements stay still. See [motion](motion.md).

## 9. What not to copy

Logos, brand names, photos, illustrations, characters, real copy, real numbers. Reproduce relationships and techniques; the content belongs to the target product.
