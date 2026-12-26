# Bejaurr: rest of Brunei-Muara (Jerudong, Sengkurong, Kilanas, Lumapas, Pengkalan Batu)

27 December 2026, Brunei time. **NOT live. On branch `brunei-muara`, which is built on `tutong`.** It can only go live after Tutong, or together with it, and only on the owner's yes.

## Files
`data-brunei-topology.js` (3,396 roads, 23,911 points, 50 turn rules), `data-brunei-heights.js`, `data-brunei-ground.js`, `data-brunei-land.js`; the area's edge in `roads3-game.js`; the switch `brunei` in `index.html`.

## Before and after (`results/brunei-diagnostic.md`)
| | Game before the rebuild | New roads |
|---|---|---|
| Public roads | 358 of 890 km | 893 of 893 km |
| Roads missing | 2,038 | 0 |
| Places where roads meet but aren't joined | 43, and 5 unclear | 0 |
| Wrong joins | 15 | 0 |
| Roads with the wrong direction | 126 | 0 |
| Roundabouts that run one way | 3 of 17 | 17 of 17 |

The middle column was measured at commit 5679694.

## Tests
- Road file 13 of 13, road graph 11 of 11, levels and turns 14 of 14, second method 2 of 2, turn rules in another language 9 of 9, acceptance tests 1 to 7 and 9 pass.
- 1,000 journeys that start here and end anywhere rebuilt: 995 found a way, none broke a rule. The other 5 begin or end on a road that the map itself does not connect.
- 18 villages and all the Tutong and Belait places but Sungai Tujoh can be driven to and back (`results/places-with-brunei.csv`).
- Edges: every main road between Tutong, this area and Bandar runs through. Open main ends are only at the border and beyond Jalan Rasau.
- Auto drive on Fast: Kuala Belait to Bandar and back, Seria to Jerudong Park and back all arrive, 391 km. One hit near Telisai, by a car crossing the highway. After the fix, 253 km on Fast with no hits; in three of those four the test's time ended before arrival. (An earlier version of this page called 113 km of that normal speed. It was Fast.)
- Auto drives into McDonald's Jerudong's car park.

## Not known
- Not tried on a real phone. Memory after loading in a desktop test browser: 716 MB (live 895, before Bandar 640). Loading took 41 s on the slow test machine, against 36 s with Tutong alone.
- Bridge heights are estimates.
