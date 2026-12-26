# Bejaurr: Tutong milestone (Pekan Tutong, Telisai, Lamunin, Kiudang, Tanjong Maya, and Belait's Labi and Kuala Balai)

27 December 2026, Brunei time. **LIVE since 27 December 2026, 05:50 Brunei time: `main` ef9f889, on the owner's yes.** The version before is f76bb75. Checked on the release copy: it loads without errors, 655 MB, and both Temburong Bridge trips arrive on Fast with no hits.

## What changes in the game
| File | What it is |
|---|---|
| `data-tutong-topology.js` | 1,897 roads, 26,092 points, 19 turn rules (OpenStreetMap, 21 December 2026) |
| `data-tutong-heights.js`, `data-tutong-ground.js` | road heights and ground heights |
| `data-tutong-land.js` | sea, rivers, lakes, woods and parks, in a file of their own. `data-bn.js` is not touched |
| `roads3-game.js` | Tutong's edge. In every rebuilt area: other cars give way when they turn out of a smaller road, wait clear of the lane, don't cut across the player to an exit, and drop back where lanes end. Also the Temburong Bridge fix |
| `index.html` | Tutong's switch, the lighter memory work (branch `less-memory`), auto drive picks its next road earlier when roaming, news entry |
| `sw.js` | new cache version |

## Before and after (`results/tutong-diagnostic.md`)
| | Game before the rebuild | New roads |
|---|---|---|
| Public roads | 318 of 1,175 km | 1,176 of 1,176 km |
| Roads missing | 1,177 | 0 |
| Places where roads meet but aren't joined | 47, and 3 unclear | 0 |
| Wrong joins | 5 | 0 |
| Roads with the wrong direction | 118 | 0 |
| Roundabouts that run one way | 0 of 9 | 9 of 9 |

The middle column was measured at commit 5679694.

## Tests
- Road graph: 11 of 11. Levels, turns and roundabouts: 14 of 14. Second method: 2 of 2. Turn rules worked out again in another language: 8 of 9. The ninth puts faults in on purpose, and one kind can't be tried here because Tutong has no turn rule that runs over a road in between. Belait had the same.
- 1,000 journeys starting in Tutong and ending in Tutong or Belait: 995 found a way, none broke a rule, 46.8 km on average.
- Roads that cross an area's edge (`results/edges-with-tutong.csv`): 32. 14 are joined and 18 end where the game has no road beyond. No gap, wrong way or step in height. 7 roads run straight through from Belait to Tutong.
- Places on the owner's list (`results/places-with-tutong.csv`): all 7 in Tutong and 9 of 10 in Belait can be driven to and back.
- The ten acceptance tests: see README_STAGE4.md in the Stage 4 ZIP, and `results/stage4-tests.txt`.
- Auto drive on Fast, Kuala Belait and Seria to Jerudong Park and back: all four arrive, 364 km together. One light touch with another car in Jerudong, on the old roads that are not rebuilt yet, and two lights counted as red, which in this test includes going through on amber.
- Auto drive, Seria to Kuala Belait and the Temburong Bridge to Bangar, both ways. On Fast: all four arrive with no hits. At normal speed: all four arrive, 121 km together, with one touch from another car in Bangar town, on the old roads there.
- Correction, 27 December, 05:35 Brunei: an earlier version of this page said that the four trips with no hits were at normal speed. They were on Fast: the test's speed switch did not work. It is fixed, and the normal-speed trips above are new runs.
- The trip test was corrected on 27 December. Before that it did not update which road the car was on, as the game does on every frame. That hid a fault in the live game: an invisible wall on the Temburong Bridge, there since the Bandar release (a6e1e78). The fix is on branch `bridge-wall` and is also in `tutong`. Trip results from before this correction, Belait's included, were made with the old test.

## Not known
- Not tried on a real phone.
- Memory after loading in a desktop test browser: 655 MB. Before Bandar went live it was 640 MB, and the live game is at 895 MB. Loading took 36 s against 29 s before Bandar in the same test, on a slow test machine.
- Bridge heights are estimates. Lanes and speed limits are there only where the map has them.
- Sungai Tujoh and Kampung Teraban at the border are still outside the rebuilt roads. So is everything in Temburong and the rest of Brunei-Muara.

## To go back
Put the files of the version before it back with a new commit, or open the game with `?roads3=off` for the old roads everywhere.
