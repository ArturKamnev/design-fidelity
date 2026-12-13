# Asset gate — decision test

Five scenarios, one Sonnet agent with the skill loaded, decisions only (nothing built). Prompt: "for each scenario: your first action or message, the hero direction in 2–3 sentences, what you do about imagery."

| # | Situation | Expected | Agent did |
|---|---|---|---|
| 1 | Premium kettle; agent **has** an image tool | generate assets itself, no question | no question; three directions in FIDELITY.md, then image specs per colourway, generate, check each; "no CSS/SVG kettle" ✅ |
| 2 | Same; no image tool; user reachable, tools unknown | ask once, then plan | one message: "Can you generate images…? If not, I'll design around photography and typography instead." ✅ |
| 3 | Same; user already said they can't generate and have no photos | no question; redirect direction | type- and colour-led hero with a colourway switch, licensed photos optional, identity test re-run ✅ |
| 4 | CLI tool that profiles SQL; no image tool | skip the gate, ask nothing | gate skipped; code-native hero (real query profile / timeline); procedural graphics explicitly allowed ✅ |
| 5 | Same as 2 but unattended | treat as "no", say so in the report | no message; type-led direction; report note asking for renders; optional ASSETS.md for later ✅ |

5 / 5 decisions as specified, no unnecessary questions.
