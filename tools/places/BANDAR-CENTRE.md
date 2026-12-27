# Bandar town centre: shops, banks, offices and streets

`places-bandar.js` draws 36 buildings between the Post Office and the river after street photos, and the street furniture round them. It is loaded with `places/bandar.js` by the same switch (`PLACES_ON`, index.html). If it is missing or fails, `places-game.js` draws the plain blocks as before.

- Outlines and the boxes that stop a car come from `places/bandar.js`, and no road is moved. `own(i, ...)` takes over the look of outline number `i` in that file: if `places/bandar.js` is ever built again, check the numbers.
- The town lies on a slope in the height data. Each building keeps level floors; shop fronts, columns and walls run down to the street in front of them (`gl`), and `{ face, q }` says how high the ground floor stands against the lowest and highest point of the street.
- One wall panel is one rectangle. Its windows, tiles, shutters, bars or arches are worked out by the graphics chip (`panel`), so no pictures are loaded. All signs share one drawn picture (1024 wide). Boxes, columns and leaves are instanced. Small things (air-conditioners, awnings, flagpoles, railings, fence bars) are drawn only within 330 m of the car (170 m on phones).
- Signs are plain lettering, never copied logos, and only names read in the photos. Other boards stay blank.
- The fence of the town field stops a car, with open gaps at the clock corner, the south-east corner and between the two halves along Jalan Pemancha.

The photos were looked at only; none is in this repository. Wikimedia Commons, 2022 to 2025: "Pusat Bandar 19 February 2023" 01, 02, 05, 08, 09, 11, 22, 23, 24, 28; "Pusat Bandar 16 July 2022 04"; "Jalan Sultan Omar 'Ali Saifuddien, Brunei" 01 to 03; "Buildings along Jalan McArthur" 01, 04, 06, 07; "TAIB Head Office, Brunei"; the crossing with Jalan Cator; and one stock photo page for Teck Guan Plaza and Wisma Raya.

| No. | Building | Known | Guess |
|---|---|---|---|
| 42 | BIBD head office, Lot 159, Jalan Pemancha (bibd.com.bn) | Front: grey granite, two tall round columns, clock, plum gable with the name, dark windows; about 37 m high against its neighbour (the map data said 54) | Sides, back, entrance porch |
| 43 | Dar Takaful IBB Utama | Red-brown granite, green glass strips, gold cloth, name board, pink west side, bridge to BIBD | South side; the cloth has no words |
| 69, 79, 109, 49 | Bangunan Haji Ahmad Laksamana Othman, Wisma HHH, the blue shop, the painted row | East sides and the corner to Jalan Pemancha | South and west sides |
| 28 | Wisma Raya | East side: grid of deep windows, ten arches, Standard Chartered and Burger King | West and south sides |
| 52 | Teck Guan Plaza | East side and corner | West and north sides |
| 27 | Old shophouses, Bangunan Giok Tee | South side | The rest; boards are blank |
| 12 | Dar Takaful IBB | Beige walls, wide green glass band (seen from the square) | Ground floor, floors behind |
| 65 | Ar-Rahnu corner tower | White fins, brown glass, comb-like crown; height read from photos, about 36 m | Ground floor |
| 11 | Painted shop row, Jalan Sultan | Order of the colours, blue and orange corners, money changer | Middle lots' exact colours, east side |
| 9, 3 | Bangunan Pusat Komersial, bus terminal and car park | West and south sides, arches, decks, bridges over Jalan Cator | East side, exact place of the bridges |
| 17 | Kompleks Darussalam, Wisma Hajjah Fatimah | North and west sides, shop names | South and east sides |
| 22 | Front on the waterfront square | South side, tower | North side |
| 51, 38 | The old bank, Plaza Diraja Brunei | South and west sides | The rest |
| 19 | TAIB | West side | The rest |
| 8 | General Post Office | South side, Bank Usahawan porch | The rest |
| 6, 13 | Pavo Point, PGGMB | Colours, seen from afar | Nearly all |
| 32 | Low building on the waterfront square | North-east end | The rest |
| 20, 21, 23, 30, 31, 33, 35, 39, 45, 47, 60, 70, 156 | Outline and height only | Whole look: plain town shops in keeping with the others |

Streets: the black lamps with two bells, the red painted strip and white lines on Jalan Sultan south of Jalan Pemancha and on Jalan McArthur, the planted strip with cloud-cut trees and purple hedges to the north, palms on Jalan Cator, red bricks up to the shop doors, the white disc at the south end of Jalan Sultan, the stone square with grey lines and the iron fence of the field are after the photos; their exact places and numbers are not. The strips are found from the roads themselves, so they follow when a road changes.
