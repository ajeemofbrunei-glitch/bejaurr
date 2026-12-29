# Tanah Jambu

Players said the houses were missing. STKRJ Tanah Jambu itself had its houses (about 170). The estate beside it, Perumahan Negara Tanah Jambu, had empty streets, for two reasons:

1. Its northern streets: the run of `tools/houses` read the free map only up to latitude 5.02, so nothing north of that line came in (RPN Meragang and everything else up there has the same gap).
2. The terrace houses of Phase 7 (950 homes by the government's count) were built after 2023. They are on no free map yet, and the height data used to check machine-made outlines ends in 2023.

`houses/tanah-jambu.bin` adds 451 boxes: 188 terrace blocks and 242 other houses. It needs Bandar's download. Switch: `TJAMBU_ON` in `index.html`; `?tjambu=off` shows it as it was. After any change run `node tools/files.mjs`. No road is changed.

| | Real | Estimate |
|---|---|---|
| Northern streets | place and outline (Google, Microsoft), storeys from Google's 2023 heights | roof colour (10 m satellite pixels), walls, windows |
| New terrace blocks (`blocks.csv`) | that a block stands there, its middle and its length, within about 5 m, read off 12 clear Sentinel-2 pictures of April to December 2026 laid over each other | depth (12 m) and two storeys, both after the older terraces there; roof colour; walls, windows. Blocks closer to a road of the game than 6.5 m were moved back where there is room, by 8 m at most, and never stand closer than 2.5 m |

Rows marked `eye` in `blocks.csv` were read off the same picture by eye: blocks that touch each other or stand at a corner. Two rows beside the short street at 76700, -44460 were left out, because the older houses there and the picture don't agree.

Build again (Overture Maps 2026-12-16.0 and the work files named in `houses.py`): `python3 tools/tanah-jambu/houses.py <repo> <ov folder> <game.json> <work folder>`, then `node tools/files.mjs`. When OpenStreetMap or Overture has real outlines of the new blocks, use those and drop `blocks.csv`. `find_blocks.py` and `heights.py` are the scripts that made `blocks.csv` and `tj.pkl`; their paths point to a work folder.

Contains modified Copernicus Sentinel data 2026. Outlines © Google Open Buildings (CC BY 4.0 / ODbL 1.0), Microsoft ML Buildings (ODbL 1.0), OpenStreetMap contributors (ODbL 1.0), through Overture Maps. `houses/` is shared under the ODbL 1.0.
