# Brunei's public beaches: car parks, access roads, shelters and stalls

27 December 2026 (Brunei). In the game since the owner's yes of 27 December 2026 (`BEACHES_ON = true` in index.html; false takes them out for everyone). `?beach=off` shows none, for comparing.
Positions are game metres (east, south of 114.3175 E, 4.605 N). Nothing is placed where no source shows it.

| District | Beach | Middle | Roads and car parks | What stands there | Not found, or a guess |
|---|---|---|---|---|---|
| Brunei-Muara | Muara Beach | 84590, -47720 | Two mapped car parks, the mapped car park roads beside them, pale ground by the satellite | 18 small outlines as eight-sided shelters (a 2018 photo shows this kind), two long ones as stalls, two mapped buildings | Which of the outlines are stalls. The Brunei-Australia Memorial: place not found |
| | Tanjung Batu | 82545, -47895 | Mapped car park and its one-way loop | Mapped toilets and guard hut | The private land west of the breakwater is left out. No stalls found |
| | Meragang | 80485, -48080 | Last stretch of mapped road; grey ground at its end from the satellite | Marine Biodiversity Centre (mapped), small outlines as stalls and huts | Which small outlines sell food |
| | Berakas | 67060, -42850 | The game had both roads; bare ground at the road's end from the satellite | 21 outlines as shelters | Use of each roof. Stalls: none found |
| | Jerudong Beach | 57960, -38800 | Mapped seafront road, both ways | The row of small outlines between the road and the sand, and the row by the main road, as stalls. The market halls were there already | That the outlines are stalls and not boats |
| | Serasa | 82950, -43250 | Three mapped car park roads, bays on both sides; paved apron in front of the halls and inside the south loop read off the satellite picture | Water sports complex (blue roof north, white roof south, as on the satellite picture), Poni Divers, yacht club, two mapped halls as food stalls under a curved grey roof, two cream blocks with grey roofs, square shelters with dark brown roofs (photos) | Worked out from photos, within some metres: the welcome arch in front of the cream block south of the halls (photo 11 shows a hall right beside it on the left), the path and its lamps on the sea side of the halls (photo 09), rock walls on both shores near the camera points of panoramas 01 and 02, about 120 m each (where they end is not known). Short grass everywhere, as in every photo. Left out: the playground and the shelters along that path, seen in photos with no exact place |
| Tutong | Seri Kenangan | 35280, -22080 | Mapped car park; roadside parking on the landward side (photo and satellite) | Sinar Cahaya, Restoran Hjh Bibie Nuur, toilets, nine shelters along the beach road, one row of stalls | How far the roadside parking runs. Weekend stalls: places not found. Istana Pantai is left alone |
| | Telisai | 26790, -14460 | Mapped roads of Gerai Telisai; pale ground by the end of the beach road from the satellite | Three mapped rows of stalls and one hall at the junction, two huts by the park | The park's own huts and barbecue places: a page describes them, no source shows where |
| Belait | Liang Lumut | 15180, -7060 | Two mapped short roads; pale strip by the road from the satellite | Six mapped shelters, three small outlines | |
| | Sungai Liang | 18670, -8860 | Pale ground by the road from the satellite | Four small outlines, one larger building | Use of each |
| | Lumut Beach | 13450, -6250 | Pale ground at the park's corner and at the jetty from the satellite | Park shelters, one larger building, four small outlines by the river as stalls | The park's name stone: look known, place not |
| | Seria Beach | -40, -1200 | Mapped car park south of the Billionth Barrel, mapped sand track to the beach | One mapped building | No stalls found |
| | Kuala Belait (Pantaiku Ceria) | -11810, 1530 | Mapped track; sand where cars stand (photo) | Painted stalls (photo) on the outlines there, white open roof | |
| | Taman Jubli Perak | -13640, 1765 | Two mapped car parks | Row of outlines beside the car park as stalls, mapped pavilion, huts | Where in the mapped playground each piece stands |

Left out: **Temburong** has no public beach on the map or on the tourism site; its coast is mangrove, and Selirong is reached by boat. **Tungku**: no road to the sand is mapped, and a 2022 headline speaks of the stalls closing. **Penabai, Danau**: village shores with no public car park or stall found. **Penanjong**: beside the army's land. **Panaga**: private.

The look of every stall, its colours and its goods are made up, except where a photo is named. No name was made up. Trees stand where the satellite picture is dark green; their kind is a guess.

## Sources
Roads, car parks, outlines: © OpenStreetMap contributors (ODbL), Google Open Buildings and Microsoft ML Buildings by way of Overture Maps 2026-12-16. Ground, sand and trees: contains modified Copernicus Sentinel data 2025 to 2026.
Read, not copied: bruneitourism.com and explorebrunei.gov.bn beach pages, Wikipedia, TripAdvisor, brunei-beaches.blogspot.com, and photos on Wikimedia Commons (Muara Beach recreational area 20.05.2018, Serasa Beach 09 and 11, Serasa Beach (Panorama) 01 and 02, Serasa Beach Recreational Park, Seri Kenangan Beach 01, Belait Beach 30 May 2023 04).

## Files
`beaches.js` (drawing), `data-beaches.js` and `data-beach-topology.js` (made by `build_beaches.py` from `plan.py`). index.html: one switch and six short hooks. `roads3-game.js`: one line that names the new set of roads.
The 42 access roads (3.6 km) are OpenStreetMap's own shapes, joined at its own points. No road that was in the game is moved.

## Tests (desktop browser, not a real phone)
| Check | Result |
|---|---|
| Switch off | Nothing of the beaches is loaded; same 15,395 roads and 61,444 solid boxes as before |
| Switch on | 14 beaches, 42 roads, 179 more solid boxes; no page error, also with one area downloaded and with the older roads or plain buildings chosen |
| Drives | At every beach: on auto from a road 450 to 1,500 m away, by hand into bays or onto the ground, out again and back on auto. No crash. One light touch each in one of the runs at Telisai and on the way out of Berakas |
| On a road | No building or stall stands on a road |
| Weight | About 75,000 triangles for all beaches together; at five beaches the picture is within 6% of today's or lighter |
- Serasa again after the check of 27 December 2026: drove in, parked three times and left with no touch; 61,643 boxes and 15,437 roads with the beaches on, none of the new boxes on a road; 91,010 triangles for all beaches; switched off, still 61,444 boxes and 15,395 roads.
- Serasa shoreline: near the water the bay is laid again exactly over the corners of ground that stood out of it (they also show in the game without the beaches); sand and bare ground at every beach now lie exactly on the drawn land.
- Before going live, joined with the newest game (stations, public buildings, 99 landmarks): all 14 beaches driven to, parked at and left again; 61,931 boxes and 15,457 roads, none of the new boxes on a road; the nearest station or public building stands 50 m clear of the beaches' ground.
