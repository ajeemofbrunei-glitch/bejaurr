# Miri, from the border at Sungai Tujoh to Emart Riam

Switch: `MIRI_ON` in `index.html` (on since 27 December 2026). `?miri=on` shows it as if downloaded, `?miri=ask` shows it as a download still to be made, `?miri=off` leaves it out. It is a download of its own ('miri' in `packs/`): a phone without it loads none of it.

- Roads, ground, water: `data-miri-*.js`, built with the tools of branch `stage3-next` plus `roads/stage3-tools.patch` (steps in `roads/mi1.sh`; paths in there are scratch paths).
- Buildings: `cand_miri.py`, `houses_miri.py heights|roofs|build`, `build_sites.py` (plans in `plans_miri.py`), then `pack.py` and `node tools/files.mjs`. If a Miri road moves, print the roads again and rebuild.
- Crossing and toll: `border-game.js`. Stops come from `st` in `posts/icqs.js` and `posts/mytoll.js`; Brunei's own are in the file.

Real: roads, lanes, booth and toll positions, building outlines and floors (OpenStreetMap, Google, Microsoft; heights Google 2023), Malaysian and foreign cars in separate lanes (UKAS Sarawak, 2026), toll free for Malaysian cars. The game's toll is $3 of Bejaurr money, the owner's choice (`TOLL` in both rewards.js).
Typical, not copied from photos: colours, signs and wording, booths, barriers, the Emarts' fronts, ASEAN Bridge height (11 m, estimate).
Money: the toll is $3 each way, and Brunei's EES $3 once a trip (`rewardEes`; the real charge is $3 a car each way, customs.gov.bn/faq_ees), so the Brunei exit post asks for $9 (`need()`); with less, the player is turned round. Home is never blocked: short at the toll in Miri means a free pass. Test: `online/test/toll-api.mjs`.
Emart Tudan follows the owner's photo (roof, canopies, sign on poles). Emart Riam has the same sign, the rest is still a guess.
Tested 27 December 2026: Kuala Belait to Emart Riam (58.8 km) and home (58.4 km) on auto drive with traffic, both arrive, no hits. Driven again in parts after the border changes: all arrive, one light touch with another car at -34018,26221, not seen again in three repeats. 905 of 1,000 journeys inside Miri find a way, 0 rules broken; the rest start or end on about 20 km of streets round Riam that the area's edge cuts off. JavaScript memory 354 MB with Miri, 336 MB without. Not tried: a real phone, two players online.

## 28 December 2026: the owner's audit and the wall
- Roads: `roads/area.py` and `mkmiri.py` now take in the end of the Miri By Pass (closed for new concrete from 14 November 2026 to 14 January 2027 only, dayakdaily.com; open in the game), Jalan Riam's culvert (open again since 11 December 2026) and the two junctions where cars turn round. Every road is cut at the edge line; what lies beyond, or can only be reached from beyond, is marked private: drawn, but no trip and no other car uses it. Run `roads/mi3.sh` (scratch paths; it needs a third fetch, `miri-raw3.json.gz`, of the way ids in ids3.json by planet_ways.py). 2,092 of 2,100 test journeys find a way (it was 905 of 1,000), 0 rules broken.
- Traffic lights: the marks 's' in data-miri-topology.js (33 points of the map, plus the Riam lights, known from the news) become 12 junctions in index.html (MS, `ap`: one stop line and one light for each lane that comes in). Before, the game read Brunei's list only and Miri had none. Watched 135 s each: nobody on red, no jam.
- The wall: `limit-game.js`, on the edge line of roads3-game.js, open towards Sungai Tujoh. Without the Miri download it stands at the end of Brunei's road instead. 368 tries at 91 roads, 29 and 90 km/h: never through. A car saved outside can drive in.
- Shops: `shops_miri.py` puts 23 real names (Overture Maps places) on boards; the spot on the row is as good as the map's point.
- Buildings: 9,742. Kuala Belait to Emart Riam 55.9 km, home 55.6 km on auto drive with traffic: both arrive, no hits. JavaScript memory 364 MB. Not tried: a real phone.

## 28 December 2026, later: passport, EES, radio, white lines
- Nobody passes without a stamp: `zone()` in border-game.js cuts the ground into Brunei, the strip between the posts and Malaysia; `shut()` closes every way over a line that the last stamp does not allow (round the booths, the wrong lanes, backwards). A fence shows the lines. 378 tries: none through. "Quick crossing" is for the toll only now. If a booth, its barrier or a road there moves, move the lines too.
- Other cars look for the booth along their own road, round the bend (`R3.ahead`): before, 4 of 31 reached Brunei's post too fast to stop, now none (12 minutes watched).
- Radio: RADIO_MY after Malaysia's stamp, RADIO_BN again after Brunei's (`radioLand`). The addresses come from radio-browser.info (checked there on 27 and 28 December) except Miri FM and Sarawak FM, whose address answers but was not listened to.
- White lines, Miri only (x below -26600): `clash()` in roads3-game.js keeps a line off every other road, a taper has one edge line. Brunei's roads keep the older rule.

## Teleport for the owner
`teleport-game.js`, behind … on the driving screen, only for the owner's own player: the server says so (`isOwner` in online/src/worker.js, `boss` in the rewards answer; test: online/test/owner-api.mjs). A teleport over the border counts as stamped (`BORDER.moved`), so the posts can be looked at from both sides.
