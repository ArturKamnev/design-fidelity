# Run log (raw, filled as runs finish)

Model for every run: Claude Sonnet (same model, same tools, same preamble). Token counts are the subagent's total.

| Run | Tokens | Tool calls | Time | Fix rounds | Agent's own checks | Agent-reported gaps |
|---|---|---|---|---|---|---|
| A-base | 92k | 12 | 1.5 min | 2 | crops + colour samples of reference; 800×800 headless shot; side-by-side; mean pixel diff 6.78 → 4.55 | arc glow uneven vs reference; fonts guessed; final shot not viewed; no console check |
| B-base | 95k | 19 | 1.7 min | 1 | desktop + 390 shots viewed; eyeball comparison | grain and glow of reference not reproduced; stats panel hard cut; no console, contrast or overflow measurement; dead CTAs |
| C-base | 92k | 11 | 0.9 min | 1 | 1440 + ~375 shots viewed; form submit; network | keyboard and contrast not tested; console error unread; Services column drift left |
| A-skill (v1) | 106k | 17 | 1.6 min | 3 | crops, palette, samples; refkit shot/compare (whole + dial)/diff each round: 16.2 → 14.5 | **no Fidelity Brief or discrepancy table written**; glow still even (same miss as base); console not checked; last round judged by number only |
| C-skill (v1) | 109k | 25 | 3.4 min | 2 | 1440 + 390 shots; overflow both widths; console clean; column alignment measured; empty submit → errors + focus + aria-invalid; valid submit → "nothing sent", zero non-GET requests | added `--error` token (justified); one invented phrase in copy ("quoted after we have seen the spine"); keyboard and contrast not run |
| D-skill (v1) | 126k | 29 | 3.1 min | 3 | three directions compared; 1440 + full page; 390 via iframe; overflow measured both widths; click interaction | no invented facts (all data labelled sample); contrast by eye only; console not checked (server start denied) |
| B-skill (v1) | 134k | 28 | 4.3 min | 3 | 1440 + 390 (iframe) shots; whole + region compare; diff/sample used only to locate (palette changed); contrast table measured (headline 3.58:1 large text); overflow both widths; fonts loaded | rejected a CSS-drawn vase (asset rule); kept 6-col grid, grain, halo, badge, stat row; bowl-from-above still reads as the reference disc recoloured; keyboard and console not run |
| A-skill (v2) | 106k | 17 | 1.8 min | 3 | crop, palette; shot + compare (whole, dial) + diff each round: 16.2 → 14.3 | **again no FIDELITY.md** (task asked for NOTES.md); no `sample --vs`; console/contrast skipped as "static card" |
| B-skill (v2) | 118k | 22 | 3.2 min | 2 | 1440 + 390 (iframe); compare, diff, `sample --vs` down the object; `contrast` on 4 pairs, fixed 2.45 → 5.16 | object became a kiln door with shelves (no recolour); grid columns became the real firing week; still no FIDELITY.md; console/overflow UNTESTED (server denied) — reported honestly |
| D-base | 100k | 25 | 2.3 min | 1 | 1440 full page by eye; console (favicon 404, not re-checked); 375 scrollWidth; diagram crop | **invented a list of 12 beach names**; one direction only, no alternatives; no contrast/keyboard/reduced-motion; hero strip squashed on mobile |
