# The truck's loading yard at Bandtree, Jerudong

For the truck deliveries (`quests-game.js`). Loaded only when `QUESTS_ON` in `index.html` is on, or with `?quests=on`.

- **Known:** Bandtree's address is Simpang 751, Jalan Pantai Jerudong, BG3122 (bandtree-website.azurewebsites.net and dnb.com, read 27 December 2026). The street numbers along Jalan Jerudong (715, 730, 772, 791) put 751 at the one side road on the west between the highway and Simpang 772.
- **From the map:** the two service roads (OpenStreetMap ways 1353698451 and 1234786220) and the building outlines, by way of Overture Maps, release 2026-12-16.0. The map gives the roads no name; "Simpang 751" follows from the numbers above.
- **The look:** the owner asked for a warehouse or kilang (27 December 2026). `places-depot.js` draws it: three blue gables, four loading doors under a canopy, a two-floor office, containers, pallets, a forklift and a guard house. All of it is made up; no photo was used.
- **Guesses:** which building is the warehouse (the largest beside the entrance road was taken), all heights and colours, the sign, and the shape of the paved yard.

Build again: `python3 tools/depot/build_depot.py <folder with the two parquet files> .` and then `node tools/files.mjs`.
