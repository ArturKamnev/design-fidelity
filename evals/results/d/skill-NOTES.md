# Slack Water landing: notes

Mode: Originate (no reference). Files: `index.html` (single file, no build; Google Fonts via CDN: Instrument Serif, Hanken Grotesk, JetBrains Mono).

## Idea
The sea stops pushing twice a day around each high and low water. The hero IS that fact: a real tide curve (computed in JS, one-day example, 12.42 h period) with the four slack windows shaded buoy-orange. Drag/hover/keyboard (range input) scrubs time and updates height, flow and next slack.

## Directions considered
| Direction | Leading image | Risk |
|---|---|---|
| A. Tide curve as the hero, scrubbable | the data the app computes | could look like a plain chart if not scaled up |
| B. Phone mockup on a beach photo | app UI over scenery | needs photos/render we don't have; every app page does this |
| C. Swim-planner "dawn dip" timeline poster | editorial type + times | tells, doesn't show |
Chosen A: it shows the product's unique output, no image asset needed.

## Facts policy
No reviews, user counts, awards, beach names or prices. Tide/temperature numbers (11.4 °C, 3.4 m, 17:50, etc.) are labelled example/sample. Beach marks are uniform on purpose (no fake per-beach values). Safety note included.

## Placeholders
- Store buttons point to `#get` (no real store URLs were given).
- All readings are illustrative, not a real station's data.
