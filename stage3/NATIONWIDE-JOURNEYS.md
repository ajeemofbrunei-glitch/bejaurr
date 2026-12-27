# 1,000 journeys in every district (Stage 8)

27 December 2026, Brunei time. Run on the road files that are live since main d69eea5, with every district loaded together, as in the game.

| District | Journeys | Find a way | Break a one-way or turn rule | Average | Longest |
|---|---|---|---|---|---|
| Belait, with Sungai Tujoh | 1,000 | 1,000 | 0 | 19.0 km | 54.6 km |
| Tutong | 1,000 | 996 | 0 | 28.7 km | 113.2 km |
| Brunei-Muara, with Bandar and Muara | 1,000 | 998 | 0 | 17.8 km | 67.0 km |
| Temburong | 1,000 | 1,000 | 0 | 14.7 km | 81.4 km |

Starts and ends are picked at random from all public roads over 20 m long. A car may leave and arrive in either direction of a two-way road, as in the game. These are planned routes, not driven ones.

## The 6 without a way
Each one starts or ends on a road that the open map does not join to the rest by any public road either:
- Tutong, 4: a small group of streets (1.2 km) far inland near 41979,20281. The map joins it only by a track.
- Brunei-Muara, 1: Jalan Gadong-Pendam. A gap in the map parts it from the road at Lumapas. Its names (Pendam, Ipai) suggest that it is on the Limbang side of the border. Not checked against a border map.
- Brunei-Muara, 1: a group of streets (6.6 km) near 73226,-28541, with no road to it in the map.
Nothing was joined here, because no road may be made up.

## Other streets still cut off
The check `tools/housing/cut_off.cjs` finds 17 groups in the whole game, 38.6 km. 34.9 km of that is three groups: Jalan Gadong-Pendam, a 14 km road near 56450,1519 and the 6.6 km above. The rest are four small inland groups and ten short ramps or slip pieces (1.6 km), mostly in Bandar, that turn rules or one-way roads leave without a way in or out. The ramps have not been looked into.

Tests: `tests/roads3/districts.test.cjs`, results in `results/journeys-<district>.json`.
