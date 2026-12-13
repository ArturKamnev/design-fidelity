---
name: design-fidelity
description: Use when UI must match, adapt or learn from a visual reference (screenshot, Dribbble or Behance shot, Figma frame, live site), when a page mixes reproduced, adapted and original parts, when extending an existing design system, or when a result looks flatter, cheaper or more generic than intended. Helps read references (also inside mockups), rebuild rich effects layer by layer, catch template-looking output, and check the build against the reference.
license: MIT
metadata:
  version: "2.0.1"
  author: ArturKamnev
---

# Design Fidelity

Visual quality gets lost in four places: the reference is **described** instead of measured, a **cheaper technique** replaces the one that was seen, work **stops** before the result is put next to the reference, and parts with no reference **drift into the category template**. This skill gives you tools and habits for those four. Design judgement stays yours.

## Who leads

If the project or a knowledge base already sets the process (DESIGN.md, a design system, a knowledge-base note such as a `START.md`, a design skill the user named), it owns reference selection, art direction, copy and the brief. Use this skill only to read references, build effects and verify. Don't write a second brief or run a second checklist. Visible copy goes to the copywriting skill if one is installed.

## Choose a stance per part, not per page

For each section, component or effect, decide on its own:
- **Reproduce**: match what you measure.
- **Adapt**: keep the reference's relationships (proportions, contrast steps, layer count, light direction, rhythm) and change the content and brand.
- **Invent**: no reference, or a better idea for this product.

Mix the three freely. One page can reproduce the hero glow, adapt the navigation and invent the pricing section. Fidelity matters where the user asked for it; elsewhere you're free. Note a stance only when it isn't obvious.

## Work loop (scale it to the task)

When a reference exists, steps 1 and 4 are never skipped, however small the task: read [seeing](references/seeing.md) before step 1 and [verify](references/verify.md) before step 4. Everything else scales.

1. **Look at the reference itself**, zoomed. If it sits inside a mockup or presentation, crop it first (`frame`). Find the **2–4 signature details**, the ones a viewer would miss first if they were gone. For each, name its layers from back to front and the **trap**: the obvious cheaper technique and what it would lose. Measure what you will check against: `measure`, `sample` across edges, `palette --region`. Write values you read off the pixels as plain numbers. Mark guesses with `~`.
2. **Build the hardest signature detail first, on its own**, and compare it zoomed against the reference crop before it spreads through the page.
3. **Assemble** with values in tokens: real content, real states, real widths.
4. **Compare and fix.** Take a fresh capture, compare it with the reference (`compare`/`diff`, with `--align` or `--shot-region` when the frames differ), then each signature detail zoomed with `sample … --vs`. Name the layer that differs, fix in batches and capture again. Stop when no visible loss remains, or after about three rounds, and say what is still open.
5. **Quality pass**, below. Always.

Short working notes help on long tasks: what you measured, what you decided and why. Keep them where the project keeps notes. No file or format is required.

## Rules that change the result

- **No silent simplification.** If the reference has a gradient edge with an inner glow, lit glass, grain or a rendered object, the build has those layers too. If a technique is impossible here, say so; never pass off the cheaper version as a match.
- **No homemade stand-ins for real imagery.** A product shot or a realistic object is never redrawn in CSS, SVG or canvas. See [assets](references/assets.md). Code-native graphics are welcome when they *are* the idea.
- **Adapting means relationships, not recolouring.** If the hero object keeps the reference's silhouette in new colours, take the object from the client's world instead.
- **"Done" means compared.** Never claim a match without a fresh capture next to the reference. If capturing is impossible, say "visual comparison not done".
- **Facts.** For a real business, invent no prices, reviews, client logos, counts or awards. For a **fictional brand or demo**, invented content is fine when it is plausible and the page says once, visibly, that it is a demo (footer, near prices or forms). Even then, never use real companies as clients or cite real certifications, press or awards, and prefer showing the product (a worked example, a calculator, sample data) over fake social proof such as logo walls, star ratings and testimonials.

## Quality pass (every task, any stance)

Look at a full-page capture at desktop and mobile widths:
- **Template.** Cover the logo: could this page sell a competitor? Do most sections share one shape (a centred two-tone heading over three cards)? Choose each section's form from its content: comparison → table, process → sequence, object → scale and angle, data → a real chart.
- **AI tells.** Purple or blue gradients and gradient text with no reason; glowing blobs; emoji or generic line icons as illustrations; uppercase tracked micro-labels everywhere; the same 16 px radius and grey 1 px border on everything; the same fade-up on every block; Inter at default tracking for display type; "Unlock / Elevate / Seamless" copy; a logo wall, star rating, stats band and testimonial slider stacked by habit.
- **Cohesion.** One light logic, one edge and radius logic, one type system, and an accent with a defined job. Invented parts speak the language of the reproduced ones, or contrast with them on purpose.
- **Decoration.** Remove each decoration mentally. If nothing gets harder to understand or feel, remove it for real or replace it with something concrete.
- **Function.** Console clean; keyboard and visible focus; contrast measured at the worst spot; no overflow at 390 and 1440; hover, focus, error and empty states; reduced motion; anything loaded from a CDN or rendered with WebGL has a visible fallback, so the composition survives without it.

How deep to explore alternatives is your call. Explore further when the first idea is the category default, or when the user asked for originality and you are close to copying. Make the alternatives real, not strawmen. Guidance: [adapt](references/adapt.md).

## Report

Keep it short: what was built and where; what does **not** match the reference and why; what was **not verified**; which content is demo or placeholder and what real material is needed. Don't repeat your notes.

## References (load only what the task needs)

| File | When |
|---|---|
| [seeing](references/seeing.md) | reading a reference: mockups, layout, type, colour, layer decomposition, traps, states, motion from stills |
| [build](references/build.md) | build order, layer stacking, choosing techniques, fonts, tokens, extending a design system, motion, technical floor |
| [effects](references/effects.md) | recipes: glowing outline, glass, shadows, lit surfaces, arcs, grain, mesh, per-line headings, photo grading, hotspots |
| [adapt](references/adapt.md) | adapting and combining references, inventing a direction, identity |
| [assets](references/assets.md) | photos, renders, 3D, parallax sets: who makes them, specs, fitting the page to them |
| [verify](references/verify.md) | capture, comparing, mobile, motion, functional checks |

## refkit

`python <skill-dir>/scripts/refkit.py <command>` (needs Pillow; numpy recommended). A region is four numbers: if all are ≤ 1 they are fractions of the image, otherwise pixels. Output is tagged `[measured]` or `[estimated]`.

| Command | Use |
|---|---|
| `frame IMG [--to-width 1440]` · `--box …` · `--quad …` | pull the design out of a mockup (auto on plain backgrounds), crop a box, or flatten a tilted screen; `--to-width` makes file px = design px |
| `grid IMG` · `crop IMG box --scale 3` | read proportions; zoom a detail before naming its layers |
| `measure IMG box [--design-width 1440]` | exact bounds of the element inside a loose box |
| `palette IMG [--region box]` | colour roles and small saturated accents |
| `sample IMG x1 y1 x2 y2 --n 15 [--radius 0] [--vs SHOT --align]` | profile across an edge, glow or gradient, against the same line in the build |
| `align REF SHOT` | where the reference sits in your capture (scale and offset) when the sizes differ |
| `compare` / `diff REF SHOT [--region …] [--align \| --shot-region …]` | side by side + overlay; heat map with a score per cell |
| `contrast IMG box` · `--fg HEX --bg HEX` | WCAG contrast at the worst background |
| `shot URL\|FILE --size WxH` | fresh headless capture, local files included |

Without Python, open the reference and your capture at the same zoom and compare crops of each signature detail. The method matters more than the tool.
