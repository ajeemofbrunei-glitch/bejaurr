# Destination search and nationwide tests: status

Branch `destination-search` (LIVE since main f53f81a, 27 December 2026, 09:44 Brunei, on the owner's yes). Work order items 5 and 6 of 26 December 2026.

## What it is
- `find-game.js`: the search and its panel. `data-search.js`: the list, 1,194 places. Both load only when the player first opens the search.
- Opens from Find in the ••• menu, the road panel, and the page where the road is chosen. It sets a trip with the game's own guidance and auto drive. The old trips and the McDonald's buttons stay as they were.
- Places: 9 towns, 283 villages, 4 border posts, and landmarks, beaches, shops, schools, mosques and more. Points from OpenStreetMap (ODbL); a few from Overture Maps places. Every point and where it came from: `results/search-places.csv`.
- Left out: places in Malaysia, doubles, names that say nothing, and places with no road of the game nearby (400 m for villages, 600 m for others). Each place kept has a legal way there and back from Gadong.

## Faults found while testing, fixed on the same branch
1. A trip counted as finished only near the place itself, so auto drive circled a place that stands back from the road (Empire: 510 m). Now it ends where the road does.
2. Highway U-turn gaps near Tutong town (ways 624322610 and 734551872): other cars entered at 96 to 101 km/h and could not stop for the player; two hits on long Fast drives. They now slow to 53 km/h or less and give way.
3. Arriving on auto, the car moved to the kerb without looking for a car beside it. It now waits.
4. Mapped tunnels with no depth (463864190, 463864192, 489990198, 1241369429) were not drawn: about 30 m of road missing at the Kuala Lurah post.
5. A 0.7 m piece of Simpang 533-6-4 in Panaga (way 1118191188) was left out of the game as too short, but other cars could still turn into it. That stopped the traffic code, and the picture froze for good. Live since Belait's roads (ed235aa). Now included, with a guard. After the fix 1.2 million turns and 6,400 s of traffic there gave no error.

## Results
- 500 journeys between places in different districts, all 12 directions: 500 planned, 0 break a one-way or turn rule (`results/nationwide-routes.json`).
- 37 searches as players would type them, with other spellings and typing slips: all give the right place first.
- Driven in the game's own code on auto, Fast, 0 hits: Gadong to Bandar, Muara Beach to the stadium, Bangar to Batang Duri, Lamunin to Tasek Merimbun, Jerudong Park to The Empire, Sengkurong to Kuala Lurah.
- Jerudong to Seria and back on auto, Fast: 159 km, both arrive, 0 hits.
- Tried in a desktop browser at phone size, both ways round. Not on a real phone.

## Long drives on auto (`results/nationwide-drives.txt`)
Eight drives, 1,056 km together, all arrive, 0 hits.
- Fast: Sungai Tujoh to Batang Duri 197 km, Labu to Labi 173 km, Muara Beach to Kuala Balai 135 km, Jerudong to Seria and back 159 km.
- Normal speed: Bangar to Kuala Belait 167 km, Kuala Belait to Bangar 167 km, Tutong to Muara 58 km.
- The test marks Muara Beach to Kuala Balai as not passed, because the car was off the road for 4.3 s while turning round at the start.
- Three drives count one light passed at red. Earlier such counts were cars too late to stop on amber; these three were not looked into.
- Run with the immigration posts' buildings off, because the test page can't load them.

## Not done
- The owner's Stage 8 list of 1,000 journeys in every district together, on the final version.
- Nothing here was tried on a real phone.
- Places are as good as the open map: some small shops may have closed.
