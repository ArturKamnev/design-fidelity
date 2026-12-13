# Seeing a reference

Write down what you **see and measure**, not a guess about how the original was coded: a guess turns into the spec and quietly simplifies the result.

## The design, not its frame

Dribbble and Behance shots wrap the design in a device, a backdrop, a tilt or a second screen. Proportions taken from the presentation are wrong for the page.
- Plain backdrop: `frame IMG --to-width 1440` finds the design, crops it and scales it so file pixels equal design pixels.
- Photo or 3D backdrop: `frame IMG --box …` with a box you read off `grid`.
- Tilted screen: `frame IMG --quad TL TR BR BL` flattens it.

Device bezels, drop shadows and rounded corners belong to the mockup, not the design. Note what the image cannot show (hidden states, the page below the crop, the real font) and treat it as open.

## Layout

On the `grid`, read as % of the design width: outer margins, columns and gutters, max text width, the size and position of each major block, overlaps and what crosses which edge, alignment axes, and the vertical rhythm between groups. Use `measure` for exact element bounds. Large headings break into the same number of lines in the build at that width. Keep relations ("object 34% of width, card top at 24% of height") when the viewport differs.

## Type

The font is rarely known: match its class and metrics, not its name. Zoom the heading ×3–4. Read:
- the class: neo-grotesque, geometric, humanist, high-contrast serif, soft serif, mono or pixel;
- cap height as % of width, the heading-to-body ratio, line pitch, tracking and stroke weight.

Record special moves: mixed weights within one line, italic accents, per-line gradients, case, numeral style. Candidates are listed in [build](build.md#fonts).

## Colour roles

`palette` (use `--region` for one area) gives dominant colours and small accents. Assign roles: background, surfaces, text levels, accent, data colours, shadow tint. Palettes are averages, so check what they hide:
- **gradients:** `sample` along the direction for the real stops;
- **shadows:** usually tinted toward the background or the light's complement;
- **text over images:** the worst area behind the letters.

## Layer decomposition

Every rich surface is a stack. Zoom in and name the layers that exist, back to front:

| Layer | Look for |
|---|---|
| Atmosphere | flat, gradient, mesh, haze behind objects, vignette |
| Light | the brighter side of surfaces, the direction of highlights and shadows |
| Spill | colour cast by a bright element onto its surroundings |
| Body | flat, gradient, or glass (which needs something behind it) |
| Edge | top rim highlight, darker lower edge, hairline, inner glow pressed against the edge |
| Contact | a tight dark contact shadow plus a wide soft ambient shadow |
| Specular | a small hot highlight on curved or glossy forms |
| Texture | grain, noise, halftone, paper; often what removes banding |

**Profile edges and glows across them, not along.** `sample IMG x1 y1 x2 y2 --n 15 --radius 0` across an edge reveals the real structure, for example: bright hairline → saturated colour pressed inside → deeper haze → background at ~30% of the height. One blurred shadow cannot produce that. Then sample along the edge as well: glows usually fade unevenly.

## Signature details and traps

For each of the 2–4 details, keep this in your head or in your notes: layers (measured), trap → what is lost, how you will check it.

| Seen | Cheap substitute | What is lost |
|---|---|---|
| gradient outline with inner glow | `border-image` or one blurred ring | the saturated inner edge, deeper haze tones, uneven fade |
| lit glass panel | `rgba(255,255,255,.1)` + border | coloured light behind, the top rim, inner frost |
| 3D product or render | a CSS/SVG drawing | material, perspective, believable light |
| rich dark surface | flat `#111` | top light, tinted gradient, grain |
| soft object shadow | one `box-shadow` | the contact vs ambient separation |
| per-line heading treatment | one gradient over the whole block | the second line turns flat |
| photo grade | a raw stock photo | one colour story across the page |

## Components and states

For each component, note its size relative to its container, radius, edge, padding, icon size and stroke, type style, and every state you can infer. Selected states are usually carried by *light* (a glow, a brighter fill) more than by hue.

## Motion from stills

A still only supports a **hypothesis** about motion; label it as one. With a video, GIF or live page, step through the frames: trigger, order, duration, easing, and what stays still.

## Not to copy

Logos, brand names, photos, illustrations, characters, real copy and real numbers. Reproduce relationships and techniques; the content belongs to the target product.
