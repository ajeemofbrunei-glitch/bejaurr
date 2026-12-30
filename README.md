# Bejaurr

A 3D driving game on the real roads of Brunei, in the browser. It covers all four districts, Belait, Tutong, Brunei-Muara and Temburong: about 15,000 roads (4,300 km) and more than 55,000 buildings, with traffic, real landmarks, place and home search, auto drive and online play with friends.

Play: https://ajeemofbrunei-glitch.github.io/bejaurr/

## What players see

The branch `main` is the live game. Checked on 27 December 2026, at commit 53600f8. The switches are in `index.html`; if this table and a switch disagree, the switch is right.

| Feature | Switch or place | Try it without |
| --- | --- | --- |
| Roads of all four districts, with flyovers, turn rules and auto drive | `ROADS3` | `?roads3=off` |
| Real houses in the housing areas | `HOUSES_ON`, `houses/` | `?houses=off` |
| Roof colours and house designs in the housing schemes | `data-roofs.js` | |
| Real buildings round the seven McDonald's, in the town centres, and in Jerudong Park | `PLACES_ON`, `places/` | `?places=off` |
| Kampong Ayer's walkways, jetties and boats | `AYER_ON`, `ayer.js`, `data-ayer.js` | `?ayer=off` |
| Streets of Bandar's districts, from Jangsak and Beribi to Gadong, Kiulap, the RIPAS side and Berakas: kerbs, cut grass, parked cars and the real shops | `STREETS_ON`, `streets.js`, `places/kiulap.js` and the others named there | `?streets=off` |
| Fire, police and petrol stations | `STATIONS_ON`, `data-stations.js` | `?stations=off` |
| Schools, mosques, clinics and offices that the map lacked | `PUBLIC_ON`, `data-public.js` | `?public=off` |
| 14 beaches with their access roads, car parks, shelters and food stalls | `BEACHES_ON`, `data-beaches.js` | `?beach=off` |
| Immigration posts | `POSTS_ON`, `posts/` | `?posts=off` |
| Road signs, speed limits, billboards, stop lines and lane arrows, worked out from the road map (`tools/signs/build_signs.mjs`) | `SIGNS_ON`, `data-signs.js` | `?signs=off` |
| Army camps: names, outer fences and gates | `CAMPS_ON` | `?camps=off` |
| Find a place and drive there | `find-game.js`, `data-search.js` | |
| Home search and a saved home | `home-search.js`, `data-homes.js` | |
| Game controllers: Xbox, PlayStation and others, for driving and the menus | `PADS_ON`, `pad-game.js` | `?pad=off` |
| Horns to choose from; all but the standard one are for game money | `HORNS_ON`, `horns.js` | `?horns=off` |
| Online play: friends, convoys, chat and walkie-talkie | `online/`, a Cloudflare worker. `node online/test/presence.mjs` checks who shows as online; `node online/test/local.mjs` runs the server on this computer | |

Only for trying out: `?bandar2=1` shows an older new look for Bandar.

What is estimated: most building heights, roofs, windows and colours, flyover heights, the look of the stations that no photo was found for, and the look of the beach stalls and where some of them stand. The spot of McDonald's Seria comes from a map search and is not confirmed yet.

## Working on it

- After changing any file that the game loads, run `node tools/files.mjs`. `node tools/files.mjs --check` tells whether the list in `index.html` is right. GitHub runs the same check on every push to `main`.
- Files that say "made by" or "built by" come from a script in `tools/`. Change the script or its input, not the file.
- Game metres: x = (longitude - 114.3175) * 110960.6 to the east, y = -(latitude - 4.605) * 110574, so y grows to the south.

## Credits

- Roads, road names, coast, rivers and building outlines © OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright). Seria read 21 December 2026 (data.js); Seria to Kuala Belait read 22 December 2026 (data-kb.js, built by tools/fetch_osm.py and tools/clip_map.py). Kuala Belait to Jerudong read 22 December 2026 (data-bn.js, built by tools/fetch_corridor.py and tools/merge_east.py; the game loads this one). Hills for the whole route from AWS Terrain Tiles, read 22 December 2026 (terrain2.bin, built by tools/terrain2.py).
- Bandar's new roads (data-bsb-topology.js, data-bsb-heights.js) are derived from OpenStreetMap, © OpenStreetMap contributors, and shared under the ODbL 1.0. Heights of flyovers and underpasses are estimates. Extra ground heights (data-bsb-ground.js) are from AWS Terrain Tiles.
- Buildings round the seven McDonald's (places/): outlines, names and car parks © OpenStreetMap contributors, Google Open Buildings and Microsoft ML Buildings, by way of Overture Maps; heights from Google Open Buildings 2.5D Temporal; shared under the ODbL 1.0. Roof colours: contains modified Copernicus Sentinel data 2024-2026. Details in tools/places/README.md.
- House roof colours in the housing schemes (data-roofs.js): contains modified Copernicus Sentinel data 2024-2026, read as estimates; Panaga 2000 Housing, Mengkubau and Lambak Kanan flats looks from photos. Details in tools/homes/DESIGNS.md.
- Find a place and the saved home (home-search.js, data-homes.js): housing areas, kampong boundaries, road names and house numbers © OpenStreetMap contributors, ODbL 1.0, by way of Overture Maps (release 2026-12-16.0), built by tools/homes/homes_data.py. Postcodes from the Buku Poskod, Jabatan Perkhidmatan Pos, 2nd edition, 2018. A saved home stays on the phone, and online play does not send the car's position within 300 m of it.
- Fire, police and petrol stations (stations-game.js, data-stations.js): outlines © OpenStreetMap contributors, Google Open Buildings and Microsoft ML Buildings, by way of Overture Maps, ODbL 1.0. The models are original; photos of the Fire and Rescue Department and photos by Pangalau on Wikimedia Commons were looked at, none is copied. Details in tools/stations/README.md.
- Public buildings and landmarks that the map lacked (data-public.js, part of data-poi.js): © OpenStreetMap contributors, ODbL 1.0, by way of Overture Maps. Sources of the landmarks in tools/checked_landmarks.csv.
- Houses of the housing areas (houses/): outlines © OpenStreetMap contributors, Google Open Buildings and Microsoft ML Buildings, by way of Overture Maps, ODbL 1.0. Details in tools/houses/README.md.
- Kampong Bebuloh (bebuloh.js, data-bebuloh.js, houses/bebuloh.bin): outlines, farmland and farm tracks © OpenStreetMap contributors, Google Open Buildings and Microsoft ML Buildings, by way of Overture Maps, ODbL 1.0; heights from Google Open Buildings 2.5D Temporal; padi and roof colours: contains modified Copernicus Sentinel data 2024-2026. Details in tools/bebuloh/README.md.
- Immigration posts (posts/): outlines and heights from OpenStreetMap, Google Open Buildings and Microsoft ML Buildings, by way of Overture Maps, ODbL 1.0. Details in tools/posts/README.md.
- Forest (data-forest.js): ESA WorldCover 2021, © ESA WorldCover project, CC BY 4.0, contains modified Copernicus Sentinel data, by way of Overture Maps. Details in tools/forest/FOREST.md.
- Kampong Ayer (ayer.js, data-ayer.js): walkways and jetties © OpenStreetMap contributors, by way of Overture Maps, ODbL 1.0; looks after public photos on Wikimedia Commons, which are not copied into the game. Details in tools/ayer/README.md.
- National Stadium, Istana Nurul Iman, Taman Persiaran Damuan, the convention centre and the teapot (places-stadium.js, places-istana.js, places-icons.js): outlines © OpenStreetMap contributors, ODbL 1.0; shapes after the owner's own photos and public photos, which are not copied into the game. Details in tools/places/.
- Army camps (camps.js, camps-data.js, camps-bld.js): outer outlines © OpenStreetMap contributors, ODbL 1.0; points and building outlines (camps-bld.js: OpenStreetMap, Microsoft ML Buildings, Google Open Buildings) from Overture Maps Foundation. Details in tools/camps/README.md.
- Beaches (beaches.js, data-beaches.js, data-beach-topology.js): car parks, roads and outlines © OpenStreetMap contributors, ODbL 1.0, Google Open Buildings and Microsoft ML Buildings, by way of Overture Maps; ground and trees: contains modified Copernicus Sentinel data 2025-2026. Details in tools/beaches/BEACHES.md.
- Hills from AWS Terrain Tiles (https://registry.opendata.aws/terrain-tiles/), smoothed into terrain.bin by tools/terrain.py.
- Live weather from Open-Meteo (https://open-meteo.com/), CC BY 4.0.
- Shop fronts: assets/facades/atlas.jpg is cut, straightened and resized from three photos on Wikimedia Commons: "Royal Military Police, Seria (1)" (https://commons.wikimedia.org/wiki/File:Royal_Military_Police,_Seria_(1).jpg) and "Seria (17012021)" (https://commons.wikimedia.org/wiki/File:Seria_(17012021).jpg) by DeltaSquad833, and "Seria 15 July 2023 03" (https://commons.wikimedia.org/wiki/File:Seria_15_July_2023_03.jpg) by Pangalau, all licensed under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). The Kuala Belait tiles come from a Mapillary street photo by kaartcam (https://www.mapillary.com/app/?pKey=770931486947597) and the Tutong tiles from one by raito (https://www.mapillary.com/app/?pKey=391210538600687), both CC BY-SA 4.0. Shop signs were left out. The atlas itself is shared under CC BY-SA 4.0.
- Asphalt grain and road-paint detail: assets/strada is converted (normal and roughness maps, resized) from chip.png and beads.png in Strada (https://github.com/Leonxlnx/Strada) by Leonxlnx and contributors, MIT license (assets/strada/LICENSE). The adaptive resolution follows Strada's idea.
- Photo textures from Poly Haven (https://polyhaven.com/), CC0, downloaded by .github/workflows/textures.yml into assets/tex.
- Cars: this work is based on "Generic passenger car pack" (https://sketchfab.com/3d-models/generic-passenger-car-pack-20f9af9b8a404d5cb022ac6fe87f21f5) by Comrade1280 (https://sketchfab.com/comrade1280), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: body textures turned into grey paint masks with the painted-in light taken out (tools/cars/relight.py), textures resized, wheels replaced by our own (wheels.js, tools/cars/slim.py). Files in assets/cars.
- Stinger '96: this work is based on "Stinger '96 - Low Poly model" (https://sketchfab.com/3d-models/stinger-96-low-poly-model-a9832fee5393460baf1675fade6f2f25) by Daniel Zhabotinsky (https://sketchfab.com/DanielZhabotinsky), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges, maker's names and plates taken out, wheels replaced by our own (wheels.js), by tools/cars/slim.py. File in assets/cars2.
- Phoenix '93: this work is based on "Phoenix '93 - Retro Styled Model" (https://sketchfab.com/3d-models/phoenix-93-retro-styled-model-e7626bef2217427ab2594c8f0e9e1317) by Daniel Zhabotinsky (https://sketchfab.com/DanielZhabotinsky), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges, maker's names and plates taken out, wheels replaced by our own (wheels.js), by tools/cars/slim.py. File in assets/cars2.
- Muscle Classic: this work is based on "Classic Muscle car" (https://sketchfab.com/3d-models/classic-muscle-car-641efc889e5f4543bae51d0922e6f4b3) by Lexyc16 (https://sketchfab.com/Lexyc16), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges, maker's names and plates taken out, wheels replaced by our own (wheels.js), by tools/cars/slim.py. File in assets/cars2.
- Cruiser '53: this work is based on "Low Poly Car - Cadillac 75 Sedan 1953" (https://sketchfab.com/3d-models/low-poly-car-cadillac-75-sedan-1953-2935f8faa5f64ce4a3bd65af0f925c21) by tedpermana (https://sketchfab.com/tedpermana), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges, maker's names and plates taken out, wheels replaced by our own (wheels.js), by tools/cars/slim.py. File in assets/cars2.
- Lowrider '64: this work is based on "Impala 1964 Lowrider" (https://sketchfab.com/3d-models/impala-1964-lowrider-c68508c056a34a34997992deb4355166) by mrkuza (https://sketchfab.com/mrkuza), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges, maker's names and plates taken out, wheels replaced by our own (wheels.js), by tools/cars/slim.py. File in assets/cars2.
- Box 4x4: this work is based on "Mercedes Benz G-class W263" (https://sketchfab.com/3d-models/mercedes-benz-g-class-w263-1a2a52b16cad4e618af347461817895c) by Lexyc16 (https://sketchfab.com/Lexyc16), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges, maker's names and plates taken out, wheels replaced by our own (wheels.js), by tools/cars/slim.py. File in assets/cars2.
- Skies and roadside plants: Poly Haven (https://polyhaven.com/), CC0. Skies are tone-mapped from their HDRIs, and plants are pictures rendered from their 3D models, by .github/workflows/assets.yml.
- Coconut palm, banana plant, bamboo clump and monstera: "Jungle" models by vinish.dev (https://vinish.dev/free-3d-models/jungle), CC BY 4.0. Changed: rendered into flat plant pictures from 8 angles.
- Wall plaster, clay roof tiles and concrete: Poly Haven, CC0. Lawn: Grass004 from ambientCG (https://ambientcg.com/), CC0.
- Engine sound: "racing car engine sound loops" by domasx2 on OpenGameArt (https://opengameart.org/content/racing-car-engine-sound-loops), CC0.
- Horns (horns.js): made in code from plain tones, no recordings. Melody and Telolet are our own tunes; La Cucaracha is a traditional Mexican song in the public domain.
- Live radio: played from the public streams of RTB (Nasional, Pelangi, Pilihan, Harmoni, Nur Islam FM) and Kristal FM, using hls.js (Apache 2.0) from jsDelivr. The streams belong to the stations.
- 3D rendering by three.js (MIT), loaded from cdnjs. GLTFLoader from jsDelivr.
- Cars, building heights, trees, grass and pumpjacks are original and invented; textures are drawn by the page.
- A house and car made from a photo (mine.js, mine-maker.js, mine-reader.js, assets/mine): the car bodies are the Generic passenger car pack by Comrade1280 (CC BY 4.0), packed smaller, with the shade in the body pictures evened out, repainted and stretched. Plaster, roof tile and metal pictures: Poly Haven and ambientCG, CC0. The sample house and car were described by eye from "Jalan 99 (Brunei) 01" by Pangalau (CC BY-SA 4.0) and "Toyota Hilux (eighth generation) (front), Serdang" by Two hundred percent (CC BY-SA 3.0), both on Wikimedia Commons; the photos themselves are not in the game.
- Lettering on the special number plate: Great Vibes by The Great Vibes Pro Project Authors, SIL Open Font License 1.1 (assets/style/great-vibes-OFL.txt).
