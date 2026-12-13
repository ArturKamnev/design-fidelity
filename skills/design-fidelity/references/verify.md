# Verifying

"It looks right" is an impression. A check means a fresh capture next to the reference, with a result you can name.

## Capture

- Fresh build, fresh capture: hard reload or a cache-busting query (`refkit shot` does both). Wait for fonts and images.
- Use the reference's viewport, or its design width: 1440 and 390 for pages, both the first screen and the full page.
- Intro animations: capture the settled state (reduced motion or a `?shot` flag), plus separate frames for the motion.
- If your browser tool blocks `file://`, serve the folder (`python -m http.server`) or use `refkit shot FILE`.

## Compare: geometry, then details, then numbers

1. **Whole frame:** `compare REF SHOT`. If the aspect ratios differ, add `--align` (automatic, prints its match score) or `--shot-region` (by hand). Fix geometry (positions, sizes, line breaks) before judging colour.
2. **Each signature detail:** `compare REF SHOT --region <ref box> --shot-region <build box>`. Name every layer present in one and missing in the other. Then check *along* the detail: glows and rims fade unevenly.
3. **Numbers point, they don't judge.** `diff` gives a mean and a worst cell (≈15 is hard to see, >40 is obvious); never chase it with blur or noise. `sample REF <line> --n 15 --vs SHOT --align` across each glowing or graded edge: compare where the curve peaks, how fast it fades and what tone it passes through.
4. **Adaptations:** RGB distance means little after a palette change. Compare proportions on the grid, layer count, contrast steps and depth of falloff.

Track what differs in whatever form helps, a list in your notes being enough. Mark each item as a **loss** (a recognisable layer, behaviour or piece of evidence is missing), an **intentional change** or **minor**. Never report a match while a loss is open.

## Functional checks

In a real browser:
- the console has no errors and the network no failed requests;
- Tab reaches every control, focus is visible, the order is logical, and Escape closes overlays;
- contrast holds at the worst spot (`contrast` on a screenshot region; with CSS colours, `--fg/--bg`);
- there is no overflow (`scrollWidth === clientWidth`) at 390 and 1440;
- hover, selected, disabled, error, empty and loading states work. Forms validate and never fake a successful send;
- under reduced motion, final states show without movement.

## Mobile

Check at 390 × 844, and at 360 if the layout is tight.
- Meaningful objects survive the crop.
- Rows have no cut cards.
- Primary targets are ≥ 44 px.
- Text on images is re-checked for contrast.

Some headless browsers refuse windows narrower than ~500 px: use device emulation, and say which.

## Motion

One screenshot does not verify motion. Capture start, middle and end frames, or a recording. Try interruption, reverse and fast scrolling, resize, and reduced motion. Don't claim smoothness without measuring it.

## Stopping

Fix in batches and capture the same frames again. Stop when no loss remains, or after about three rounds. In the report, list what is still lost or unverified, and any copy you wrote that states a business fact not given in the brief.
