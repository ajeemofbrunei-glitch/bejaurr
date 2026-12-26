# Bejaurr: Belait milestone (Kuala Belait, Seria, Lumut, Sungai Liang)

27 December 2026, Brunei time. **LIVE since `main` ed235aa, on the owner's yes (02:13 Brunei time).** The version before it is 538a326.

## What changes in the game
| File | What it is |
|---|---|
| `data-belait-topology.js` | Belait's roads: 2,538 roads, 15,665 points, 32 turn rules (OpenStreetMap, 21 December 2026) |
| `data-belait-heights.js`, `data-belait-ground.js` | road heights and ground heights |
| `data-muara-land.js` | Muara's sea, rivers, woods and parks, moved out of `data-bn.js` into a file of their own |
| `data-bn.js` | put back exactly as it was before the Muara release, because the plan says not to modify it |
| `roads3-game.js`, `index.html`, `sw.js` | Belait's switch and edge, news entry, new cache version |

The new roads end at Telisai and join the old Tutong roads there. Tutong, the rest of Brunei-Muara and Temburong still have the old roads.

## Before and after (`results/belait-diagnostic.md`)
| | Live game | New roads |
|---|---|---|
| Public roads | 590 of 779 km | 780 of 780 km |
| Roads missing | 351 | 0 |
| Places where roads meet but aren't joined | 292, and 10 unclear | 0 |
| Wrong joins | 20 | 0 |
| Roads with the wrong direction | 363 | 0 |
| Roundabouts that run one way | 0 of 25 | 25 of 25 |

The live column was measured at commit 5679694.

## Tests
- Road file: 13 of 13 checks pass. Road graph: 11 of 11 tests pass.
- 1,000 made-up journeys inside Belait: 997 found a way and none broke a turn rule or one-way road. The other 3 begin or end on small roads that the map source itself doesn't connect.
- The same test in Bandar (already live): 991 of 1,000, none broke a rule. The 9 were not looked into yet.
- Auto drive, all with no hits and no red lights run: Kuala Belait to Seria and back, Kuala Belait town, Kuala Belait to Jerudong and back (99 km each way), Sungai Liang to Jerudong.
- Bandar to Kuala Belait ran without fault but had 4.5 km left when the test's one hour ended, so its arrival is not confirmed.
- No named road from the owner's road list is lost. Three highways now have their Malay names.
- The test with faults put in on purpose missed one of them: way 285077451 made one-way the wrong way. The made-up drives probably never use that road. Not proven.
- `rules_check.py` stops on its own fault test for Belait, because that test expects a chain of rules that Belait doesn't have.

## Not known
- Not tried on a real phone.
- JavaScript memory after loading in a desktop test browser: 895 MB against 838 MB live (about 7% more). Loading time is the same.
- Bridge heights are estimates. Speed limits and lane counts are there only where the map source has them.
- 500 journeys between districts have not been run. They need the other districts' new roads.

## To go live, and to go back
It is live. To go back, put the files of 538a326 back with a new commit, or open the game with `?roads3=off` for the old roads everywhere.

## Next
Tutong, then the rest of Brunei-Muara, then Temburong. Run the check for open road ends at the edge before every release: a moved edge cut the coast highway once.

## Correction, 27 December 2026
The trip test used for this milestone did not update which road the car was on, as the game does. After correcting it, Kuala Belait to Seria and back, and Kuala Belait or Seria to Jerudong Park and back, all arrived again (with Tutong's roads on).
