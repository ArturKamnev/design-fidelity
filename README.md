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
| ship the first concept that works | anything that is not the category default |
| recolour when asked to adapt | the reference's idea, and the client's identity |
| draw a product render with CSS/SVG when no image is available | believability |
| stop at "looks close" | everything a side-by-side comparison would have caught |

`design-fidelity` turns those into a short loop the agent follows on its own: **frame → analyse → brief → build the hardest detail first → assemble → compare → fix**.

## What it does

- **Reference analysis that measures.** Proportions on a grid, type matched by class and metrics, colour roles, and a *layer decomposition* of every signature detail — with cross-edge colour profiles, not guesses.
- **Reproduction without silent simplification.** The hardest detail is built in isolation and compared zoomed-in before it spreads. Recipes for gradient outlines with inner glow, glass, layered shadows, lit surfaces, arcs, grain, photo grading, hotspots.
- **Adaptation that keeps the idea.** An *invariants vs variables* table preserves the reference's relationships (scale, contrast steps, layer count, the job of each accent) while content and brand become the client's.
- **Design-system continuation.** Inventory first, reuse before inventing, no raw values outside tokens, states in the system's own language.
- **Combining references by role.** One page-language reference, section references, and a named reference for every key component and effect.
- **Original art direction.** A product-to-visual link, three genuinely different directions with named risks, an identity test, and a table of generic-AI tells with what to do instead.
- **An asset gate.** Before designing, the agent checks who can produce real imagery — itself, the user, or nobody — and adapts the direction instead of faking renders.
- **Visual QA.** Fresh captures, whole-frame and region comparisons, heat-map diffs, a written discrepancy table, functional checks (console, keyboard, contrast, overflow, reduced motion), up to three fix rounds, and an honest `UNTESTED` when a check could not run.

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

**Optional tooling.** The bundled `scripts/refkit.py` needs Python 3.9+ and Pillow (`pip install pillow`; numpy makes palettes better). Screenshots use a local Chrome, Edge or Chromium, or Playwright if installed. Without Python the skill still works: the agent uses its own browser tool and compares crops by eye — the method matters more than the tool.

## Use

The skill activates on its own for visual work. Or ask directly:

```text
Rebuild this card from reference.png as close as you can. Use design-fidelity.
Adapt this hero (hero.png) for our brand: <brand facts>. Keep what makes it strong.
Add a pricing section to site/ that looks like it was always there.
Design a landing page for <product>. No references — make it unmistakably ours.
This page looks AI-generated next to the reference. Find out why and fix it.
```

What you get back: a short **Fidelity Brief** (references by role, measured values, signature details with their layers and traps), the build, and a report with the **discrepancy table**, the checks that actually ran, and every placeholder left.

### refkit

```bash
python skills/design-fidelity/scripts/refkit.py grid ref.png
python skills/design-fidelity/scripts/refkit.py sample ref.png .09 .48 .25 .48 --n 15 --radius 0 --vs shot.png
python skills/design-fidelity/scripts/refkit.py shot index.html --size 1440x900 -o shot.png
python skills/design-fidelity/scripts/refkit.py compare ref.png shot.png --region .3 .25 .7 .65
python skills/design-fidelity/scripts/refkit.py diff ref.png shot.png
```

| Command | Purpose |
|---|---|
| `grid` | 10% grid for reading proportions |
| `crop` | zoom into a detail before naming its layers |
| `palette` | dominant colours and small saturated accents |
| `sample` | colour profile along a line; `--vs` compares the same line in your build |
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

One run per arm, so read these as signals. The cost is real: about 20% more tokens and twice the time, spent on measuring and checking.

## Structure

```
skills/design-fidelity/
  SKILL.md                 the loop, hard rules, rationalizations (~1.8k tokens)
  references/              loaded only when needed
    analysis.md            measuring a reference, layer decomposition, traps
    reproduction.md        build order, isolation, technique choice, fonts
    adaptation.md          adapt, combine, extend a design system
    art-direction.md       directions, identity tests, generic-AI tells
    assets.md              the asset gate, image specs, integrating images
    effects.md             recipes for light, glass, glow, grain, photos
    motion.md              motion by role, mechanisms, checks
    verification.md        capture, compare, discrepancy table, report
  scripts/refkit.py        measure and compare images (Pillow)
  assets/brief-template.md the Fidelity Brief
evals/                     tasks, fixtures, scoring script, results
scripts/validate.py        spec + link check for the skill
```

## Works with other skills

- **Copywriting skills** (e.g. `human-copywriting`) own the words; design-fidelity checks that copy fits layouts and states.
- **Project rules** (DESIGN.md, a design system, accessibility requirements) override any reference.
- With another design skill in charge of style, use design-fidelity for analysis, reproduction and verification only.

## Contributing

Issues and PRs welcome — especially new recipes that were verified against a reference in a browser, and eval tasks with references you own. Run `python scripts/validate.py` before opening a PR. Please don't add third-party screenshots to the repo unless their licence allows redistribution.

## License

[MIT](LICENSE). The eval reference images were made for this repository from the HTML in `evals/fixtures/src/` and are covered by the same licence.
