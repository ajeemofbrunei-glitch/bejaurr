# Bejaurr Stage 3, Phase 4: where it stands

26 December 2026, 9:20 PM Brunei time. The owner stopped the tests here, to go on from another account.

**Bandar's new roads are switched off and not live.** Nothing of Phase 4 is on `main` or on the test copy (`smoke`). It is all on the branch `stage3`.

## Rules the owner set
- Bandar goes live only on the owner's own yes, given after the pictures, and once every test drive passes.
- Keep `data-bn.js` as it is. New road data stays in its own files, with one switch for each area.
- No invented lane counts, speed limits or heights. Heights of flyovers and underpasses are estimates and stay marked as such.
- Free sources only. Nothing from the owner's patch zips is merged or uploaded.
- Order of areas: Bandar and the Temburong Bridge, Belait, Tutong, the rest of Brunei-Muara, Temburong.
- Look of the new Bandar: "The rest looks right" (9:07 PM, on the six pictures). Kiarong was to be closed on top; that is redrawn, and the owner said "Looks right" (9:27 PM). So the look is settled. That is not a yes to go live.

## What is built
| File | What it does |
|---|---|
| `road-engine.js` | road graph, turn rules, routes, matching the car to a road and level |
| `roads3-game.js` | puts the new roads into the game: planner, auto drive lanes, levels, walls, traffic, paint, underpasses, tunnels |
| `data-bsb-topology.js`, `data-bsb-heights.js` | Bandar's roads and heights (Phases 2 and 3) |
| `data-bsb-ground.js` | ground heights where the game had none (from `tools/build_ground.py`) |
| `tools/apply_switch.py` | puts 70 small changes into the game's `index.html`, behind the switch. Stops if a place isn't found |
| `stage3/switch.patch` | the same changes as a patch for `main` at 7d332bb |
| `stage3/areas.json` | the edge of the area (`tools/find_edge.js`) |
| `tests/roads3/game/` | the test drives: scripts and the list of 95 drives |

To try it: copy the game, run `python3 tools/apply_switch.py index.html`, put the five new files beside it, and open it with `?roads3=bsb`. Without that it is today's game.

## Results so far (`stage3/results/phase4/drives.json`)
- 95 test drives, before the last fixes: 92 finished, 2 hit another car, 1 got stuck, 22 drove the wrong way for some seconds at the end.
- The 34 that had any fault, again on the new `main` (7d332bb): 33 finished, with no wrong way, no crash and no wrong level.
- The stuck one (Jalan Subok) and two drives that were held at a side rail, after two more fixes: all 3 finished.
- So each of the 95 has finished at least once, but **not all in one run with the last code**.
- 400 random routes: none broke a turn rule.

## Update, 26 December 2026, 10:40 PM Brunei time (branch `stage3-next`)
Still off and not live. Done on `main` at 81e7848 plus the switch, with a Node test driver (no graphics):
- Stores' driveways join the new roads. Before, auto drive to McDonald's Lambak circled in the back streets.
- Lamp posts on the ground no longer come up through a flyover (two places: 69550,-38245 and 65637,-37308).
- Kuala Belait and Bangar trips, both ways, arrive on auto. The town drive keeps auto on.
- All 95 drives in one run with the last code: none crashed or drove the wrong way; two light touches with other cars.
- Switch off: 484 random routes identical to `main`.
- Phase 3 tests all pass again. Kiarong driven on auto in both directions.

Items 1, 2, 3, 5 (Phase 3 part) and 6 below are done. Of 4, the routes are compared, not the open trips. Of 7, by hand is not done. 8 and 9 are open.

## Still to do, in this order
1. **Two long trips find no route:** Bandar to Kuala Belait and Bandar to Bangar both said "no way found" on the first try. Not looked into yet. The goal is outside the area, so look first at planning across the edge (`plan`, `plan0`, `doors` in `roads3-game.js`).
2. Drive the 5 closed Bandar trips on auto (`kb-bsb`, `bsb-kb`, `bsb-bangar`, `bangar-bsb`, `bsbtown`). They open by themselves when Bandar's switch is on.
3. All 95 drives again in one run with the last code.
4. Check that nothing changes with the switch off: the 484 journeys, and the open trips. Last done in Phase 3, before the Phase 4 changes.
5. All Phase 3 tests again, and tests for the edge and the 3D structures.
6. Take in `main` again after the 5 McDonald's are live, since they level the ground at Jerudong, Lambak and Sg. Tilong.
7. Drive through Kiarong from both ends with the closed roof, by hand and on auto. Only pictures were checked.
8. Small things: a narrow strip of light wall at the mouth of the short tunnel by the Raja Isteri bridge, and thin grass strips between some town lanes.
9. The guard that stops the GitHub jobs from overwriting `main`'s map files needs the owner's own yes.

## Tunnels on the map, all drawn closed
| Way | Where | Length |
|---|---|---|
| 45897575 | Kiarong, Lebuhraya Sultan Hassanal Bolkiah | 183 m |
| 87026844 | Kiarong, the other direction | 179 m |
| 528125376 | town end of the Raja Isteri Pengiran Anak Hajah Saleha Bridge | 53 m |
| 528125379 | the same, the other direction | 43 m |

The mouths are where the map's tunnel pieces start and end. Lamps, wall colours and depth are estimates.
