# RPN Meragang

Most streets of Perumahan Negara Meragang were empty, because the run of `tools/houses` read the free map only up to latitude 5.02 there (longitude below 115.04). Its southern edge had its houses.

`houses/meragang.bin` adds 1,323 buildings, nearly all homes (1,371 boxes, 14 KB). It needs Bandar's download. Switch: `MERAGANG_ON` in `index.html`; `?meragang=off` shows it as it was. After any change run `node tools/files.mjs`. No road is changed.

| Real | Estimate |
|---|---|
| Place and outline (Microsoft 909, Google 412, OpenStreetMap 2), one or two storeys worked out from Google's 2023 heights (5.6 m or more is two; can be a floor wrong) | Roof colour (10 m satellite pixels, so white and green roofs mix with the yards; `houses.js` draws this file with `light`, which keeps the tile pattern and leaves out the orange of the roof photo, and lifts the colour by a third), roof shape, walls, windows |

Left out on purpose:

- 213 outlines under 2.5 m high in the 2023 heights (car porches, slabs, things that were gone).
- 7 that lie on a road of the game.
- Two round water tanks about 40 m wide.
- The estate's new mosque, at about 79844, -47364: the outlines there are of its building site in 2023, older than the building on the 2026 pictures. It is still to be built properly.
- The homes along Jalan Kapok beside the estate (about 330 outlines): they are in no housing area on the map. Same gap as the other kampongs.

Newer homes: Sentinel-2 pictures of 2023 and 2026 (middle value of 16 clear days each) show no new streets of houses in the estate. A single new or rebuilt house can't be seen at 10 m.

Build again: heights with `tools/tanah-jambu/heights.py` (box 77500, -48500 to 82500, -44500), satellite picture with step 1 of `tools/tanah-jambu/find_blocks.py`, then `python3 tools/meragang/houses.py <repo> <ov folder> <game.json> <work folder>` and `node tools/files.mjs`.

Outlines © Google Open Buildings (CC BY 4.0 / ODbL 1.0), Microsoft ML Buildings (ODbL 1.0), OpenStreetMap contributors (ODbL 1.0), through Overture Maps. Heights: Google Open Buildings 2.5D Temporal. Contains modified Copernicus Sentinel data 2023 and 2026. `houses/` is shared under the ODbL 1.0.
