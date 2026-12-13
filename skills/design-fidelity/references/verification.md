# Visual verification

"It looks right" is an impression. Verification is a comparison with a written result. Run it on every task that changes what users see.

## Contents
1. Capture
2. Compare: whole, then regions, then numbers
3. Discrepancy table
4. Functional checks
5. Mobile
6. Motion
7. Fix rounds and stopping
8. Report

## 1. Capture

- Fresh build, fresh capture: reload hard or add a cache-busting query; refkit `shot` deletes the old file and adds one itself. Wait for fonts and images (`document.fonts.ready`).
- Same viewport as the reference (or the reference's design width). For full pages capture both the first screen and the full page at desktop (1440) and mobile (390).
- Intro animations: capture the settled state (a `?shot` flag that disables intros, or reduced motion), plus separate frames for the motion itself.
- `file://` blocked by your browser tool? Serve the folder (`python -m http.server`) or use `refkit shot FILE`, which accepts local paths.

## 2. Compare: whole, then regions, then numbers

1. **Whole frame**: `refkit compare REF SHOT`. Geometry first: block positions, sizes and line breaks on the grid and in the overlay. Fix geometry before judging colour.
2. **Regions**: `compare REF SHOT --region <ref box> --shot-region <build box>` for each signature detail, so they are shown at the same scale. Look at the zoomed pair, name every layer you see in one and not the other. Then check how the detail changes **along** its length: glows and rims rarely have even strength (one side brighter, one end fading, a hue shift at a corner). Sample two or three points along the edge in both images.
3. **Numbers**:
   - `diff REF SHOT` (reproduction tasks): mean difference and the worst cell tell you where to look. Under ~15 is hard to see; over ~40 is obvious. Do not chase the number with blur or noise: it is a pointer to a region, not the goal.
   - `sample REF <line> --n 15 --vs SHOT` across each glowing or graded edge: compare the *shape* of the falloff (where it peaks, how fast it fades, what tone it fades through), not only the mean d.
4. **Adaptations**: RGB distance means little after a palette change. Compare proportions on the grid, the number of layers, contrast steps (L values) and depth of falloff.

## 3. Discrepancy table

Write before you judge, one row per difference:

| Detail | Expected (reference) | Seen in capture | Fix | After re-check |
|---|---|---|---|---|

Label each row: **loss** (a recognisable layer, behaviour or piece of evidence is missing), **adaptation** (an intentional change with a reason), or **minor**. Any loss is significant regardless of how small the element is.

## 4. Functional checks

Every task, in a real browser:
- console: no errors; network: no failed requests;
- keyboard: Tab through every control, visible focus, logical order, Escape closes overlays;
- contrast: `refkit contrast SHOT x0 y0 x1 y1` on a region that holds the text (it reports the worst background), or `--fg/--bg` with the CSS colours; text over images and gradients at both widths;
- overflow: `document.documentElement.scrollWidth === clientWidth` at 390 and 1440; long words and large numbers wrap;
- states: hover, active/selected, disabled, error, empty, loading where they exist; forms validate and never fake a successful send;
- `prefers-reduced-motion: reduce` shows the final state without movement.

## 5. Mobile

Check at 390 × 844 (and 360 if the layout is tight). Wide images keep their meaningful objects (use a separate crop if needed). Rows become columns or snap carousels without cut cards. Text over images re-checked for contrast. Touch targets ≥ 44 px for primary actions. Some headless browsers refuse windows narrower than ~500 px: use a device-emulation tool or an iframe of the exact width, and say which.

## 6. Motion

One screenshot does not verify motion. Capture start, middle and end frames (or a recording); check interruption, reverse scroll, fast scroll, resize and reduced motion. Do not claim smoothness without measuring it (frame timing or a performance trace).

## 7. Fix rounds and stopping

Fix the table in a batch, re-capture the same frames with the same commands, and update the "after" column. Up to three rounds; stop earlier only when no **loss** rows remain. Never report a match while a loss is open — list it instead.

## 8. Report

Keep it short:
1. What was built and where.
2. References used and what was reproduced from each (signature details named).
3. The Discrepancies table, final state (from `FIDELITY.md`).
4. The Checks list from `FIDELITY.md`: every line has a result or **UNTESTED** with the reason.
5. What needs real material (images, copy, data, links) and every placeholder left in the page.

Copy written by you that states a fact about the business (process, timing, guarantees) counts as an invented fact unless it came from the brief: flag it or remove it.
