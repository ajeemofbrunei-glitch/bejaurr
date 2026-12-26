# Road graph diagnostic report: Tutong, and Belait's inland end at Labi

Source: OpenStreetMap planet file of 21 December 2026 (planet-261221.osm.pbf). The live game was checked at commit 5679694.

## 1. Before and after

| What | Live game | New road graph |
| --- | --- | --- |
| Public roads, km | 318 of 1,175 (27%) | 1,176 of 1,176 (100%) |
| Public roads missing | 1,177 | 0 |
| Places where roads meet but aren't joined | 47, and 3 unclear | 0 |
| Wrong joins | 5 | 0 |
| Roads with the wrong direction | 118 | 0 |
| Roundabouts that run one way | 0 of 9 | 9 of 9 |

## 2. What is in the file

| What | Count |
| --- | --- |
| Roads (OpenStreetMap ways) | 1,897 |
| Points (OpenStreetMap nodes) | 26,092 |
| Junctions of 3 or more roads | 1,793 |
| One-way roads | 280 |
| Bridge pieces | 105 |
| Tunnel pieces | 0 |
| Turn rules, used from Phase 3 | 19 |
| Traffic light points | 8 |
| Mini roundabouts | 13 |
| Points where a road carries on in the next area | 87 |

## 3. Roads by type

| Type | Real km | In the live game | Roads missing |
| --- | --- | --- | --- |
| Main roads and ramps | 455 | 192 km (42%) | 138 |
| Small roads | 720 | 127 km (18%) | 1,039 |

## 4. Separate pieces

1,837 of 1,897 roads hang together in one network. 11 small pieces (162.4 km) don't touch it.

| Why | Pieces |
| --- | --- |
| joins a road in the next area | 9 |
| reached by a track only | 1 |
| reached by a car park or service road only | 1 |

## 5. Places a car can't reach or leave

Obeying every one-way road, 3,045 of 3,163 joints can all reach each other. The other 118:

| Why | Joints |
| --- | --- |
| on a separate piece | 105 |
| carries on in the next area | 7 |
| one-way end: no road out | 5 |
| private road | 1 |

## 6. Crossings on two levels

14 crossings at 3 places. The map says which road is on top at every one. No road joins another there.

| Place | On top | Below | Clearance sign | Live game |
| --- | --- | --- | --- | --- |
| 4.7437, 114.6000 | no name | no name / Lebuhraya Tutong–Telisai |  | drawn flat |
| 4.9007, 114.7960 | Lebuhraya Muara–Tutong | no name |  | drawn flat |
| 4.8200, 114.6758 | Lebuhraya Muara–Tutong | Jalan Penanjong |  | side road cut off |

## 7. Possible gaps in the map

11 road ends lie within 14 m of another road without a shared point. They stay apart, because the map doesn't join them. 0 of them are on different levels.

## 8. What the map leaves blank

| Fact | The map has it for |
| --- | --- |
| Lane count | 298 km (25%) |
| Speed limit | 275 km (23%) |
| Surface | 352 km (30%) |
| Turn arrows | 37 km (3%) |
| Clearance sign on the road below | 0 of 3 places |
| Deck or tunnel height | none |

## 9. Turn rules, for Phase 3

18 of 19 are ready to use. 1 also need a road of the next area. All of them fit their roads on the map.

Road data © OpenStreetMap contributors, Open Database License 1.0.
