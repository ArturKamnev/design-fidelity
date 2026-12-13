# Results: with and without design-fidelity

**Setup.** Four tasks ([tasks.md](tasks.md)), each run by a fresh Claude Sonnet agent with identical prompts, tools and empty working folders. The only difference: the `skill` arm is told to read the installed `SKILL.md`. References A and B were made for this repo and had never been seen by any agent (sources in `fixtures/src/`, hidden from the runs). The skill was installed into a clean folder with `npx skills add`, with no access to any other design material.

**Iterations.** The skill went through three versions during testing (TDD for documentation: baseline → skill → fix the failures the runs exposed → re-run). The tables show the latest version that ran on each task; earlier runs are in [runs-log.md](runs-log.md).

**Caveat.** One run per arm per task. Treat differences as signals, not statistics. Pixel numbers come from `refkit diff` (mean |ΔR|+|ΔG|+|ΔB|, 0–765; lower is closer).

## Summary

| | Without skill | With skill |
|---|---|---|
| **A · reproduce a component** — mean diff, whole / dial | 13.3 / 44.3 | **12.3 / 31.1** (−30% on the dial) |
| **B · adapt to another brand** | product drawn as an SVG vase; reference's grain, glow and 6-column grid dropped; stats panel cuts the object | kiln door with shelves replaces the sun (the sun's stripes become kiln shelves); grid columns become the real firing week; grain, halo, badge, stat row kept; contrast measured and fixed (2.45 → 5.16:1) |
| **C · extend a design system** | clean reuse of the row pattern; console error left unread; no error states | form built from the site's own plate anatomy (paper tint, rule, offset shadow); one justified token added (`--error`); errors with focus + `aria-invalid`; zero network posts verified; console clean |
| **D · original direction** | phone-mockup hero (category default); **invented a list of 12 beach names**; one direction | three directions compared; interactive, keyboard-operable tide curve as the hero; no invented facts (all readings labelled sample) |
| Fidelity record / discrepancy table | never | written (A v3, with discrepancies and checks) |
| Checks actually run, as listed by the agent (median) | 4.5 | 7 |
| Self-driven fix rounds (median) | 1 | 2.5 |
| Human corrections needed afterwards | D: remove invented beach list | none found |
| Tokens per run (median) | 94k | 114k (+21%) |
| Time per run (median) | 1.6 min | 3.2 min |

## A — reproduce a complex component (unseen reference)

![A dial](results/a/compare-dial.jpg)

Both agents iterated with numbers. With the skill the agent wrote a fidelity record (measured geometry, discrepancies by class), profiled the arc edge with `sample --vs`, and got the dial 30% closer. The type is closer: thinner weight and tighter numerals. Both still miss the red halo at the top-right of the arc, and the skill arm's knob highlight is weaker. The skill arm wrote both of these into its own discrepancy table as open items.

Versions: v1 and v2 did not write the record, because the task already asked for `NOTES.md`. v3 makes the record a required output that may live in the requested notes file. After that change the record was written.

## B — adapt a reference to another brand (unseen reference)

![B](results/b/compare.jpg)

Without the skill, the agent kept the composition but drew the product as an SVG vase. It also lost the grain and the glow and broke the grid. With the skill (v2), the agent built an invariants/variables table. It rejected two directions: "kiln peephole glow" was too close to a recolour, and "drawn vase" was a homemade product model. It then translated the reference's devices into the client's world: the striped sun became a kiln door with shelves, and the six numbered columns became the firing week with Tuesday and Friday marked. The v1 skill run had produced a blue disc, which was close to a recolour. That result led to the "silhouette = recolour" rule.

## C — continue an existing design system

![C](results/c/compare.jpg)

Both results are tidy. The skill arm reads more like the original site, because the form card uses the hero plate's anatomy. It also verified behaviour instead of assuming it: errors, focus, `aria-invalid`, no network posts, a clean console, and column alignment measured in the browser. One phrase of copy was invented ("quoted after we have seen the spine"). The skill now says outright that process claims count as facts.

## D — original art direction, no references

![D](results/d/compare.jpg)

Without the skill, the hero is the familiar headline-plus-phone-mockup, and the page invents beach names. With the skill, the agent compared three directions and chose the one that shows what the app computes: a scrubbable tide curve with the slack windows marked. It used only facts from the brief.

## Asset gate

The image-capability rules were tested separately on five scenarios: 5/5 decisions correct, with no unnecessary questions. See [asset-gate.md](asset-gate.md).

## What the skill did not fix

- **Console and keyboard checks are still often skipped** when the agent cannot start a local server, though they are now marked UNTESTED instead of being passed over silently.
- **Fonts are still guessed by eye.** The skill gives a class → candidates table, but no agent overlaid glyph widths systematically.
- **The cost:** runs take about 1.2× the tokens and about 2× the time, spent on measuring and checking.

## Reproduce

```bash
# 1. make a clean folder and install the skill
npx skills add ArturKamnev/design-fidelity -a claude-code -y
# 2. for each task in evals/tasks.md, create runs/<task>-base and runs/<task>-skill with the inputs from evals/fixtures/
# 3. run the same prompt in both, adding the "read SKILL.md" line in the skill arm
# 4. score
python evals/score.py runs
```
