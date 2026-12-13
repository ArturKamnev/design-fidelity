# Adapt, combine, extend

## Contents
- Adapt: one reference, another brand or product
- Combine: several references, one page
- Extend: an existing design system

## Adapt

The reference is strong because of **relationships**, not colours: scale contrast between headline and body, the proportion of object to page, how many layers of light there are, where the one warm thing sits in a cold scene, how rhythm changes after the hero. Recolouring keeps none of that reliably; translating the relationships keeps all of it.

### 1. Split invariants from variables

Make this table in the Brief before designing. *Example: a dark product hero reference adapted for a light-themed brand.*

| Keep (invariant, measured) | Change (variable) | Mapping and reason |
|---|---|---|
| product ≈ 34% of width, centred, breaking the card edge | the product | client's product at the same scale and overlap |
| text column 4–33% of width, H1 ≈ 6% of width, 3 lines | words, typeface | new face must fill the same line widths ±5% |
| the only warm colour = product light = primary CTA | the hue | brand accent takes exactly those jobs |
| 4 depth layers: haze → object → glass card → text | dark → light | same layer count; glass needs colour behind it on light too |
| contrast step bg→surface ΔL ≈ .05 | absolute values | keep the step on the light palette |

Typical invariants: composition proportions, contrast steps (L values between background, surface, text), layer count and order, light direction, temperature contrast, type scale ratios, rhythm and pauses, the job of each accent, motion character. Typical variables: hue, imagery, words, iconography, density, exact typeface.

### 2. Map the brand onto the roles

Assign brand colours to the reference's **roles** (background, surface, ink, the single accent, data colours). If the brand has fewer or more colours than the reference has roles, derive tints with `color-mix(in oklch, …)` and keep the reference's luminance steps (measure L with `palette`/`sample`). If the brand's accent would make text fail contrast in the accent's role, move the accent to a non-text role and keep the role structure.

### 3. Replace the signature object with the product's own

The reference's hero object (sun, sphere, product, illustration) is there to show *what the product is*. Replace it with an object that does the same job for the client — at the same scale, position, overlap and lighting. A generic metaphor (abstract blob, gradient orb) is weaker than a real thing from the client's world: a tool, a material, a place, a result. Keep the object's *job and scale*, not its silhouette: a disc that stays a disc in new colours is a recolour. If the right object is a real product or photo, it goes through the asset gate ([assets](assets.md)); if nobody can produce it, change the leading image (type, a real process diagram, data) rather than drawing the product.

### 4. Identity test

Cover the logo. Could this page sell a different business in the same category with only the words changed? If yes, push the product into the composition: the object, the data, the photograph, the interaction. Then check that the reference's measured invariants still hold.

## Combine

- **One L** (language) reference sets the page language: type, light, spacing, motion. In an existing product, the design system is the L.
- **S** (section) references set the rhythm or structure of a section.
- **C** (component) references supply a specific component or effect.

Rules:
1. Choose L by what the visitor must see and decide, not by industry or colour.
2. For each key component and effect on the page, name its C reference (or say "derived from L"). Agents that only collect "style" references simplify every component.
3. Translate every S and C into L's language: its light direction, radii, type, palette roles. A neon component in a paper-and-ink page must become ink, not stay neon.
4. Measure each C at its own scale (crop to the component) and write its layers, then scale proportionally.
5. Drop a reference that forces an invented product property or an unnecessary section.

## Extend

The existing system is the reference. New work must look as if it was always there.

1. **Inventory first.** Read the token file and 2–3 existing components. List: colour tokens and their roles, type styles (family, size, weight, tracking, case), spacing steps, radii, borders/rules, shadows, motion durations, signature moves (e.g. offset shadow on hover, dashed accent line, mono labels with a dash).
2. **Reuse before inventing.** Build the new section from existing patterns (rows, labels, buttons, rules). New patterns copy the anatomy of the nearest existing one.
3. **No new raw values.** Every colour, size, space and radius references a token. If something genuinely new is needed, add a token with a name in the system's naming scheme and note why.
4. **States in the system's language.** Hover, focus, selected, error, disabled, success follow the existing ones (e.g. if buttons lift with an offset shadow, chips and inputs do too). Error colour: use an existing token if one exists; if not, add one that fits the palette's luminance and say so.
5. **Check alignment and rhythm against neighbours**: column edges, baseline of labels, section padding, rule weights. Measure with the browser (bounding boxes), not by eye.
6. **Audit:** grep the new CSS for hex values, px values and font families that are not tokens. Report the count (target: zero, or each one justified).
