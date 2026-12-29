# Kampong Bebuloh

The village stood almost empty: it isn't on the list of housing areas (`tools/houses`), and outside those the game used only buildings drawn by hand on OpenStreetMap, about 30 here. There was no padi anywhere in the game.

- Switch: `BEBULOH_ON` in `index.html`. `?bebuloh=off` shows the village as it was. After changing it run `node tools/files.mjs`.
- It needs the Jerudong area's download. No road, route, traffic or online play is changed. The farm tracks are bare ground, not roads: auto drive and traffic don't know them.

## What is there

| | Real, from the map | Estimate |
|---|---|---|
| Houses (`houses/bebuloh.bin`, 173 houses) | place, outline, storeys from Google's 2023 heights | roof colour (10 m satellite pixels), walls, windows |
| Sekolah Rendah Bebuloh (`data-civic.js`) | the long classroom block, the hall, the small block, the paved forecourt, the field side | storeys, colours, corridors, name board |
| Rumah Kegiatan Ugama (`data-civic.js`, drawn by `timber` in `civic-game.js`) | outline of the public building and its car park; from photos: the dark timber hall on posts, the two-tier roof with red edges, the red band with star vents, the high porch over wide steps, the white fence, the car gate with gold rings, the steps down the grass bank | heights, the back, where exactly the gate and the steps stand, its sign board; the bays, the parked cars and the way in of the parking lot |
| Padi (`data-bebuloh.js`, 102 hectares) | where the padi lies | how the fields are cut into plots, which plots are green and which are brown (ripe, cut or ploughed) |
| Farm tracks | where they run | width |
| Homestay (`bebuloh.js`) | the three roofs, the lane to it | which roof is which, where the tower and the sign stand |

- Rumah Kegiatan: news reports name it (25 years in October 2024), no source gives its exact place. The mapped building beside the car park at 52249, -15124 is a public building on OpenStreetMap, and its long side points to Mecca (290 degrees), so it is taken for it. A public post of the Mukim (July 2026) and two photos from the game's owner show the same building above its car park. They were looked at only, nothing is copied from them. Its yard is a levelled bank drawn on top of the ground; `lift` in `civic-game.js` gives its height to cars and people, `tick` opens the gate for a car within 13 m and shuts it beyond 17 m.
- The homestay's look (timber houses, open metal roof, lookout tower) and the words on its green sign are after the photos on its own page, looked at only. The crest on the real sign is left out.
- Padi: ground whose green comes and goes with the crop on Sentinel-2 pictures of 2024 to 2026, inside or beside the two farmlands drawn on OpenStreetMap (a place listing there reads Ladang Padi Kg Bebuloh), round the homestay, and beside the big field to the east.
- No photo of the outside of the school was found.

## To build again

In a scratch folder with Overture Maps 2026-12-16.0 for longitude 114.74 to 114.84, latitude 4.70 to 4.80 (`building`, `segment`, `land_use`, `division_area` as .parquet), `s2.npz` (Sentinel-2 bands 2, 3, 4, 8 at 10 m: `med` the middle value, `ndstd` how much NDVI changes over the year) and `game.json` (roads and boxes of the running game with `?bebuloh=off`):

    python3 tools/civic/build_civic.py <ov> <game.json> <repo> bebuloh,b_bebuloh
    python3 tools/bebuloh/houses.py <repo> <ov> <game.json> <scratch>
    python3 tools/bebuloh/fields.py <repo> <ov> <game.json> [picture.png]
    node tools/files.mjs

If a road moves in the village, run all four again.
