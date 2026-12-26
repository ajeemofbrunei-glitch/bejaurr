# Bejaurr: Sungai Tujoh, the coast road from Rasau to the border

27 December 2026, Brunei time. **NOT live. On branch `sungai-tujoh`, built on the live game (f3cb2ad).** It goes live only on the owner's yes.

- Files: `data-tujoh-topology.js` (52 roads, 415 points), `data-tujoh-heights.js` (no bridges here), `data-tujoh-ground.js`, `data-tujoh-land.js`; the edge in `roads3-game.js`; the switch `tujoh` in `index.html`.
- `road-engine.js`: an area without bridges no longer stops the game from loading. `roads3-game.js`: no guardrail in front of a lane that leaves straight on where the main road bends sharply. Only one place in the country is like that, the lanes of this border post.
- Roads: 19 km, none of them in the game before. They join Belait at the old open ends of Jalan Rasau–Sungai Tujoh and Jalan Kampung Teraban. The only open end left is the border itself, at (-26811, 2121).
- Tests: road file 13 of 13, road graph 11 of 11, second method 2 of 2, levels and turns pass, acceptance tests 1 to 7 and 9 pass. Three planned faults can't be tried here: the area has no roundabout and no turn rule of its own.
- 1,000 journeys between here and Belait: 998 find a way, none breaks a rule. Sungai Tujoh can be driven to and back from the town of Tutong (81.8 and 81.1 km).
- Auto drive, Kuala Belait to the border and back, 24 km each way: arrives on Fast and at normal speed. The first normal-speed drive back touched the guardrail named above; after the fix there were no hits. The way there at normal speed was driven before the fix, with no hits.
- Memory in a desktop test browser: 753 MB (live 749). Not tried on a real phone.
