# Buildings round the seven McDonald's

`places/` holds the buildings, yards and name signs within 350 m of each store. It holds no roads. Nothing here changes a road, a store or `data-bn.js`.

| File | What it is |
|---|---|
| `places/<store>.js` | What the game loads for one store. Made by the builder: do not edit by hand. |
| `inventory/<store>.csv` | Every building found: name, kind, latitude and longitude, height, floors, where each fact comes from, and why it was left out if it was. |
| `inventory/landmarks.csv` | Named places (shops, schools, mosques, clinics, banks) within 1 km of each store. |
| `looks/<store>.json` | Hand notes for single buildings (wall and roof colour, sign, style, source), by OpenStreetMap number. Edit this, then run the builder. |
| `places-game.js` | Puts the buildings in the game. |
| `build_places.py` | The builder. |
| `collect/` | The scripts that fetch the source data. |

## Switches

`PLACES_ON` in `index.html` has one switch per store, all off. To look at a store before it is approved, add to the address:

- `?places=gadong` (or `kb`, `seria`, `jerudong`, `airport`, `lambak`, `tilong`; several with commas)
- `?places=all` for all seven, `?places=off` for none

With a switch off, the game does not load that store's file.

## How a building gets in

1. Outlines come from OpenStreetMap first. A machine-made outline (Google or Microsoft) is used only where OpenStreetMap has none, it is over 40 m2, and the 2023 height data shows something at least 2.5 m tall there.
2. An outline is dropped if it overlaps one already placed, is the McDonald's itself, or already has its own model in the game.
3. Whatever would stand on a road, footpath, store or store car park in the game is cut away. If too little is left, the building is dropped. Roads are never moved.
4. At load, the game's old boxes within the area are taken out, so no building stands twice. Any new one that would still touch a road is left out.

## Data format of `places/<store>.js`

Lengths are in tenths of a metre from the store at `c` (x east, y south, metres in the game's own grid).

- `b`: buildings. `p` outline, `i` courtyards, `k` kind, `h` wall height, `f` floors, `w` wall colour, `r` roof colour, `t` higher parts as [outline, height], `x` [first, count] in `hit`, `sign`, `band`, `look`, `dome`, `roofType`.
- Kinds: 0 plain, 1 house, 2 shop row, 3 shopping centre, 4 offices or hotel, 5 flats, 6 school, 7 mosque, 8 open roof, 9 shed.
- `hit`: turned boxes that stop the car: x, y, width, depth, angle x 1000.
- `pave`: paved yards. `bays`: painted parking lines.

## How exact it is

- OpenStreetMap outlines are drawn by hand over satellite pictures: usually within a few metres. Machine-made outlines are about as well placed, with a rougher shape.
- Heights: floors from OpenStreetMap where given, otherwise Google's 2023 height map (4 m detail). Low buildings can be wrong by a floor.
- Roof colours of buildings over 170 m2 come from cloud-free Sentinel-2 pictures, 2024 to 2026, 10 m detail. Smaller roofs get a colour typical for the area.
- Wall colours are not known from above. Where the inventory says "not known", the wall is a plain light colour.
- Shop fronts, windows, balconies and parking lines are typical, not copied from each building. Signs carry only names that are in OpenStreetMap; the side of the building they hang on is a guess unless the note gives a photo.

## Sources

- Outlines, names, floors, car parks: © OpenStreetMap contributors, ODbL 1.0; Google Open Buildings, CC BY 4.0 / ODbL 1.0; Microsoft ML Buildings, ODbL 1.0; all through Overture Maps release 2026-12-16.0.
- Heights: Google Open Buildings 2.5D Temporal, CC BY 4.0 / ODbL 1.0, year 2023.
- Roof colours: contains modified Copernicus Sentinel data 2024 to 2026.

The files in `places/` and here are shared under the ODbL 1.0.

## To build again

Run the scripts in `tools/places/collect/` from a scratch folder that has a `data` folder and `game.txt` (roads, boxes and store car parks printed out of the running game), in the order `ov`, `near`, `gobh`, `s2`, `prep`, `maps`, `park`. Then `python3 tools/places/build_places.py <data folder> <store> ...`. If a road near a store changes, print `game.txt` again and rebuild that store, so its buildings are cut to the new road.

Jerudong Park, the hospitals and BRIDEX: see [JERUDONG-PARK.md](JERUDONG-PARK.md).
