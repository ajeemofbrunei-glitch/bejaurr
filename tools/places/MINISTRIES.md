# The ministries (places-ministries.js)

Eleven ministry buildings, each drawn from its mapped outline (OpenStreetMap), the ground heights the game already has, and published photos. Only what anyone sees from the road or in a published photo is drawn. Crests are simple shapes of our own. No photo is kept in this repository; the list of photos and sources is with the research notes.

`MINISTRIES_ON = false` in index.html, or `?ministries=off` in the address, takes them all away again.

| Building | From the map or a photo | Estimated |
| --- | --- | --- |
| Prime Minister's Office | outlines, round hall on the north side, gate and name wall seen from Jalan Perdana Menteri | exact gate spot, the drive's first bend, heights, back side |
| Finance | tower and low block outlines, glass block turned in its square, four columns, pyramid | height (about 86 m to the column tops), car park rows |
| Economy, Trade and Industry | outline, the two sides seen from the junction | far sides, heights |
| Transport and Infocommunications | outline, front to Jalan Menteri Besar | back side, heights |
| Religious Affairs | curved slab and square hall outlines, colours | low curved wing on the west (not on the map), terrace wall, heights |
| Health | outlines, roofs, round-cornered tower | far sides, heights |
| Education | outlines of all wings, entrance on pillars, stair towers | back sides, heights |
| Development | outline, front to Jalan Pembangunan | sides, heights |
| Defence | outlines, central tower, road side only | fence line, heights. Nothing about how the site is guarded is drawn |
| Culture, Youth and Sports | outline, long front, name board | which long side is the front, board's exact spot |
| Home Affairs | outline, front to the padang | north side, heights |

Trees, parked cars, lamps and hedges are placed by eye. The Ministry of Foreign Affairs is not built: no clear daylight photo of its front was found.

How it loads: nothing is built until the player is within 3 km (plain shape) and 720 m (small detail), one part at a time, and it is thrown away again at 3.5 km and 950 m.
