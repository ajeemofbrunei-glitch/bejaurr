# Brunei's fire, police and petrol stations

81 stations with models of their own: 19 fire, 25 police, 37 petrol. Until now they were plain blocks, or nothing at all.

- Switch: `STATIONS_ON` in `index.html`. `?stations=off` shows the game without them. After changing it run `node tools/files.mjs`.
- Drawing: `stations-game.js`. A station is made when the car first comes within 1.6 km and put away beyond 4.2 km. `places-game.js` passes over the plain buildings that a station takes the place of (one word changed).
- Data: `data-stations.js`, made by `python3 build_stations.py <ov folder> <game.json> <repo>`. `game.json` holds the roads and blocks of the running game with `?stations=off`. If a road near a station moves, make it again. A station that a road runs into is left out by the game itself.
- Outsides only. No emblem, crest, company name or company sign is copied. No inside, no security detail.

## Where it comes from
- Place, size and turn: building outlines and pump roofs of OpenStreetMap, Google Open Buildings and Microsoft ML Buildings, by way of Overture Maps 2026-12-16.0 (ODbL 1.0). A block is the outline's smallest rectangle; a pump roof is the outline itself.
- Fire stations: the photos on the Fire and Rescue Department's own page of stations (fire-rescue.gov.bn, seen 27 December 2026). Looked at for storeys, number of bays, roof, tower and colours. None copied.
- Police stations: photos by Pangalau on Wikimedia Commons, category "Police stations in Brunei" (CC BY-SA 4.0): Bandar, Bangar, Berakas, Gadong headquarters, Kuala Belait, Panaga, Sengkurong, Seria, Sungai Liang, Taman, Tutong. Looked at only.
- Petrol stations: Wikimedia Commons, category "Shell petrol stations in Brunei" (Tumasek and others). Looked at only. The company's shell and name are left out; the boards say STESEN MINYAK and KEDAI.

## Estimates
- The front looks to the nearest road; which side the real front is on is not in the map.
- Heights, windows, the way in, boards, flags, fences and the number of pumps are typical, not measured.
- No photo seen (`est`): Beribi fire station; the police stations and posts at Bebuloh, Kasat, Kiulap, Labi, Lambak Kanan, Lamunin, the highway, Limau Manis, Lumapas, Muara, Puni, Putat, Sungai Tujoh and Telisai. They have the usual look of their kind.
- `cp: 1`: the map has one block and no separate pump roof, so the front of the block is taken as the roof (9 stations).
- Seria police station: the pin stands between buildings; the largest one beside it, facing the road, is taken.
- Left out, because the map does not show which building it is, or it stands on today's road: the fire stations at Mentiri and SPARK, the police posts at Bebuloh junction and Lumapas jetty.
