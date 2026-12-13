---
name: design-fidelity
description: Use when building or fixing UI from a visual reference (screenshot, Dribbble shot, Figma frame, live site), adapting a reference to another brand or product, extending an existing design system with new sections or components, combining several references (page, section, component, effect), or creating original art direction for a site or app screen. Also use when a result looks generic, "AI-made", flatter or simpler than its reference, or when a design must be checked against a reference before calling it done.
license: MIT
metadata:
  version: "1.0.0"
  author: ArturKamnev
---

# Design Fidelity

Agents lose visual quality in three places: they **describe** a reference instead of measuring it, they **substitute** a simpler technique for the one they saw, and they **stop** before comparing the result with the reference. This skill closes those three gaps. It works for any stack; the bundled `scripts/refkit.py` makes the measuring and comparing precise, but every step has a manual fallback.

**Core rule: measure, layer, compare.** Numbers from the reference beat taste. A visible effect is a stack of layers, not one property. Nothing is "matching" until a fresh screenshot has been put next to the reference.

**Required output — every task except a one-line fix, a single component included:** a fidelity record built from [the template](assets/brief-template.md), written *before* the build and updated while verifying. Its name is `FIDELITY.md`; if the task already asks for a notes or report file, the record goes into that file instead. Your final message repeats its **Discrepancies** table and **Checks** list. A task without that record is not finished, however good the screenshot looks.

## 1. Pick the mode

| Mode | Signal | Load |
|---|---|---|
| **Reproduce** | "build this", "match this screenshot/frame" | [analysis](references/analysis.md), [reproduction](references/reproduction.md) |
| **Adapt** | reference + another brand, product, palette or content | analysis, [adaptation](references/adaptation.md) |
| **Extend** | existing site or design system + new section/component | adaptation §Extend |
| **Combine** | several references for one page | adaptation §Combine, analysis |
| **Originate** | no reference, creative freedom, "make it not look AI" | [art-direction](references/art-direction.md) |

All modes produce the fidelity record and finish with [verification](references/verification.md). Load recipes from [effects](references/effects.md), [motion](references/motion.md) and [assets](references/assets.md) only for the effect, movement or image you are building. A one-line fix needs only the changed element checked at desktop and mobile widths.

## 2. The loop

1. **Frame the job.** What the visitor must see, decide and do; what is fixed (brand, design system, facts, stack); what is free. Facts you were not given stay out of the page: no invented prices, reviews, counts, names, lists, logos or awards.
   **Asset gate** — only if the design needs product renders, photos, realistic 3D objects or complex illustrations; otherwise skip it and ask nothing. Decide before choosing a direction:
   - you have an image-generation tool → make the assets yourself;
   - you don't, and the user's access is unknown → ask once whether they can generate images (if you cannot ask, treat it as "no");
   - the user can → compose first, then hand over prompts, sizes, angles, transparency and exact paths (`ASSETS.md` for several) and build around sized slots;
   - nobody can → redirect the art direction to what you can make well: licensed photos, or a design carried by type, layout, colour, data or procedural graphics.
   Details: [assets](references/assets.md).
2. **Analyze before code.** Open the reference image itself; a description of it is not a substitute. Measure layout, type, colour roles and the **2–4 signature details** — the ones that make it recognisable. For each signature detail, write its layers and the *trap*: the obvious cheaper technique and what it would lose.
3. **Write the fidelity record before building** (see *Required output*) and fill it: references by role, one row per decision (`where · reference + region · measured values · adaptation + reason · check`), and the signature details with their layers, trap and check. Keep going without waiting for approval unless something blocking is unknown. One-line fixes are exempt.
4. **Build the hardest signature detail first, alone,** and compare it zoomed in against the reference crop. Fix missing layers before it spreads to the rest of the page.
5. **Assemble** with values in tokens. Real content, real states (hover, focus, active, error, empty), real widths.
6. **Verify by comparison**, not by impression ([verification](references/verification.md)): fresh capture at the reference's viewport → whole-frame compare → for **each** signature detail a zoomed region compare plus `sample` lines across *and* along its edges → the functional checklist. Every difference goes into the Discrepancies table in `FIDELITY.md` *before* you judge the result.
7. **Fix in batches**, re-shoot the same frames, up to three rounds, updating the table. Your final message contains the Discrepancies table and the Checks list exactly as in the template: every check marked done with its result, or **UNTESTED** with the reason.

## 3. Hard rules

- **No silent simplification.** If the reference has a gradient border with inner glow, a lit glass panel, a rendered 3D object or grain, the result has the same layers. When a technique is genuinely impossible here, say so in the Brief and in the report — never ship the cheaper version as if it matched.
- **No homemade stand-ins for real imagery.** A product shot or realistic object is never replaced by a CSS, SVG, canvas or 3D model you improvised; follow the asset gate instead. Code-native graphics are welcome when they *are* the idea: shaders, procedural effects, ASCII, icons, abstract compositions, data visualisations. A missing image generator changes the direction, never the quality bar.
- **Components, not just style.** For every page, name the reference for each key component or effect, not only for the overall look. Measure them at their own scale.
- **No first-idea lock-in** (Originate, and Adapt with freedom): sketch at least three directions that differ in the leading image or the way the product is shown, name each one's risk, then choose. Recolours of one idea count as one direction.
- **Keep the identity.** In Adapt and Combine, preserve the reference's *relationships* (proportions, contrast steps, layer count, light direction, rhythm) while content and brand become the client's. If the result could sell any other product with a logo swap, it is not done. If the new hero object keeps the reference object's silhouette in new colours, it is a recolour: take the object from the client's world.
- **Done means compared.** Not done: "looks close", "palette matches", "only the hero checked", "screenshot not possible". If no capture is possible at all, the report starts with **UNTESTED: visual comparison not performed**.

## 4. Rationalizations to reject

| Thought | Reality |
|---|---|
| "It's one static component; a brief is overkill" | Components are where fidelity is lost. The record takes minutes and is what makes the comparison honest. |
| "The task asked for NOTES.md, so no FIDELITY.md" | Put the record in NOTES.md. The content is required, not the file name. |
| "A box-shadow/border approximates it" | Sample a line across the edge. Count the layers. Build all of them. |
| "Close enough at thumbnail size" | Compare zoomed crops of the signature details; thumbnails hide every difference that matters. |
| "The palette matches, so the colours are right" | Palettes average away falloff, glow depth and tinted shadows. Profile edges with `sample --vs`. |
| "I'll fake the product render in CSS/SVG" | Asset gate: generate it, have the user generate it, or choose a direction that doesn't need it. |
| "No image tool, so the page will be plainer" | Redirect the idea to type, layout, data, procedural graphics or licensed photos — at full quality. |
| "The first concept is good" | Good first ideas are usually the category default. Compare three. |
| "Adapting means recolouring" | Adapt the relationships to the new content; recolouring keeps the costume and loses the idea. |
| "The new component can introduce a few new values" | Every new colour, size or radius must come from the system's tokens or be added to them with a reason. |
| "Hero is checked, the rest is similar" | Check the full path, every section and state, at desktop and mobile. |
| "The diff number went down, so it's fixed" | Numbers point to regions. Look at the zoomed pair and name the layer that differs. |
| "Contrast/keyboard/console look fine" | Measure them (`refkit contrast`, Tab through, read the console) or mark them UNTESTED. |
| "I can't start a server, so I'll skip it" | `refkit shot FILE` captures local files; for the console use any browser tool on the file, or report UNTESTED. |

## 5. Tools

`python <skill-dir>/scripts/refkit.py` (Pillow; numpy optional). Coordinates are fractions 0–1.

| Command | Use |
|---|---|
| `grid IMG` | 10% grid to read proportions, margins, type size as % of width |
| `crop IMG x0 y0 x1 y1 --scale 3` | zoom a detail before naming its layers |
| `palette IMG` | colour roles and small saturated accents |
| `sample IMG x1 y1 x2 y2 --n 15 [--radius 0] [--vs SHOT]` | profile across an edge, glow or gradient; `--vs` compares the same line in your build |
| `shot URL\|FILE --size WxH -o OUT` | fresh headless capture at the reference viewport |
| `compare REF SHOT [--region …]` | side by side + 50% overlay with grids |
| `diff REF SHOT [--region …]` | heat map + mean difference per cell: shows *where* it is off |
| `contrast IMG x0 y0 x1 y1` / `--fg HEX --bg HEX` | WCAG contrast of text on its worst background |

Without Python: capture with any browser tool, open the reference and your capture at the same zoom, and compare crops of each signature detail side by side. The method matters more than the tool.

## 6. Working with other skills

Text on the page belongs to the user's copywriting skill if one is installed (for example `human-copywriting`): apply it to headings, CTAs and microcopy; this skill only checks that copy fits the layout and states. Project rules (DESIGN.md, an existing design system, accessibility requirements) override any reference. When another design skill owns the project's style, use this skill for analysis, reproduction and verification and do not run two competing design processes.
