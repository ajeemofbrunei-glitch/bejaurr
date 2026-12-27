# Tutong, Bangar, Muara, Sengkurong, Mulaut, Limau Manis, Lamunin

All seven are on for players since 27 December 2026 (`PLACES_ON` in index.html). To compare with the plain map boxes: `?places=off`.

- `places/<key>.js`, `inventory/<key>.csv`: made by `build_places.py <data> <key>`. The CSV gives the source and accuracy of each building, and why an outline was left out.
- `looks/<key>.json`: hand notes. `"own": "name"` means that the building is drawn in `places-towns.js`; its stopping boxes still come from the map outline.
- `places-towns.js`: the landmarks below, the running tracks in Bangar and Sengkurong, and the minarets' stopping boxes. It uses the drawing tools of `places-town.js`.

Outlines are OpenStreetMap's. Photos are on Wikimedia Commons and were looked at only: no photo or part of one is in the game.

## What each landmark is based on

| Landmark | Known | Guess |
|---|---|---|
| Hassanal Bolkiah Mosque, Tutong | Orange roofs, wide gold dome, blue and white saw-tooth band, wide white arches, blue and orange minaret with gold folds ("Hassanal Bolkiah Mosque 01, 02, 03") | North and east sides; sizes read from the photos; the minaret's spot, near a small outline by the gate |
| OG Complex, Tutong | The front ("Tutong Town 21 December 2024 10") | Long sides, back; the front is repeated at the back |
| Tower and mall behind it, Tutong | Two wings with gables, a taller stair tower between them, white and grey, banded mall ("Tutong Town 21 December 2024 10") | Exact heights, window pattern, the sides not in the photo. No name on it |
| Religious affairs office, Tutong | Long tan roof, pale green walls ("Tutong 19 February 2023 01"), matched to the outline by its place and roof colour | Its roof lantern is left out |
| Utama Mohammad Salleh Mosque, Bangar | Low mustard-brown hall, deep flat edge, flat pointed arches with green panels, small ribbed gold dome, brown and gold minaret ("Temburong 27 July 2023 62") | The three sides not in the photo; the minaret's spot, from a small peak in the height data |
| Pedestrian mall, Bangar (Lorong Pekan Bangar 3) | The lane's place from OpenStreetMap; six-sided shade trees on white lattice trunks in planters, honeycomb paving, two-storey shops each in another colour with white shutters and half-round vents ("New Pekan Bangar's Pedestrian Mall (2020-11-29)", "New pedestrian area, Bangar Town") | That the coloured shops are on the north side; the exact number and spots of the trees (six, evenly spaced); the order of the colours; no shop names |
| Government offices, Bangar | Pale walls, green roofs ("Temburong 27 July 2023 31") | Their arches are left out |
| Setia Ali Mosque, Muara | White folded roof rising from six arches a side, cream walls, low wings, white minaret with a gold cone ("Setia Ali Mosque 01, 02", 2024; "Masjid Setia Ali 20.05.2018", when the roof was dark); minaret's place from OpenStreetMap | South and west sides |
| Old town square, Muara (key `pekan`, its own circle beside `muara`) | The cream four-storey block with windows and balconies by turns, the orange and salmon three-storey block with a bare end wall, the white and the two cream blocks, the garden with palms, hedges, grey stone and lamp ("Pekan Muara 20.05.2018", which carries the camera's position, "Muara Town in 2024 01, 03"); outlines from OpenStreetMap | The backs; number of bays and shops; the exact shape of the garden and the spots of the palms; signs are left blank. The lanes across the square are car-park paving, not roads in the game |
| Sultan Sharif Ali Mosque, Sengkurong | Folded olive roof over the hall, green one behind, open gold domes with pointed arches, eight-sided white minaret ("Sultan Sharif Ali Mosque 01, 02, 03, 05", 2024, "in 2025 (DSCF0247)") | North side; the minaret's spot, worked out from the photos to about 5 m |
| Pengiran Muda Abdul Mateen Mosque, Mulaut | Outline, place and height of the high part | Everything else: no photo found |

The 2023 height data does not show thin minarets, and it is wrong for Sengkurong's hall, so the photos come first there.

Two buildings carry the name of what may be a private person on the map: left off the signs (Sengkurong, Limau Manis).
Not built for lack of a good picture or place: Tutong's keris monument, Bangar's Silver Jubilee arch and 1962 memorial.

## Tests, 27 December 2026 (desktop browser, software graphics; no real phone, no second player)

- Road points: same places and heights with all switches on and off (15,375 roads compared).
- No building box and no landmark part below 5 m on a road, checked in Tutong, Bangar, Muara and Sengkurong.
- Auto drives in these four towns: no building was hit in the last runs. Drives to a bare point often circle near it until time is up, with the buildings on and off alike. Two drives touched another car; the Bangar one also happens with the buildings off.
- An earlier run scraped a building at (37402,-21781) in Tutong while circling at its goal; it did not happen in the later run.
- After the pedestrian mall (evening of the same day): the game had left out 19 real buildings in these towns and 4 at the border posts, because its test for "stands on a road" also counted the empty space off a building's corner. The test now measures the true distance to the road, and outlines that are not quite straight get closer-fitting stopping boxes. All are back; all eight places checked again: no box or landmark part on a road, same 15,375 road points and heights.
- Muara's old town square (on for players since 27 December 2026, on the owner's yes): no box or landmark part on a road, no building twice where its circle meets `muara` and the port's post, same road points and heights, no page errors, normal and Fast graphics. Something about 60 m tall north-east of the square in the 2023 height data, very likely a silo, is left out: no picture found.
