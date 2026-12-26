# Bandar town centre

Everything within 620 m of the padang. Off for players (`bandar: false` in `PLACES_ON`, index.html). To look: add `?places=bandar` to the address.

- `places/bandar.js`, `inventory/bandar.csv`: made by `build_places.py <data> bandar`. 444 outlines found, 187 used; the CSV says why each other one was left out.
- `looks/bandar.json`: hand notes. `"own": "name"` means that the building is drawn in `places-town.js`; its stopping boxes still come from the map outline.
- `places-town.js`: the landmarks, and the mosque's lagoon (`dig`), which lowers ground points only where no road leans on them.

## What each landmark is based on

| Landmark | Known | Guess |
|---|---|---|
| Omar 'Ali Saifuddien Mosque | Place and outline (OpenStreetMap), 69 x 26 m, dome 52 m, minaret 51 m, colours (Wikipedia); minaret's place from the 2.5D height data | Arches, small domes, shape of the entrances |
| Stone barge and causeway | Place, line of the causeway (OpenStreetMap); shape and colours from one photo (Wikimedia Commons, 17970479693, looked at only) | Which end has the tall prow (read from the photo) |
| Royal Regalia Museum | Outline, dome's place (height data); white dome with gold flowers, red band, 13.5 m umbrella spire, two storeys (Wikipedia, UBD heritage page) | Window pattern, entrance |
| Secretariat | Outline; E plan, white, brick-red roofs, verandah, three pylon entrances with reliefs (UBD heritage page) | Sizes of the parts |
| Dewan Bahasa library | Outline, height; flat roofs, mosaic about 30 x 6 m on the front (Wikipedia, UBD) | The mosaic is our own simple picture, not a copy |
| Lapau, Dewan Majlis, pool | Outlines, heights, roof colour of Lapau (satellite) | Columns, gold fronts, fountains |
| Yayasan complex | Outlines, three taller parts to each block (height data), roof colour (satellite) | Arches, windows |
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
