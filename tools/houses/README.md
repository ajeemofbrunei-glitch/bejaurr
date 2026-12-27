# The houses of the housing areas

`houses/<area>.bin` holds the real mapped houses of Brunei's housing areas (STKRJ, RPN, perumahan, perpindahan, private estates) that the game's older building list leaves out. `houses.js` puts them in the game. No road, store, landmark or `data-bn.js` is changed.

- Switch: `HOUSES_ON` in `index.html` (off until the owner's yes). `?houses=1` tries them on one phone, `?houses=off` shows none.
- They need the area's download, like the other buildings there, and all the new roads on (they are cut clear of those).

## Which buildings

1. Every outline in an area of `reports/housing-areas.csv`, or in a residential area drawn on OpenStreetMap, within 110 m of a road of the game. Areas with no outline on the map are a circle that holds the buildings counted there.
2. OpenStreetMap outlines first. A machine-made outline (Google, Microsoft) only if it is 40 m2 or more and the 2023 height data shows 2.5 m or more there. Houses built after that and not yet on OpenStreetMap are therefore missing.
3. Anything the game already draws is left out. One exception: long rows in the housing areas that the game drew as flat-roofed blocks give way to the same outline drawn as houses.
4. Cut to stay 2.5 m or more from every road edge. If less than half is left, the house is dropped. Roads are never moved.
5. At load, houses inside a place with its own full model (`places/`, `posts/`) or on a store's ground stay out, so nothing stands twice.

## What is real and what is not

- Real: position, outline (as one to five boxes), floors (OpenStreetMap, otherwise worked out from Google's 2023 heights: 5.6 m or more is two storeys; can be a floor wrong).
- Estimate: roof colour (Sentinel-2, 10 m pixels, mixes with the yard on small roofs).
- Typical, not copied: wall colours, windows, roof shape.

## Weight

A house is 10 bytes to download. Every house is in memory as one small box (it stops the car and keeps trees out). The drawn shapes exist only for 512 m squares within 1.7 km of the car, and are let go beyond 2.2 km.

## File format

`BJH1`, number of squares (u16), square size in m (u16). Per square: column, row (i16), count (u16), 0. Then the houses, 10 bytes each: x, y in the square in 1/128 m (u16), sides in 1/4 m (u8, u8), angle in 180/256 degrees, floors (low 4 bits) and kind (0 house, 1 other building, 2 school), roof colour red and green, roof blue and wall colour number. Sides 0 mark an older block that gives way.

## To build again

In a scratch folder with `data/`: `tools/places/collect/ov.py` for `building` and `land_use` (saved as `ov_*.parquet`, and once more for longitudes 115.04 to 115.40 as `east_*.parquet`), `data/m32650.json`, and `data/game.json`, printed out of the running game by `dump.mjs` with `?places=off&posts=off&houses=off`. Then `cand.py <housing-areas.csv>`, `heights.py`, `roofs.py`, `build_houses.py <repo>`, and `node tools/files.mjs`. **If a road moves in a housing area, or the older building list changes, print `game.json` again and rebuild.**

Outlines © OpenStreetMap contributors (ODbL 1.0), Google Open Buildings (CC BY 4.0 / ODbL 1.0), Microsoft ML Buildings (ODbL 1.0), through Overture Maps 2026-12-16.0. Heights: Google Open Buildings 2.5D Temporal. Roof colours contain modified Copernicus Sentinel data 2024-2026. `houses/` is shared under the ODbL 1.0.
