# Schools, health centres, mosques and balai ibadat that were missing

35 places with models of their own: 20 schools, 2 health centres, 6 mosques, 6 balai ibadat (prayer halls) and the Rumah Kegiatan Ugama of Kampong Bebuloh. The two in Bebuloh came later: tools/bebuloh/README.md.

- Switch: `CIVIC_ON` in `index.html`. `?civic=off` shows the game without them. After changing it run `node tools/files.mjs`.
- Drawing: `civic-game.js`. A place is made when the car first comes within 1.5 km and put away beyond 3.5 km, its name board too. A place that a road runs into is left out by the game itself.
- Data: `data-civic.js`, made by `python3 build_civic.py <ov folder> <game.json> <repo>`. `game.json` holds the roads and blocks of the running game with `?civic=off`. If a road near a place moves, make it again.
- Outsides only. No crest or emblem is copied.
- Their names in the search and on the map: `tools/more_places.csv` and `tools/checked_landmarks.csv`.

## Where it comes from
- The list: the check of 27 December 2026 (`bejaurr-missing-places/START.md`).
- That each school is open: the Ministry of Education's own lists of government and private schools, read on 28 December 2026 (moe.gov.bn). Health centres: the Ministry of Health's facility pages. Mosques: Tutong District Office's list of 2025, the religious affairs ministry, and pages on each village; each one also has a mapped building at its place.
- Place, size and turn: building outlines of OpenStreetMap, Google Open Buildings and Microsoft, by way of Overture Maps 2026-12-16.0 (ODbL 1.0), cut into rectangles where an outline is an L or a comb.
- The look: photos of schools, health centres and mosques in Brunei on Wikimedia Commons (most by Pangalau, CC BY-SA 4.0): Masin, Chung Ching, Kilanas, Muhammad Alam, Sahibul Bandar and Lumut schools; Sungai Liang and Sengkurong health centres; Sungai Hanching, Pintu Malim, Bunut, Bengkurong and Sungai Teraban mosques. Looked at only, none copied.

## Estimates
- No photo of these 33 buildings themselves was found. Storeys, colours, roofs, domes and minarets are the usual ones for such buildings, not measured. Only the plan on the ground is from the map.
- Which side is the front: schools and health centres look to the nearest road or to their free side; mosques have their porch opposite the direction of prayer.
- Nakhoda Abdul Rashid Menunggol school (1961) is drawn as a wooden school on posts, as an account of it says.
- On the river (`wet`): Bendahara Lama and Sungai Siamas schools stand on one mapped platform; the two rows of classrooms on it are a guess. The walks to the neighbours are too.

## Left out, and why
- Closed or not on the ministry's list: Bukit Sawat primary school, Alif school at Rimba.
- Inside army camps: Berakas Garison and Binturan schools.
- Not on the Ministry of Health's pages: clinics at Kampong Bolkiah and Sungai Bunga.
- Only by boat, outside the game's roads: Tanjong Kindana school, the mosques at Sungai Bunga and Pudak.
- One source for the position: Az-Zakireen mosque in Meragang (opened about 2022). It needs a pin.
- Already in the game: Muara health centre, Sinaut mosque, Wonder Kidz.
- Not in the search, though they stand there: the school and mosque at Menunggol. The village's roads don't join the rest of the game's roads (979 m apart), so auto drive finds no way.
- Name only, no model of their own: Syamde kindergarten and Jigsaw playschool (houses), the surau of Maktab Teknik Sultan Saiful Rijal and the balai ibadat of Sungai Pandan (which building it is, is not known).
