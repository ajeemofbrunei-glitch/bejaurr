# Kampong Ayer: walkways, jetties, planks and boats

Code: `ayer.js` (`window.BejAyer`), data: `data-ayer.js`, hooks in `index.html` (search `AYER`). Off for a test: `?ayer=off`. It needs Bandar's download, its real buildings and the Stage 3 roads. No road is changed and nothing here stops a car.

Photos were looked at only (Wikimedia Commons). No photo, texture or model from outside is in the game.

| Thing | Known, and from where | Guess |
|---|---|---|
| Walkways, 22.7 km | Their lines and names (OpenStreetMap, by way of Overture Maps 2026-12-16.0) | Widths, height over the water (2 m), planks or concrete: "Titian" and "Jambatan" are drawn as concrete with rails, the rest as planks |
| Blue water pipe, poles, solar lamps, black rails | That the village has them ("Jeti 1, April 2025", "Kampong Ayer 17 December 2023 07" and "87") | On which walkways, and where along them |
| 17 jetties | Their places, and the numbers 1, 2, 3, 5 (twice), 7, 10, 11, 16, 17 (OpenStreetMap). The map has no number for the other seven, so their sign says only JETI | Which way each one looks |
| The jetties' look: steep roof on four posts, green sign, steps to the water | Photos of Jeti 1, 6 and 16 (April 2025) | Roof colours of the others; the real Jeti 1 in the photo may be another village's Jeti 1, as the numbers are used more than once |
| Planks from the walkways to 661 houses | | All of it: each house gets the shortest way. 49 houses, most of them on the bank, get none |
| Boats: 214 tied up (143 on phones), 7 on the move (4 on phones) | The look of a water taxi ("Kampong Ayer (17969886393)") | Where they lie, their colours and their three rounds |
| Roofs of the houses | Low and flat-pitched (photos of 2015 to 2025) | How low: 22% of the width, 3.4 m at most; it was 42% |

The numbers of the houses, their places and outlines are as before. Not here: the promenade along Jalan Residency (also on the map), wires between the poles, mangroves, the villages south of Setia where the game has land instead of water.

## Build again

`python3 tools/ayer/build.py <folder with segment, infrastructure and building .parquet> data-ayer.js`, then `node tools/files.mjs`.

## How heavy it is, 30 December 2026

At phone size (412 x 915, Fast graphics) with the lighter copy (branch less-lag) taken in, eight views from each place, average, without and with this: wharf 382 and 392 draw calls, 0.65 and 0.68 million triangles; RIPAS bridge 329 and 348, 0.43 and 0.47; Edinburgh Bridge 446 and 449, 0.54 and 0.54; Sungai Kebun 290 and 296, 0.43 and 0.47; town centre 434 and 443, 0.68 and 0.69. The most in one picture, at the wharf: 643 before, 646 now. Loading: about 0.3 s more on the test computer.
Posts are copies of one shape in 500 m squares and leave the scene 900 m away (700 m on phones). The lamps are one set of soft points, seen at night only; there is no new light source. Nothing casts a shadow.

## Tests

- Offline copy with software graphics; no real phone.
- No walkway, jetty or boat stands on a road's surface; under the RIPAS bridge the walkway stops at the bank on both sides.
- The three rounds of the moving boats stay more than 40 m from every walkway and more than 20 m from every building, and over water.
- Auto drive from town to Sungai Kebun over the RIPAS bridge and back: no damage.
