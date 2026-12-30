# Places around Bandar (places-around.js)
Rimba Point, Hua Ho Tanjong Bunut, five mosques and Sengkurong's footbridge. Drawn with the ministries' tools (places-ministries.js, `P.kit`), so they need those. Switch: `AROUND_ON` in index.html, or `?around=off`.
Each has one far shape and one near shape (`one: true`): 2 or 3 meshes, 1,200 to 7,300 triangles close by, one picture of their own for all names. Parked cars join the streets' own set (streets.js), so they add no draw call.
Spots and outlines: OpenStreetMap (through Overture, 16 Dec 2026). Heights: Google Open Buildings 2.5D (2023) and the photos. Photos on Wikimedia Commons were only looked at, nothing copied; names are in plain letters, no store's logo is used.

| Place | Known from map or photos | Guess |
| --- | --- | --- |
| Rimba Point | outline, low white front with mustard shop fronts, slatted middle box with the tall sign, curved roofs with big boards at both ends, red covered walks, car park lanes, #Banar2Brunei letters | exact heights, the back and sides, which shop has which small panel, the south board's words, where along the lawn the letters stand |
| Hua Ho Tanjong Bunut | outline, red-brown and cream stripes, white frame round curved green glass, tiled canopy, black five-headed lamps, green-roofed small building, blue bus shelter | how the stripes sit on the outline, the back, the round sign (a plain H of our own) |
| Raja Isteri mosque, Kilanas | outline, grey with white pointed arches, blue middle, small dark blue dome, stepped minaret, three flagpoles, car park | sides and back, planted beds' sizes |
| Kampong Kilanas mosque | outline, two green roofs with a small gold ball, eight-sided minaret, teal gate, name board | where the minaret stands to the metre, the covered walk's shape, the back |
| Kampong Bengkurong mosque | outline, long yellow hall, gold cap, small minaret, gabled porch, green gate | the minaret's exact spot, the back |
| Kampong Bunut mosque | outline of the two halls, grey two-step roofs, gold balls, green stars, lattice porches | where the minaret stands, which wall has which porch |
| Ar-Rahman mosque, Tanjong Bunut | outline, silver-grey dome, slim minaret with blue panels, low front | sides and back |
| Sengkurong footbridge | place and stairs (map), white arch, red-brown roof in three steps, 4.5 m sign | the deck's height (the sign says 4.5 m clear, drawn a little higher), the feet are moved up to 2 m so that they stand off the game's roads |

Left as they were, because no free photo was found: the mosques of Rimba, Tungku and Lumapas.

## Streets and shops (streets.js, places/bunut.js, places/rimba.js)
- `bunut` (330 m round Hua Ho) and `rimba` (Eng Ho and Latifuddin complexes) are made by build_places.py. Known: outlines, floors, names. The white rows with purple roofs beside Hua Ho are after a photo. Other wall colours and shop boards are guesses.
- Zones `bunut`, `latif`, `engho` and `tungku` (Jalan Tungku, 15 m to each side) get kerbs and cut grass. Photos show those kerbs on Jalan Tungku.
- `P.verge`: in the kampongs of Tungku and Lumapas the grass is short within 8 m of small roads and houses; no kerbs. For Lumapas no recent photo was found: a guess, kept modest.
