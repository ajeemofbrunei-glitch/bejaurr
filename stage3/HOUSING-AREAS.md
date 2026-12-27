# Housing areas in the game: checked 27 December 2026

A player said STKRJ Tanah Jambu was missing. Checked: every STKRJ, RPN, perumahan and perpindahan area found in four sources, against live main d197d21.

- Sources for the list: OpenStreetMap (by way of Overture Maps 2026-12-16.0 and data-homes.js), Overture places, the 2021 census village list (DEPD, Annex B) and Wikipedia's list of public housing estates and mukim pages.
- 143 areas: 63 government, 80 private, company or staff. 7 more could not be confirmed (at the end of the CSV).
- Roads: the public roads of all 143 are in the game (km on the real map against km in the game, within 12 m). Rataie was checked apart: 8.3 of 8.3 km of residential road.
- Houses: 49 of the 63 government areas have less than a quarter of their buildings drawn, 15 have none. Counted: data-kb.js, data-bn.js and packs/*.js. Not counted: the town sets and the camps.
- An area without a map outline is counted within 90 m of its named roads, or within 300 m of its point (Bukit Beruang 1 km, Rataie 500 m). Areas overlap, so rows must not be added up.
- The search: branch `housing-search`. OpenStreetMap writes STKRJ Tanah Jambu as "STRKJ". housing-extra.json holds what the map lacks, with the source of each position.

Table: /mnt/project-files/reports/housing-areas.csv, copy in stage3/results/housing-areas.csv. Tools: tools/housing/ (bld.py fetches building points, dump.cjs writes the game's roads and boxes, audit2.py compares; they expect to run in one work folder), homes_extra.py, search_places.py, build_search.cjs.
