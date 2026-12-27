# Miri, from the border at Sungai Tujoh to Emart Riam

Switch: `MIRI_ON` in `index.html` (off until the owner's yes). `?miri=on` shows it as if downloaded, `?miri=ask` shows it as a download still to be made, `?miri=off` leaves it out. It is a download of its own ('miri' in `packs/`): a phone without it loads none of it.

- Roads, ground, water: `data-miri-*.js`, built with the tools of branch `stage3-next` plus `roads/stage3-tools.patch` (steps in `roads/mi1.sh`; paths in there are scratch paths).
- Buildings: `cand_miri.py`, `houses_miri.py heights|roofs|build`, `build_sites.py` (plans in `plans_miri.py`), then `pack.py` and `node tools/files.mjs`. If a Miri road moves, print the roads again and rebuild.
- Crossing and toll: `border-game.js`. Stops come from `st` in `posts/icqs.js` and `posts/mytoll.js`; Brunei's own are in the file.

Real: roads, lanes, booth and toll positions, building outlines and floors (OpenStreetMap, Google, Microsoft; heights Google 2023), Malaysian and foreign cars in separate lanes (UKAS Sarawak, 2026), toll free for Malaysian cars. The game's toll is $3 of Bejaurr money, the owner's choice (`TOLL` in both rewards.js).
Typical, not copied from photos: colours, signs and wording, booths, barriers, the Emarts' fronts, ASEAN Bridge height (11 m, estimate).
Money: the toll is $3 each way, so the Brunei exit post asks for $6 (`need()`); with less, the player is turned round. Home is never blocked: short at the toll in Miri means a free pass. Test: `online/test/toll-api.mjs`.
Emart Tudan follows the owner's photo (roof, canopies, sign on poles). Emart Riam has the same sign, the rest is still a guess.
Tested 27 December 2026: Kuala Belait to Emart Riam (58.8 km) and home (58.4 km) on auto drive with traffic, both arrive, no hits. Driven again in parts after the border changes: all arrive, one light touch with another car at -34018,26221, not seen again in three repeats. 905 of 1,000 journeys inside Miri find a way, 0 rules broken; the rest start or end on about 20 km of streets round Riam that the area's edge cuts off. JavaScript memory 354 MB with Miri, 336 MB without. Not tried: a real phone, two players online.
