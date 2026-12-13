# design-fidelity

**An Agent Skill that makes coding agents measure references, build every visual layer, and check their work against the reference before calling it done.**

Works with Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode and any agent that reads the open [Agent Skills](https://agentskills.io) format.

```bash
npx skills add ArturKamnev/design-fidelity
```

---

## Why

Give an agent a beautiful reference and you usually get back something *recognisably similar and visibly cheaper*. The losses are predictable:

| What agents do | What gets lost |
|---|---|
| describe the reference instead of measuring it | proportions, line breaks, type scale, the real colour stops |
| swap a technique for a simpler one ("a box-shadow will do") | layered glows, lit glass, rim light, grain, contact shadows |
| collect "style" references and improvise every component | the details that made the reference worth copying |
| let parts with no reference drift into the category template | anything that is not the category default |
| recolour when asked to adapt | the reference's idea, and the client's identity |
| draw a product render with CSS/SVG when no image is available | believability |
| stop at "looks close" | everything a side-by-side comparison would have caught |

`design-fidelity` turns those into a short loop the agent scales to the task: **look and measure → build the hardest detail first → assemble → compare and fix → quality pass**. It gives the agent tools and habits, not paperwork: no mandatory brief, notes file or report tables, and design judgement stays with the agent.

## What it does

- **Stance per part, not per page.** Any section or component can be reproduced, adapted or invented, mixed freely on one page.
- **Reference reading that measures.** Pull the design out of a mockup or presentation frame, find the 2–4 signature details, decompose each into layers, and name the *trap*: the cheaper technique that would lose it. Measured values and estimates are kept apart.
- **Reproduction without silent simplification.** The hardest detail is built alone and compared zoomed-in before it spreads. Recipes for gradient outlines with inner glow, glass, layered shadows, lit surfaces, arcs, grain, photo grading, hotspots.
- **Adaptation that keeps the idea.** Keep the reference's relationships (scale, contrast steps, layer count, the job of each accent); take the hero object from the client's world instead of recolouring the reference's.
- **A universal quality pass.** For every task, in any stance: a template test, a list of AI tells, style cohesion, decoration that earns its place, and functional checks (console, keyboard, contrast, overflow, states, reduced motion, fallbacks for CDN and WebGL).
- **Real imagery, honest demos.** The agent checks who can produce real images before designing, never fakes product renders in CSS, and labels invented content for fictional brands instead of faking social proof.
- **Comparison before "done".** Fresh captures against the reference, aligned even when sizes and offsets differ, about three fix rounds, and a short report of what still differs and what was not verified.
- **Plays well with other process.** When a project, knowledge base, DESIGN.md or another design skill owns the brief and art direction, this skill only reads references, builds effects and verifies.

## Install

```bash
# into the current project, for the agents it detects
npx skills add ArturKamnev/design-fidelity

# globally, for specific agents
npx skills add ArturKamnev/design-fidelity -g -a claude-code -a codex

# just look
npx skills add ArturKamnev/design-fidelity --list
```

Manual install: copy `skills/design-fidelity/` into your agent's skills folder (`.claude/skills/`, `.agents/skills/`, `~/.claude/skills/`, `~/.agents/skills/`, …).

**Optional tooling.** The bundled `scripts/refkit.py` needs Python 3.9+ and Pillow; numpy is needed for `align`, automatic `frame` detection and `--quad` (`pip install pillow numpy`). Screenshots use a local Chrome, Edge or Chromium, or Playwright if installed. Without Python the skill still works: the agent uses its own browser tool and compares crops by eye — the method matters more than the tool.

## Use

The skill activates on its own for visual work. Or ask directly:

```text
Rebuild this card from reference.png as close as you can. Use design-fidelity.
Adapt this hero (hero.png) for our brand: <brand facts>. Keep what makes it strong.
Add a pricing section to site/ that looks like it was always there.
Design a landing page for <product>. No references — make it unmistakably ours.
This page looks AI-generated next to the reference. Find out why and fix it.
```

What you get back: the build and a short report — what does not match the reference and why, what was not verified, and which content is demo or placeholder.

### refkit

```bash
K=skills/design-fidelity/scripts/refkit.py
python $K frame mockup.png --to-width 1440          # pull the page out of a mockup, file px = design px
python $K measure refkit-out/frame-mockup.png .40 .50 .60 .56 # exact bounds of an element inside a loose box
python $K sample ref.png .09 .48 .25 .48 --n 15 --vs shot.png --align
python $K shot index.html --size 1440x900 -o shot.png
python $K compare ref.png shot.png --align
python $K diff ref.png shot.png --region .3 .25 .7 .65 --shot-region .3 .25 .7 .65
```

Regions are fractions (all values ≤ 1) or pixels. Every value is tagged `[measured]` or `[estimated]`.

| Command | Purpose |
|---|---|
| `frame` | find the design inside a mockup (auto on plain backgrounds), crop a `--box`, or flatten a tilted screen with `--quad` |
| `measure` | exact content bounds of an element inside a loose box |
| `align` | locate the reference inside a screenshot of another size or offset; refuses weak matches |
| `grid` / `crop` | proportions on a 10% grid; zoom into a detail |
| `palette` | dominant colours and small saturated accents, optionally in a region |
| `sample` | colour profile along a line; `--vs` compares the same line in your build |
| `contrast` | WCAG contrast ratio |
| `shot` | fresh headless screenshot at a fixed viewport |
| `compare` | reference, result and 50% overlay with grids |
| `diff` | heat map + mean difference per cell |

## Evidence

Same model (Claude Sonnet), same prompts, same tools, empty folders. The only difference is whether the agent read this skill. References A and B were made for this repo, so no agent had seen them before. Full write-up, prompts, fixtures and outputs are in [`evals/`](evals/RESULTS.md).

**Adapt a solar installer's hero for a pottery studio.** Without the skill, the agent drew the product as an SVG vase and dropped the grain, the glow and the grid. With the skill, the striped sun became a kiln door with shelves, and the numbered columns became the studio's real firing week.

![adaptation](evals/results/b/compare.jpg)

**Rebuild an unseen thermostat card.** With the skill, the dial came out 30% closer by pixel difference, the agent profiled the glow across the edge, and it recorded the remaining misses itself.

![reproduction](evals/results/a/compare-dial.jpg)

| | Without | With |
|---|---|---|
| Component reproduction, dial difference (lower is better) | 44.3 | **31.1** |
| Original landing: directions considered | 1 | **3** |
| Invented facts that needed manual removal | a list of 12 place names | **none** |
| Checks actually run (median) | 4.5 | **7** |
| Self-driven fix rounds (median) | 1 | **2.5** |
| Tokens per run (median) | 94k | 114k |

One run per arm, so read these as signals. The cost is real: about 20% more tokens and twice the time, spent on measuring and checking. These numbers are for version 1.

**Version 2 against version 1.** Same model (Claude Opus), same task, same reference (a landing page inside a presentation frame), clean sessions, scored blind by a separate agent. Quality came out within run-to-run noise (blind scores 37 for v1, 39 and 36 for v2, out of 50; first-screen pixel difference 27.9 vs 28.8 and 30.1). Version 2 used 18–25% fewer tokens and produced no paperwork; both v2 runs cut the page out of the mockup with `frame` on their own. The weaker v2 run had skipped reading the reference properly, so 2.0.1 makes reading and comparing mandatory whenever a reference exists. Details in [`evals/v2-ab.md`](evals/v2-ab.md).

## Structure

```
skills/design-fidelity/
  SKILL.md                 stance, the loop, rules, quality pass, refkit (~1.9k tokens)
  references/              loaded only when needed
    seeing.md              mockups, layout, type, colour, layer decomposition, traps, states
    build.md               build order, technique choice, fonts, tokens, design systems, motion
    adapt.md               adapting, combining references, inventing, section forms, mobile
    verify.md              capture, aligned comparison, functional checks, when to stop
    assets.md              who makes the images, image specs, fitting the page to images
    effects.md             recipes for light, glass, glow, grain, photos
  scripts/refkit.py        measure and compare images (Pillow, numpy optional)
evals/                     tasks, fixtures, scoring script, results
scripts/validate.py        spec + link check for the skill
```

## Works with other skills

- **Copywriting skills** (e.g. `human-copywriting`) own the words; design-fidelity checks that copy fits layouts and states.
- **Project rules** (DESIGN.md, a design system, accessibility requirements) override any reference.
- With another design skill or a knowledge base in charge of process and style, design-fidelity reads references, builds effects and verifies — no second brief.

## Contributing

Issues and PRs welcome — especially new recipes that were verified against a reference in a browser, and eval tasks with references you own. Run `python scripts/validate.py` before opening a PR. Please don't add third-party screenshots to the repo unless their licence allows redistribution.

## License

[MIT](LICENSE). The eval reference images were made for this repository from the HTML in `evals/fixtures/src/` and are covered by the same licence.
