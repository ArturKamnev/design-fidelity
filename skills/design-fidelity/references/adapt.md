# Adapting, combining, inventing

## Adapt: keep relationships, change content

A reference is strong because of its **relationships**, not its colours: the scale contrast between headline and body, the object's share of the page, how many layers of light there are, where the one warm thing sits in a cold scene, how the rhythm changes after the hero. Recolouring keeps none of them reliably.

Before designing, separate what stays from what changes. Typical invariants:
- composition proportions;
- contrast steps (L between background, surface and text);
- layer count and order, and light direction;
- temperature contrast;
- type-scale ratios, rhythm and pauses;
- the job of each accent, and the character of the motion.

Typical variables: hue, imagery, words, icons, density, the exact typeface.

**Brand onto roles.** Give the brand's colours the reference's *roles* (background, surface, ink, the single accent, data). With fewer or more colours, derive tints with `color-mix(in oklch, …)` and keep the measured luminance steps. If the accent fails contrast as text, move it to a non-text role.

**The signature object.** The hero object shows *what the product is*. Replace it with something from the client's world that does the same job at the same scale, position, overlap and light. A real tool, material, place or result beats a generic metaphor (a blob or an orb). If it has to be a real product or photo, it goes through [assets](assets.md). If nobody can make that image, change the leading image (type, a real process, data) rather than drawing the product.

## Combine several references

- One **language** reference sets type, light, spacing and motion; in an existing product, the design system is that reference. **Section** references give structure; **component** references give a specific component or effect.
- Name the source of each key component, or say "derived from the language". Agents that collect only "style" references simplify every component.
- Translate each borrowed part into the language: its light direction, radii, type and palette roles. A neon component on a paper page becomes ink.
- Measure each component at its own scale (crop to it), then scale proportionally.
- Drop a reference that forces an invented product property or an unneeded section.

## Invent: when there is no reference, or a better idea

Find the link between the product and the visual idea first:
- Who chooses this product, against what alternative?
- What does it let them see or do that others don't?
- What proof exists?
- What is the next action?

Then link product and visual, for example: "a trail-shoe page laid out as an elevation profile you scroll along", "the product in the place it is used, at human scale". If a logo swap would let the same layout sell a competitor, the link is missing.

**How far to explore is your judgement.** One direction is enough when it already belongs to this product. Look for alternatives when:
- the first idea is the category default;
- the user asked for originality and you are close to copying;
- the leading image depends on assets nobody can make.

Alternatives must differ in the **leading image or the way the product is shown**, not in palette or section order. Judge each one honestly, including its strongest form, and keep the best. Skip mock-ups of the losers.

**Build the leading scene first.** Does it show the product or its result? Does the first interaction teach something? Would it still work without the trendy effect? If not, rethink before polishing.

**Below the hero,** choose each section's form from its content, not from habit. Keep one detail that says *this product* alive after the first screen.

## Mobile is a recomposition

- Order by meaning: offer → action → proof.
- Wide images get their own crop so the meaningful objects survive.
- Rows of cards become a column, or a snap carousel with no cut cards.
- Hover-only information becomes visible.
- Re-check text-on-image contrast on the new crop.
