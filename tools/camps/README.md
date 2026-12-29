# Brunei's army camps

Names on the map, outer fences, guard posts and automatic gates for the camps in public sources. Live since 27 December 2026 on the owner's word ("Get it live").

- Switch: `CAMPS_ON` in `index.html`, now `true`. `?camps=off` leaves them out on this phone.
- To take them out of the live game: set `CAMPS_ON = false`, run `node tools/files.mjs`, and push. With the switch off no road, map, wall or building changes.
- Drawing, the solid fence, the gates and the map: `camps.js`. A camp is built in small slices when a car comes within 3 km. Data: `camps-data.js`, made by `build_camps.py`: do not edit by hand.
- To build again after roads change: `node tools/camps/dump_roads.cjs <repo> ways.json`, then `python3 tools/camps/build_camps.py ways.json <repo>`, then `node tools/files.mjs`.
- Sources and how sure each camp is: `camps.csv`. Outlines: OpenStreetMap contributors, ODbL 1.0.

## What it does

- 15 names on the map. Nine camps also have a fence: Berakas, Bolkiah, Tutong, Lumut, Penanjong, Bangar, Tuker Lines, Sittang and Jalan Aman. Rimba Air Force Base has one too, and Muara Naval Base a short one at its front (see below). Four are names only: three have no public outline, and the Medicina Lines outline is only its airfield.
- The Rimba reserve camp is left out, because one source alone names it.
- No road is closed: every camp road is as it was in the game. Where a road crosses the fence there is a gate that swings open for any car that comes near (the player, other players, the traffic) and shuts behind it. 25 gates, and 13 guard posts.
- Jalan Padang runs through Tutong Camp with no gate, on the owner's word: a fence on both sides, gates on its side roads, and guard posts at the first and last of these (`OPEN` in `build_camps.py`).
- The fence keeps clear of every open road. Gates stand where a road crosses the outline. Fence, gate and board looks are typical, not copied from the real ones.
- The map shows a camp as a tinted area; its roads and building outlines show through, as on the open map.

## Guard houses, flats and barracks

- All of them are made-up designs. No real guard post position, entry layout or building use is copied or written in the data.
- The look is that of Berakas from the street, made after a photo the owner sent: white arch, small hut with a dark band, maroon wall with the name, clipped trees. Left out: the lookout tower, the barriers, the real crest and everything behind the front.
- The owner asked for the same guard post at every camp. At the others it is a made-up look, not a copy of the real gate: Tutong, Lumut, Penanjong, Tuker Lines and Jalan Aman. Bolkiah, Bangar and Sittang have no road in on the game's map, so they get the name wall only.
- The roundabout past the Berakas guard post is the open map's own. On it stands an old army vehicle on show, with chain posts, made after a photo the owner sent on 27 December 2026: a plain look-alike with no marks. Which way it faces is a guess. The rest of the photo (cones, sign, mast) is left out.
- Buildings inside: the plain outlines the game already had, plus 1,500 more in `camps-bld.js`, made by `build_buildings.py` from Overture Maps (OpenStreetMap, Microsoft ML Buildings, Google Open Buildings). Place and size follow the open map to about a metre. No use, name or height is written. Left out: anything under 30 m2 and anything more than 60 m from a road on the open map, so nothing that stands by itself inside a camp is shown.
- Long blocks at Berakas, Tutong, Tuker Lines and Lumut are drawn as flats or barracks. The look and the number of floors go by the shape's size alone, so they are guesses and say nothing about the real building. Two shapes at Berakas are 8 storeys, because two such blocks were in the news in 2015.
- Inner roads are the open map's, as the game already had them. Service roads are left out, as everywhere in the game, so Bolkiah and Bangar show buildings but no inner roads.

## Muara Naval Base and Rimba Air Force Base (added 29 December 2026 on the owner's word: "Yes, build both")

- Rimba, known: the outline is the open map's (OpenStreetMap w771869269). It stops about 155 m short of the runway and shares a line with the civil airport; that side has no fence (`AIRSIDE` in `build_camps.py`), so the runway, the airport and its terminal roads are untouched. The name in Jawi, Malay and English, the low white wall, the palms and the retired helicopter on show inside the gate are in public photos on Wikimedia Commons (3 June 2018 and 9 September 2023, taken from the road) and in the Wikipedia article.
- Rimba, made up: the guard post (the game's usual one), how long the wall is, where the palms and the helicopter stand and which way it faces. The helicopter is a plain look-alike with no marks. Barriers, the crest, the tower and all else in the photos are left out.
- Muara, known: the name, and a gate across Jalan Pelumpong on the open map (OpenStreetMap n4989608317). Muara Camp on Wikimapia is the same place.
- Muara, made up: the whole front, its colours and the 82 m of fence (`FRONT`). No outline and no photo of the front from the road was found. Nothing is coloured on the map for it, and nothing shows how far the base goes.
- No road is closed. At Muara the traffic and auto drive go through the gate on Jalan Pelumpong as before.
- The ground round both fronts is mown: `CAMPS.keep` in `clearSpot` (index.html) keeps wild trees and tall grass off it.

## Not sure

- Whether showing these camps in a public game needs anyone's permission could not be confirmed.
- Where the real gates stand: the gates are simply where the open map's roads cross its outline.

## Tests, 27 December 2026, in a headless desktop browser

- `?camps=off`: same roads (15,376), open road length (4,315 km) and signs (557) as main bee8ab9. With camps on the roads are the same too.
- Cars driven along every road through the fences, both ways, in the engine test: the gates let them through. 15,000 cars thrown at the fences from both sides: none got through except at a gate.
- In the game a car drove in at Berakas and out at Lumut with no bump. Gates opened for a traffic car about 30 m before it.
- Start-up is 1 to 2 s longer in a slow test browser that needs 48 s in all.
- Not tried: a real phone, two players online.
