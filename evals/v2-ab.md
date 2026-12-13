# Version 2 vs version 1: A/B run

## Setup

- **Task (identical for every run):** invent a fictional brand (not crypto/Web3, not AI agents) and build a selling one-page site as static `index.html`, `styles.css` and `script.js`. The first screen closely reproduces the reference's composition and signature effects (a stepped gradient grid, a central object, block placement), adapted to the brand. The other sections are free, in the reference's visual language. Copy in Russian. No image generators or paid services.
- **Reference:** a landing page shown inside a grey presentation frame. It is third-party, so it is not included here.
- **Model and environment:** Claude Opus, medium effort, Claude Code desktop. Every run was a clean session in an empty folder holding only the reference and one copy of the skill. The global copy of the skill was removed for the duration of the test.
- **Scoring:** a separate agent scored the results blind. It saw screenshots at 1440 and 390 px plus the code, under neutral labels, with no notes files and no skill folders. Token counts come from the session transcripts.

## Results

| | v1 run | v2 run 1 | v2 run 2 |
|---|---|---|---|
| First-screen accuracy (1–10) | **8** | 7 | 6.5 |
| Whole-page visual quality | 7 | **8** | 7.5 |
| Originality and cohesion | **8** | 7.5 | 6.5 |
| Copy | 7.5 | **8.5** | 8 |
| Mobile | 6.5 | **8** | 7.5 |
| **Blind total (of 50)** | 37 | **39** | 36 |
| Defects (major / minor) | 1 / 8 | 0 / 6 | 1 / 6 |
| First-screen mean pixel difference vs reference (lower is closer) | 27.9 | 28.8 | 30.1 |
| Tokens, new input + output | 290k | 239k | 217k |
| Cache reads | 12.3M | 11.3M | 5.8M |
| API calls | 67 | 69 | 41 |
| Wall time | 17 min | 18.5 min | 8 min |

## Reading

- **Quality:** within run-to-run noise. The evaluator rated the gap between the top two as ordinary variance and its confidence in their order as low.
- **v1 got the closest first screen.** It reproduced the curved lower step edges under the arc and the satin material of the object. With one run, the cause is unclear: it may be v1's heavier analysis or chance.
- **v2 cost less and cut the paperwork.** It used 18–25% fewer tokens. v1 still wrote `FIDELITY.md` and a discrepancy table into its report; v2 wrote neither.
- **refkit v2 handled the mockup:** both v2 runs extracted the page from the presentation frame with `frame`, then compared and sampled against it.
- **Demo content:** every run labelled invented content and used no fake testimonials and no real company logos.
- **The two v2 runs differed a lot.** The faster one read only `effects.md` and skipped the reference analysis. Its outcome: a translucent object, more template-like sections, and 3D that depended on a CDN with no fallback. Version 2.0.1 responds by making `seeing.md` and `verify.md` mandatory whenever a reference exists, and by requiring a visible fallback for anything loaded from a CDN or rendered with WebGL. These two changes have not been re-tested.

## Limits

- **Sample size:** one v1 run against two v2 runs.
- **Run conditions:** the two v2 runs ran at the same time and briefly collided on a local port.
- **Mobile screenshots:** the headless screenshots at 390 px rendered wider than the viewport, so the evaluator re-checked mobile in a real 390 px browser.
