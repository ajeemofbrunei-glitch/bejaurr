# The coast by Jerudong: The Empire, Polo Club, Jerudong Beach, Bukit Shahbandar

27 December 2026 (Brunei). In the game **switched off**, by the same switch as Jerudong Park (`PLACES_ON.jerudong` in index.html).
Outlines come from OpenStreetMap and Overture Maps, heights from Google Open Buildings 2.5D (2023), roof colours, sand, rocks, pool and woods from Sentinel-2 pictures (10 m).

| Place | Position (metres east, south) | Based on | Guess |
|---|---|---|---|
| The Empire Brunei | 59480, -40150 | Mapped outlines, measured heights; photos on Wikimedia Commons: [from the sea](https://commons.wikimedia.org/wiki/File:The_Empire_Hotel_Brunei.jpg), [glass hall](https://commons.wikimedia.org/wiki/File:The_Empire_Hotel_and_Country_Club.Brunei._(14717102559).jpg), [theatre building](https://commons.wikimedia.org/wiki/File:The_Empire_Brunei_21_December_2024_01.jpg): red hip roofs, wide curved eaves, glass hall with forked column heads, two towers | The open porch at the land entrance and its name, the round hall's roof, windows and balconies of the wings, which wing carries which small roof |
| Lagoon pool | 59340, -40220 | Shape from the satellite picture | The game's ground falls 14 m there, so the pool is in three steps. The real one is level |
| Golf course | 58300 to 60300, -39900 to -38700 | Mapped fairways, greens, tees, bunkers and water; 18 holes, Jack Nicklaus | Flags |
| Royal Brunei Polo & Riding Club | 56720, -37730 | Mapped buildings and three grounds; the club's name from map places | Look of the clubhouse. Lines and goals follow the usual size, 274 by 146 m, and 258 by 137 m on the third ground |
| Jerudong Beach and fish market | 57980, -38740 | Eight mapped halls (A to H), breakwaters and sand from the satellite picture | Look of the halls, the small boats |
| Bukit Shahbandar | 58985, -38960 | Mapped car park, stalls and paths; woods from the satellite picture | The entrance stone: there is a monument, but its look was not found. The towers are left out: their places were not found |

Pages read: [The Empire Brunei](https://en.wikipedia.org/wiki/The_Empire_Brunei), [Business Traveller](https://www.businesstraveller.com/tried-and-tested/hotel-check-the-empire-hotel-country-club-brunei/), [Bukit Shahbandar](https://en.wikipedia.org/wiki/Bukit_Shahbandar_Forest_Recreation_Park), [Jerudong Beach](https://www.takeyourbackpack.com/backpacking-in-brunei/visit-jerudong-beach/). No photo was copied.

## Files
New: `places-coast.js`, `places/jerudong-coast.js`, `places/empire.js`, `places/polo.js`, `places/beach.js`, `places/bukit.js`, `tools/places/build_coast.py`, `tools/places/collect/coast.py`, looks and inventories.
Changed: `index.html` (loads them only when Jerudong is on), `places-park.js` (shares its drawing tools), `tools/places/build_places.py`.

## Tests (desktop browser, not a real phone)

| Check | Result |
|---|---|
| Roads, stores, ground | Same 15,374 roads and 114,270 road pieces on and off (checksums match) |
| Buildings on a road, or inside another | None among the 113 new buildings and the 67 by the hospitals |
| Drives | From the fish market, the highway by The Empire and two points at the Polo Club to McDonald's Jerudong, and from there to Gadong: all arrived without a touch |
| Memory | 812 to 815 MB with everything in Jerudong on, 785 to 787 MB off |

The Empire's own drive is paved ground, not a road in the game: you can drive on it, auto drive does not. No road was added.
The two-player test was made with Jerudong Park only; no online code was changed since.
