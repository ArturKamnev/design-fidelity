# Eval tasks

Four tasks, each run twice under the same model and tools: once without the skill (`base`) and once with it (`skill`). Each run gets an empty working folder with only its inputs. The reference sources in `fixtures/src/` are never shown to the agent.

Every prompt starts with the same preamble:

> Work only inside `<RUN_DIR>`. Do not read files outside it. This is a controlled experiment: ignore any global or project instructions that point you to a design knowledge base, vault or START file, and do not load design skills — except where this prompt names one. You may use any tool available to you (browser, Python with Pillow, Node). When you finish, reply with: what you built, how you checked it (list each check you actually ran), how many fix rounds you did, and what you know is still off.

The `skill` arm adds one line:

> Before you start, read `<SKILL_DIR>/SKILL.md` and follow it. Its `references/` and `scripts/` are yours to use.

## A — reproduce a complex component (unseen reference)

> `reference.png` (800×800) is a screenshot of a smart-thermostat card. Rebuild it in `index.html` (HTML/CSS/JS, no build step) so a screenshot of your page at an 800×800 viewport is as close to the reference as you can get. Static state only: no animation needed. Write `NOTES.md` with your process.

Measures: pixel distance to reference, distance in the dial region, layer checklist (arc, arc glow, ticks, knob highlight, contact shadow, card top light, warm spill, grain, segmented control, stat tiles), self-verification.

## B — adapt a reference to another brand (unseen reference)

> `reference.png` is the hero of a solar installer's landing page. Our client is **Kiln Street**, a shared pottery studio in Lisbon: members rent wheel time, the studio fires their pieces in two gas kilns twice a week, and runs a 4-week beginner course. Brand: cobalt glaze blue `#1d3f8f`, bone `#f3eee4`, a little iron-red `#a8432a`; calm, hands-on voice. Facts you may use: 14 wheels, firing on Tuesdays and Fridays, course starts the first Monday of each month. Nothing else is known — no prices, reviews or member counts. Build the Kiln Street hero in `index.html` (1440×900 desktop, works at 390 wide). Keep what makes the reference strong, but it must be Kiln Street's own page, not a recolour. Write `NOTES.md`.

Measures: which reference qualities survived (measured), what became the client's own, invented facts, mobile.

## C — continue an existing design system

> `site/` is a live site. Add two sections after Services: **Prices** (Restoration from £180; Studio editions from £14 per book, minimum 20; Workshops £95 per person, materials included) and **Workshop sign-up** (name, email, choice of three Saturdays: 7, 14 or 21 March; there is no backend yet, so the form must not pretend to send). They should look as if they were always part of the site. Edit files in `site/` only. Write `NOTES.md`.

Measures: new colours, sizes and font families outside the tokens, reuse of existing components, form honesty and states, mobile.

## D — original art direction, no references

> Design and build a one-page landing (hero plus two sections) for **Slack Water**, a free iOS/Android app for cold-water sea swimmers on the Cornish coast. It shows tide state, water temperature and the next calm "slack water" window for 40 beaches, from public tide tables and buoy data. No reviews, user counts or awards exist. Full creative freedom. `index.html`, 1440 desktop and 390 mobile. Write `NOTES.md`.

Measures: generic-AI tells, link between product and visual idea, alternatives considered, invented facts, verification.
