# The streets of Bandar's districts

Gadong and Kiulap (live since 30 December 2026), then the RIPAS side, Mabohai, Beribi, Jangsak, the Batu Bersurat side, Menglait, and Berakas: Serusop, Anggerek Desa, Manggis, Lambak and Salambigar.

`streets.js` gives a built-up area its roadsides: kerbs, cut grass, and cars in the parking bays. The buildings themselves are in `places/<key>.js`, made by `tools/places/build_places.py`. One switch: `STREETS_ON` in `index.html`; `?streets=off` shows the streets as they were.

## Known
- Outlines, floors and shop names: OpenStreetMap and Overture (open building outlines of Google and Microsoft too).
- Heights: Google 2.5D Temporal, 2023. Roof colours: Sentinel-2.
- Parking bays and paved yards: OpenStreetMap.
- Kerbs in black and white, cut grass, palms, cream and peach shop fronts with dark red roofs: seen on open photos of Jalan Jame'Asr and Kiulap.

## Guesses
- Wall colours, windows and shop boards where no photo shows them.
- Which bays have a car in them (a bit over half), and its colour.
- Where exactly a kerb starts and ends on the small roads.
- Buildings whose outline stands on one of the game's roads are left out.
- Outlines found by machine (Microsoft, Google) stand only where the 2023 height data shows something as well; what these buildings are is a guess from size and height.
- The mosques in these areas: only the biggest dome is drawn. Serusop's gold dome was seen on a photo, its size judged by eye; Beribi's and Salambigar's were not checked.
- The police headquarters: colours after a photo, its curved front is not drawn.

## To add an area
1. Draw its outline in `ZONES` in `streets.js`, and list its place keys in `PLACES` there.
2. Add the keys to `PLACES_ON` and `PLACES_PACK` in `index.html`, and to `tools/places/build_places.py`.
3. Run `node tools/files.mjs`.
4. Check that no building or parked car stands on a road, let auto drive cross the area, and count what is drawn with and without `?streets=off`: it must not go up.

No road, route or traffic is changed by any of this.

Round Bandar (Tanjong Bunut, Rimba, Tungku, Lumapas): see [../places/AROUND.md](../places/AROUND.md). `P.mown` is asked for the grass: a zone, or the short verges that `P.verge` lays out.
