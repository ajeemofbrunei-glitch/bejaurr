# Bandar riverside: two bridges, the mosque's gates, Dermaga Diraja, Taman Mahkota Jubli Emas

Code: `places-river.js` (`window.BejRiver`), hooks in `index.html` (search `RIVER`). Off for a test: `?river=off`. Without it the older, plainer town is drawn.
Coordinates in the module are town-local: game x minus 69230, game y minus -31500.

Photos were looked at only. No photo, texture or model from outside is in the game, and nothing comes from another game.

| Place | Known, and from where | Guess |
|---|---|---|
| Sungai Kebun (RIPAS) bridge | 622 m long, main span 300 m, tower 157 m; one tower with a gold dome, two legs over an island, one row of cables in the middle (Wikimedia Commons photos of December 2023; OpenStreetMap line) | Deck height (kept as the game had it, the real one is about 21 m), number of cables, the house at the tower's foot |
| Edinburgh Bridge | Line (OpenStreetMap); low white arches, white parapet with arched openings, black lamps, gold fans (Wikimedia Commons, December 2022; TripAdvisor) | Number of spans, place of the boat shelter |
| Mosque's gates and fence | Gate points, walks, garden strips and lagoon edge (OpenStreetMap). East gate after ten photos (Alamy 2C3EEHA, 2C3EEHC, 2C3EEH4, C25C9Y, 2B00B3R; Flickr 7942483146): mosaic pillars with green edges, white caps, the gold emblem, bronze plates, tall round-topped iron leaves, name wall, yellow and purple beds. North gate's leaves and walk (Wikimedia Commons 18585748022, Alamy GD0DH8, B3TC7A). White L-shaped colonnade south-east of the mosque: outline from the map's buildings, look from photos | Sizes are read from the photos. The north gate's pillars are copied from the east gate. The land south of the east gate is about 1.5 m wider than the map's line, so that the gate stands clear of the water |
| Gate of Taman Haji Sir Muda Omar 'Ali Saifuddien | Shape and colours (TripAdvisor and Alamy photos) | Exact spot and sizes |
| Lagoon road's fence | Black iron fence with spear tops on a low stone wall, hedge, palms, lamps with four round heads: street photos by raito on Mapillary, 20 February 2017, copied on Wikimedia Commons (looked at only) | Exact line (about 1 m inside the lagoon's edge from the map), places of the palms and lamps. The car park beside the lagoon is not drawn |
| Department of Syariah Affairs | Outline 55 x 18 m (OpenStreetMap). South front, east end, tower, porch: Wikimedia Commons April 2025, Alamy 2C3E78B and 2C3EEH1, beglobality.com | Sizes read from the photos to about 1 m; the north side is a copy of the south side |
| White department beside it | Outline (OpenStreetMap); south and east sides after Alamy 2C3E7BX | North part, west wing, the place of the high saddle roof |
| Dermaga Diraja | Outline, buildings and mosque of the wharf (OpenStreetMap); customs house and Brunei Energy Hub front, rail, sails (Wikimedia Commons) | The name wall, benches, pots, lamps, back sides |
| Taman Mahkota Jubli Emas | Outline, paths, footbridges (OpenStreetMap); arch of 1968, picture frame, welcome cubes, crescent on the footbridge (Wikimedia Commons) | Places of the playgrounds, round square, beds, pools and trees; sizes |

## What changes for driving

- The roads keep their lines. Only Edinburgh Bridge has new heights: it was a low bank of land, and now it is a level deck with a small hump. The river is opened under it in the drawn ground only (`t.low`).
- 17 boxes stop a car (gates, bridge rails, tower and so on); none stands on a road.

## Tests, 29 December 2026 (offline copy with software graphics; no real phone, no second player)

- 6,017 road points in and near the town: 44 changed height, all of them at Edinburgh Bridge.
- Auto drive over both bridges in both directions, round the mosque, by the wharf and past the field gate: all arrived with no damage, and as fast as before.
- Drawing: up to 4% more calls and 6% more triangles in the town, about 3 MB more memory, 0.3 s more at loading.

## Still missing round here

Mercu Dirgahayu 60 at the wharf, the gold ribbed monument north of the mosque, the small jetty with a gold dome on Sungai Kedayan, the footbridge over the mouth of the Kianggeh.
