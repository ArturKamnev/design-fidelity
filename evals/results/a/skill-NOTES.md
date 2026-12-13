# Thermostat card rebuild — fidelity record (Reproduce mode)

Goal: pixel-close static rebuild of reference.png (800x800). Stack: HTML/CSS + inline SVG built by JS; fonts from Google Fonts (Inter Tight 200, JetBrains Mono, Barlow, Inter).

## Measured decisions
| Where | Measured | Built |
|---|---|---|
| Card | x140-660, y80-720, radius ~48 | absolute 520x640, r48, top-lit radial + warm bottom spill |
| Dial | centre (400,368); arc r151, stroke 8; sweep 270deg from bottom-left, fill to ~51deg clockwise from top | SVG, round caps, orange gradient #ff6a38 to #ffc47c |
| Knob | r118, bezel to ~r127, ticks 55 (major every 5, lit ones orange) | radial gradient + top highlight ellipse |
| Tiles | 3 x 148x106, r24, gap 10 | hairline inset border + faint diagonal gradient |

## Signature details
1. Arc glow: layers = sharp gradient stroke + two blurred strokes (wide red-orange, tight orange); trap = single box-shadow.
2. Knob: dark bezel with ticks, lit dome, soft top highlight; trap = flat circle.
3. Thin gradient-clipped 21.5 with ring degree sign.

## Discrepancies
| Detail | Expected | Seen | Fix | After | Class |
|---|---|---|---|---|---|
| Arc glow | wide, red at top-right, faint yellow left | too yellow/tight early | reduced alpha, widened | closer, still a bit stronger on left | minor |
| Bezel | thin dark ring, ticks inside | too thick | r131 to r127 | ok | fixed |
| 21.5 size/position | narrower, glyphs lower-left | too large, right | 100px to 93px, shifted | within ~3px | minor |
| Knob fill | darker with strong top highlight | flatter/lighter | gradient retuned | closer | minor |
| Fonts | exact faces unknown | Barlow/Inter Tight guesses | none | stat/title glyphs slightly differ | minor |

## Checks
- Capture 800x800 via refkit shot: done.
- Whole-frame diff: mean d 15.2 -> 13.7 -> 13.3 (last tweak re-run, not re-viewed).
- Region compare of dial (2 rounds) + sample line across arc left edge: done.
- Console errors: none printed by shot; not separately inspected. Keyboard/contrast/mobile/states: UNTESTED (static fixed-size task).
Fix rounds: 3 (last small).
