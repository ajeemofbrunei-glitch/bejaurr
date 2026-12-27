# Forest

`data-forest.js` says for every square of 60 m near the game's roads whether forest stands there. Source: ESA WorldCover 2021 (CC BY 4.0, © ESA WorldCover project, contains modified Copernicus Sentinel data 2021), read through the land cover layer of Overture Maps, release 2026-12-16.0. Build: `python3 tools/forest/build_forest.py <land_cover.parquet> <net.json> data-forest.js`.

Real: where forest stands. By lot: each stand of trees, its kind, size and exact place. The stands are cards painted in the game from the pictures of its single trees (Poly Haven, CC0). They keep 34 m from a road's edge and 14 m from a building, and stop no car. Made only within about 2 km of the car.
Off: `FOREST_ON = false` in index.html, or `?forest=off`.
