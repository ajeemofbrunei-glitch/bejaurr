# Destination search and nationwide tests: status

Branch `destination-search` (NOT LIVE until the owner's yes). Work order items 5 and 6 of 26 December 2026.

## What it is
- `find-game.js`: the search and its panel. `data-search.js`: the list, 1,124 places. Both load only when the player first opens the search.
- Opens from Find in the ••• menu, the road panel, and the page where the road is chosen. It sets a trip with the game's own guidance and auto drive. The old trips and the McDonald's buttons stay as they were.
- Places: 9 towns, 284 villages, 4 border posts, and landmarks, beaches, shops, schools, mosques and more. Points from OpenStreetMap (ODbL); a few from Overture Maps places. Every point and where it came from: `results/search-places.csv`.
- Left out: places in Malaysia, doubles, names that say nothing, and places with no road of the game nearby (400 m for villages, 600 m for others). Each place kept has a legal way there and back from Gadong.

## Faults found while testing, fixed on the same branch
1. A trip counted as finished only near the place itself, so auto drive circled a place that stands back from the road (Empire: 510 m). Now it ends where the road does.
2. Highway U-turn gaps near Tutong town (ways 624322610 and 734551872): other cars entered at 96 to 101 km/h and could not stop for the player; two hits on long Fast drives. They now slow to 53 km/h or less and give way.
3. Arriving on auto, the car moved to the kerb without looking for a car beside it. It now waits.
4. Mapped tunnels with no depth (463864190, 463864192, 489990198, 1241369429) were not drawn: about 30 m of road missing at the Kuala Lurah post.

## Results
- 500 journeys between places in different districts, all 12 directions: 500 planned, 0 break a one-way or turn rule (`results/nationwide-routes.json`).
- 37 searches as players would type them, with other spellings and typing slips: all give the right place first.
- Driven in the game's own code on auto, Fast, 0 hits: Gadong to Bandar, Muara Beach to the stadium, Bangar to Batang Duri, Lamunin to Tasek Merimbun, Jerudong Park to The Empire, Sengkurong to Kuala Lurah.
- Tried in a desktop browser at phone size, both ways round. Not on a real phone.

## Not done
- The owner's Stage 8 list of 1,000 journeys in every district together with the final version, and long drives across all four districts at normal speed.
- Places are as good as the open map: some small shops may have closed.
