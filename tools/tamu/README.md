# Tamu Kianggeh, Sungai Kianggeh and the buildings beside them

Switch: `TAMU_ON` in `index.html`; `?tamu=off` leaves the market, the lanes and the river as they were, for comparing.
The tower, the car park, Wisma Awang Ali Akbar and the temple are in `places-bandar.js` and `places-town.js` and have no switch of their own.

Files: `tamu.js` (halls, stalls, car park, walls, promenade, bridges, boats), `data-tamu-topology.js` (lanes and their heights),
`build_tamu.py` (makes the lanes from OpenStreetMap road data). After any change run `node tools/files.mjs`.

## Known, from free map data (OpenStreetMap and Overture Maps, ODbL 1.0)
- The four square halls: place, size and direction. The small end building at the entrance.
- Both channels of the river, the footbridge, the bus stop with a shelter, the car park lanes and which way they run, the arched entrance bridge.
- The outlines of PGGMB, its car park, Wisma Awang Ali Akbar and Teng Yun Temple; floors and heights where the map gives them.

## Seen in freely viewable street photos (looked at only, nothing copied)
- Two-tier pale metal roofs over open sides, rows of low concrete counters, umbrellas and goods on mats on the town side.
- Brown water between concrete walls, the pavers, the salmon band and white bollards, cream concrete rails by the road, the metal fence by the car park.
- PGGMB: pale slab, bands of glass, slanting roof, dark stair tower at its west end (north side only). Its car park: white open decks.
- Wisma Awang Ali Akbar: salmon with blue-grey glass and small pointed roofs. The temple's front faces the road, behind a blue and white gate.

## Guesses
- The sign "TAMU KIANGGEH", its wording, place and colours. The number of counters in each hall, what they sell, the people.
- The height of the roofs, of the walls and of the water. The height data saw roofs and treetops here, so 35 ground points were evened out by hand.
- Where the umbrellas, parked cars, lamps and boats stand. The guard hut's exact place. The bus shelter's length.
- PGGMB's south, east and west sides. The gate's exact place at the temple. The shed behind the halls.

## Left out
- The brick fountain with the crest: its place is not certain. Nobody can walk or drive into the halls; cars stop at their edge.
