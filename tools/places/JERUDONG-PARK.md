# Jerudong Park: places, sources, guesses and tests

27 December 2026 (Brunei). In the game **switched off** (`PLACES_ON.jerudong` in index.html). Private link: the game's address with `?places=jerudong`.
Positions are in game metres (east, south; origin 114.3175 E, 4.605 N). Outlines come from OpenStreetMap and Overture Maps, heights from the height files listed in README.md.
"Guess" means that no photo or measurement was found that settles it.

## The 11 places, and BRIDEX

| Place | Position | Based on | Guess |
|---|---|---|---|
| McDonald's Jerudong Park | 57340, -36870 | The game's own store, not changed. New around it: fence, palms, lamps, wheel across the road | Exact place of the small trees |
| Food court | 57250, -36720 | Mapped outline, the owner's pin | Colours of the stall fronts, look of the sign |
| Crystal Arch | 57392, -36660 | Three photos on Wikimedia Commons by Pangalau ([04](https://commons.wikimedia.org/wiki/File:Jerudong_Park_04.jpg), [24 November 2022](https://commons.wikimedia.org/wiki/File:Jerudong_Park_24_November_2022_05.jpg), [31 December 2022](https://commons.wikimedia.org/wiki/File:Jerudong_Park_31_December_2022_29.jpg)): four white and gold legs, ring, diamond, glass hill on blue steps, night light. Sizes and turn worked out from the lenses and the known place of the garden gate | Total height (about 15 m, perhaps 10% off), number of jets and bushes |
| Playground entrance | 57421, -36730 | Mapped canopy (way 732845750), the owner's pin | Colours, ticket booths, sign |
| Jerudong Park Garden | 57450, -36545 | Mapped paths and gate outlines, measured heights; [photo of 31 May 2022](https://commons.wikimedia.org/wiki/File:Jerudong_Park_06.jpg): dark stone gate with golden glass flames, black and gold iron gates, blue domed pavilions | The writing on the name stone (left out), the second gate as a copy of the first, the pillared wings and end towers, the clock tower's shape, exact places of the three pavilions |
| Musical Fountain | 57420, -36505 | Mapped water outline; swivel, peacock and upright jets from the park's own website | Number and place of the jets; no music |
| Amphitheatre | 57231, -36270 | Roof only, with a stage that can be removed, from Wikipedia; mapped position | Number of posts, shape of the roof edge |
| Waterpark | 57512, -37040 | Mapped pool outline; attractions listed on the park's website | Place and colours of the slides and the tower |
| Jerudong Park Medical Centre | 56950, -38050 | Mapped outlines and measured heights | Window pattern, sign |
| Pantai Jerudong Specialist Centre | 57040, -38170 | Owner's aerial photo (looked at only), mapped outline, 84, 72 and 70 m high parts | Window grid |
| Little Kingdom Petting Zoo | 57610, -36420 | A public map pin and the owner's pin | Which mapped building it is, and its look |
| BRIDEX | 57420, -38130 | Mapped halls and car parks | Blue bands, sign |

Pages read: [Amphitheatre](https://en.wikipedia.org/wiki/Jerudong_Park_Amphitheatre), [Medical Centre](https://en.wikipedia.org/wiki/Jerudong_Park_Medical_Centre), [Specialist Centre](https://en.wikipedia.org/wiki/Pantai_Jerudong_Specialist_Centre), [things to do at the park](https://jerudongpark.com/thingstodo), and visitors' reviews of the arch and garden on TripAdvisor. No photo was copied into the game or this repository.

## Files

| File | Change |
|---|---|
| `places-park.js` | New. Draws the special models: arch, gates, clock tower, fountain, amphitheatre, entrance, waterpark, specialist centre, fence, lamps |
| `places/jerudong-park.js` | New. Positions for those models, separate from the roads |
| `places/jpmc.js` | New. Buildings and car parks of the hospitals and BRIDEX |
| `places/jerudong.js` | Changed. Wider area, 680 m round the store |
| `index.html` | Changed. Loads the files above only when Jerudong is on |
| `tools/places/build_places.py`, `build_park.py`, `collect/jp.py`, `looks/`, `inventory/` | Tools, hand notes and building lists |

No road, traffic, online or Tutong file was changed.

## Tests

Desktop browser on a cloud machine, on top of main 657edd9. **Not tested on a real phone.**

| Check | Result |
|---|---|
| Roads, stores, ground | Same 15,374 roads and 114,270 road pieces with Jerudong on and off (checksums match) |
| Buildings on a road | None: 300 buildings, 0 m² on roads |
| Buildings standing twice | None: 671 new boxes, 0 doubles |
| Models, lamps, palms, fence | None on a road. Lamps are 3.0 m or more from the road edge |
| Drives | 12 round the park, hospitals and BRIDEX or between here and Lambak and Gadong: all arrived. Four repeated on the final version: arrived without a touch. The drive from Gadong rubbed the known building at 66454, -33357, an older fault |
| Drive to Sg. Tilong | Stuck at 73032, -39502 against an old box that is also in today's live game. It goes away when Sg. Tilong's new buildings are on |
| Drive to Seria | 61.4 km without a touch, then the 40 minute test limit ended it |
| Online | Local copy of the game server, two players, one with the new park and one without. Each saw the other in the right place, and the other car was followed to three more places. The live server was not used |
| Memory | 796 to 800 MB with Jerudong on, 785 MB off |
| Drawing | 0.75 to 1.2 million triangles in the views tested |
| Night | Lamps, arch, windows and jets light up |

Players with the switch on and players without it see different buildings, so it should go live for everyone at once.


## Correction from photos, 27 December 2026

The arch and the gates were guesses before and are made again from the photos above, used to look at only: none is in the game or the repository. New solid parts: the three pavilions and the iron fence, all at least 2 m from the road. Roads, junctions and stores have the same checksums with every place on and off (114,741 road pieces, 15,457 roads); 905 stopping boxes of this work, none on a road or in another building. Eight test drives with auto drive, among them McDonald's Jerudong to Gadong and back, the fish market, the Polo Club and the highway by The Empire, arrived without a touch. Drawing time on a desktop without a graphics chip rose by about 3% beside the arch; memory 943 MB against 937 MB. Not tried on a real phone.
