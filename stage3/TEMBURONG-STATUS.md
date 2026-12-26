# Bejaurr: Temburong (Bangar, Puni, Labu, Batang Duri)

27 December 2026, Brunei time. **NOT live. On branch `temburong`, which is built on `brunei-muara`.** It goes live after Brunei-Muara or together with it, and only on the owner's yes.

## Files
`data-temburong-topology.js` (418 roads, 6,589 points, 11 turn rules), `data-temburong-heights.js`, `data-temburong-ground.js`, `data-temburong-land.js`; the area's edge in `roads3-game.js`; the switch `temburong` in `index.html`.

The area ends at the real borders with Limbang and Lawas, plus 10 m, so roads in Malaysia are left as they are in the game. The game keeps its own Temburong Bridge, and the junction where it lands at Labu (a circle of 700 m).

## Before and after (`results/temburong-diagnostic.md`)
| | Game before the rebuild | New roads |
|---|---|---|
| Public roads | 128 of 264 km | 264 of 264 km |
| Roads missing | 251 | 0 |
| Places where roads meet but aren't joined | 15, and 1 unclear | 0 |
| Wrong joins | 0 | 0 |
| Roads with the wrong direction | 38 | 0 |
| Roundabouts that run one way | 0 of 2 | 2 of 2 |

The 264 km include 52 km of the bridge, counted once for each direction. The middle column was measured at commit 5679694.

## Tests
- Road file 13 of 13, road graph 11 of 11, second method 2 of 2, acceptance tests 1 to 7 and 9 pass. Levels and turns pass. Turn rules in another language pass; one planned fault can't be tried, because no turn rule here runs over a road in between.
- 1,000 journeys inside Temburong: 987 found a way, none broke a rule. Of the other 13, 11 begin or end in a small estate (0.4 km, near 84761,-11639) that the map doesn't join to any road, and 2 end on the one-way road onto the bridge.
- 10 places can be driven to and back (`results/places-temburong.csv`). The map has no village point for Batang Duri, so the south end of Jalan Batang Duri is used.
- Edges: the only open main roads are at the border. The edge tool reports the two lanes of the Temburong Bridge as "cut between two areas"; that is the bridge the game keeps, and the drives below go over it.
- Steepest road 19%.
- Auto drive on Fast, all arrive with no hits: Bangar to Batang Duri and back, Bangar to Puni, Bangar to Piasau-Piasau.
- Auto drive over the Temburong Bridge to Bangar and back, on Fast and at normal speed: all four arrive. No hits at normal speed, and one touch from another car in Bangar town on Fast.
- Auto drive at normal speed with every district on: Kuala Belait to Jerudong Park and back, and Seria to Jerudong Park. All three arrive, 270 km, no hits. Two lights counted as red, which in this test includes going through on amber.

## Not known
- Not tried on a real phone. Memory after loading in a desktop test browser, with every district on: 749 MB (Tutong release 655, before that 895).
- Bridge heights are estimates.
