# Bandar town centre

Everything within 620 m of the padang. On for players since 27 December 2026 (`PLACES_ON`, index.html). To compare with the plain map boxes: `?places=off`.

- `places/bandar.js`, `inventory/bandar.csv`: made by `build_places.py <data> bandar`. 444 outlines found, 187 used; the CSV says why each other one was left out.
- `looks/bandar.json`: hand notes. `"own": "name"` means that the building is drawn in `places-town.js`; its stopping boxes still come from the map outline.
- `places-bandar.js`: the shops, banks, offices and streets between them, see BANDAR-CENTRE.md.
- `places-town.js`: the landmarks, and the mosque's lagoon (`dig`), which lowers ground points only where no road leans on them.

## What each landmark is based on

| Landmark | Known | Guess |
|---|---|---|
| Omar 'Ali Saifuddien Mosque | Place and outline (OpenStreetMap), 69 x 26 m, dome 52 m, minaret 51 m (Wikipedia); minaret's place from the 2.5D height data. South and west sides after two photos on Wikimedia Commons, looked at only: "The golden domed Sultan Omar Ali Saifuddin Mosque (18404293330)" and "Yayasan & SOAS Mosque": towers with lanterns and small domes, window grilles, groups of pointed arches, stone base, ribbed drum, dome with a white spire, green lantern light at night | North and east sides (mirrored), the minaret's lower part, sizes read from the photo to about 1 m |
| Stone barge and causeway | Place, line of the causeway (OpenStreetMap); shape and colours from one photo (Wikimedia Commons, 17970479693, looked at only) | Which end has the tall prow (read from the photo) |
| Royal Regalia Museum | Outline, dome's place (height data); white dome with gold flowers, red band, 13.5 m umbrella spire, two storeys (Wikipedia, UBD heritage page) | Window pattern, entrance |
| Secretariat | Outline; E plan, white, brick-red roofs, verandah, three pylon entrances with reliefs (UBD heritage page) | Sizes of the parts |
| Dewan Bahasa library | Outline, height; flat roofs, mosaic about 30 x 6 m on the front (Wikipedia, UBD) | The mosaic is our own simple picture, not a copy |
| Lapau, Dewan Majlis, pool | Outlines, heights, roof colour of Lapau (satellite) | Columns, gold fronts, fountains |
| Yayasan complex | Outlines; two rows of three separate buildings, about 26 and 38 m high to the ridge (height data); brown tiled floors that lean out, white columns, green windows, white eaves, grey gabled roofs, patterned band in the square, dark steps (photo "Yayasan & SOAS Mosque") | Street sides and south ends, the links, exact number of windows |
| Teng Yun Temple | Outline; red walls and pillars, Chinese roof with raised corners (seasia.co) | Roof colour, sign |
| Clock tower | Blue mosaic, four clocks, crossing of Jalan Sultan and Jalan Elizabeth Dua (Wikipedia) | Height; it stands about 13 m from its map point to stay clear of the road |
| Grandstands, fountain, waterfront square | Outlines (OpenStreetMap) | Looks |

Not built, because no reliable picture or place was found: Mercu Dirgahayu 60, the Coronation Arch, the Cendera Lambang Kenangan arch.

## Tests, 26 December 2026 (desktop browser, software graphics; no real phone, no second player)

- Roads: 129,644 road points have the same place and height with the switch on and off.
- No new building box or landmark part below 5 m stands on a road.
- Auto drive with the buildings on: 5 valid drives out of the town to Gadong and the Airport Mall, all arrived with no hits. Drives that end in town (Gadong to Bandar) circle without finishing, with the switch on and off alike: an older fault, not fixed here.
- Memory after loading and a tour of the town: 454 MB on, 453 MB off. Drawing the landmarks takes about 0.2 s once.
- The lagoon is short on its east side: the height data slopes up there and the road leans on it.

## Correction, 27 December 2026 (Brunei time)

The owner said that the Yayasan and the mosque did not look right. Both models were made again from photos. Checked again: road places and heights unchanged, no new part on a road; three drives out of the town arrived with no hits. A drive to a point in the town (69350,-31350) keeps circling about 100 m from it in our test, with the buildings on and off alike.
