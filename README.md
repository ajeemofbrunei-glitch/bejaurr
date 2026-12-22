# Bejaurr

A small 3D driving game on the real roads of Seria, Brunei, in the browser.

Play: https://ajeemofbrunei-glitch.github.io/bejaurr/

## Credits

- Roads, road names, coast, rivers and building outlines © OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright). Seria read 21 December 2026 (data.js); Seria to Kuala Belait read 22 December 2026 (data-kb.js, built by tools/fetch_osm.py and tools/clip_map.py). Kuala Belait to Jerudong read 22 December 2026 (data-bn.js, built by tools/fetch_corridor.py and tools/merge_east.py; the game loads this one). Hills for the whole route from AWS Terrain Tiles, read 22 December 2026 (terrain2.bin, built by tools/terrain2.py).
- Hills from AWS Terrain Tiles (https://registry.opendata.aws/terrain-tiles/), smoothed into terrain.bin by tools/terrain.py.
- Live weather from Open-Meteo (https://open-meteo.com/), CC BY 4.0.
- Photo textures from Poly Haven (https://polyhaven.com/), CC0, downloaded by .github/workflows/textures.yml into assets/tex.
- Cars: this work is based on "Generic passenger car pack" (https://sketchfab.com/3d-models/generic-passenger-car-pack-20f9af9b8a404d5cb022ac6fe87f21f5) by Comrade1280 (https://sketchfab.com/comrade1280), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: body textures turned into grey paint masks, textures resized, wheels split out for steering. Files in assets/cars.
- Stinger '96: this work is based on "Stinger '96 - Low Poly model" (https://sketchfab.com/3d-models/stinger-96-low-poly-model-a9832fee5393460baf1675fade6f2f25) by Daniel Zhabotinsky (https://sketchfab.com/DanielZhabotinsky), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges and plates hidden. File in assets/cars2.
- Phoenix '93: this work is based on "Phoenix '93 - Retro Styled Model" (https://sketchfab.com/3d-models/phoenix-93-retro-styled-model-e7626bef2217427ab2594c8f0e9e1317) by Daniel Zhabotinsky (https://sketchfab.com/DanielZhabotinsky), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges and plates hidden. File in assets/cars2.
- Muscle Classic: this work is based on "Classic Muscle car" (https://sketchfab.com/3d-models/classic-muscle-car-641efc889e5f4543bae51d0922e6f4b3) by Lexyc16 (https://sketchfab.com/Lexyc16), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges and plates hidden. File in assets/cars2.
- Cruiser '53: this work is based on "Low Poly Car - Cadillac 75 Sedan 1953" (https://sketchfab.com/3d-models/low-poly-car-cadillac-75-sedan-1953-2935f8faa5f64ce4a3bd65af0f925c21) by tedpermana (https://sketchfab.com/tedpermana), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges and plates hidden. File in assets/cars2.
- Lowrider '64: this work is based on "Impala 1964 Lowrider" (https://sketchfab.com/3d-models/impala-1964-lowrider-c68508c056a34a34997992deb4355166) by mrkuza (https://sketchfab.com/mrkuza), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges and plates hidden. File in assets/cars2.
- Box 4x4: this work is based on "Mercedes Benz G-class W263" (https://sketchfab.com/3d-models/mercedes-benz-g-class-w263-1a2a52b16cad4e618af347461817895c) by Lexyc16 (https://sketchfab.com/Lexyc16), licensed under CC-BY-4.0 (http://creativecommons.org/licenses/by/4.0/). Changes: turned, scaled, textures resized, badges and plates hidden. File in assets/cars2.
- Skies and roadside plants: Poly Haven (https://polyhaven.com/), CC0. Skies are tone-mapped from their HDRIs, and plants are pictures rendered from their 3D models, by .github/workflows/assets.yml.
- Coconut palm, banana plant, bamboo clump and monstera: "Jungle" models by vinish.dev (https://vinish.dev/free-3d-models/jungle), CC BY 4.0. Changed: rendered into flat plant pictures from 8 angles.
- Wall plaster, clay roof tiles and concrete: Poly Haven, CC0. Lawn: Grass004 from ambientCG (https://ambientcg.com/), CC0.
- Engine sound: "racing car engine sound loops" by domasx2 on OpenGameArt (https://opengameart.org/content/racing-car-engine-sound-loops), CC0.
- Live radio: played from the public streams of RTB (Nasional, Pelangi, Pilihan, Harmoni, Nur Islam FM) and Kristal FM, using hls.js (Apache 2.0) from jsDelivr. The streams belong to the stations.
- 3D rendering by three.js (MIT), loaded from cdnjs. GLTFLoader from jsDelivr.
- Cars, building heights, trees, grass and pumpjacks are original and invented; textures are drawn by the page.
