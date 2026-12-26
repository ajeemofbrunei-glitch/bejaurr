# Road graph diagnostic report: Bandar and the Temburong Bridge

Source: OpenStreetMap planet file of 24 December 2026 (newest edit in Brunei 17 December 2026). The live game was checked at commit 5679694.

## 1. Before and after

| What | Live game | New road graph |
| --- | --- | --- |
| Public roads, km | 739 of 1,219 (61%) | 1,219 of 1,219 (100%) |
| Public roads missing | 2,220 | 0 |
| Places where roads meet but aren't joined | 138, and 53 unclear | 0 |
| Wrong joins | 48 | 0 |
| Roads with the wrong direction | 1,736 | 0 |
| Roundabouts that run one way | 0 of 49 | 49 of 49 |

## 2. What is in the file

| What | Count |
| --- | --- |
| Roads (OpenStreetMap ways) | 6,245 |
| Points (OpenStreetMap nodes) | 37,320 |
| Junctions of 3 or more roads | 5,130 |
| One-way roads | 2,448 |
| Bridge pieces | 164 |
| Tunnel pieces | 4 |
| Turn rules, used from Phase 3 | 607 |
| Traffic light points | 236 |
| Mini roundabouts | 24 |
| Points where a road carries on in the next area | 281 |

## 3. Roads by type

| Type | Real km | In the live game | Roads missing |
| --- | --- | --- | --- |
| Main roads and ramps | 504 | 453 km (90%) | 227 |
| Small roads | 716 | 286 km (40%) | 1,993 |

## 4. Separate pieces

6,229 of 6,245 roads hang together in one network. 8 small pieces (17.0 km) don't touch it.

| Why | Pieces |
| --- | --- |
| joins a road in the next area | 4 |
| reached by a car park or service road only | 3 |
| reached by a track only | 1 |

## 5. Places a car can't reach or leave

Obeying every one-way road, 8,460 of 8,689 joints can all reach each other. The other 229:

| Why | Joints |
| --- | --- |
| carries on in the next area | 115 |
| private road | 70 |
| on a separate piece | 28 |
| one-way end: cars leave by a service road | 4 |
| only past a private road | 4 |
| one-way start: cars come from a service road | 3 |
| one-way start: no road in | 3 |
| one-way end: no road out | 2 |

## 6. Crossings on two levels

96 crossings at 23 places. The map says which road is on top at every one. No road joins another there.

| Place | On top | Below | Clearance sign | Live game |
| --- | --- | --- | --- | --- |
| 4.8896, 114.9318 | Lebuhraya Sultan Hassanal Bolkiah / no name | Jalan Raja Isteri Pengiran Anak Saleha / no name | 4.5 m | side road cut off |
| 4.9151, 114.9216 | Lebuhraya Tungku | no name / Lebuhraya Sultan Hassanal Bolkiah / Lebuhraya Tungku |  | drawn flat |
| 4.9094, 114.9209 | Lebuhraya Sultan Hassanal Bolkiah / no name | Jalan Gadong / no name |  | side road cut off |
| 4.8822, 114.8928 | Jalan Gadong | Jalan Telanai / no name | 4.5 m | a road is missing |
| 4.9508, 114.9443 | Lebuhraya Sultan Hassanal Bolkiah | Jalan Utama Berakas / no name |  | drawn flat |
| 4.9203, 114.9116 | Jalan Estet Gadong | Lebuhraya Tungku / no name |  | raised |
| 4.8809, 114.9218 | Jalan Pengiran Babu Raja | Jalan Raja Isteri Pengiran Anak Saleha / no name |  | drawn flat |
| 4.9498, 114.9636 | no name | Lebuhraya Sultan Hassanal Bolkiah |  | raised |
| 4.9432, 114.9374 | Lebuhraya Sultan Hassanal Bolkiah | Jalan Lapangan Terbang Antarabangsa |  | side road cut off |
| 4.9675, 115.0013 | Jalan Penghubung Tanah Jambu | Jalan Utama Mentiri |  | drawn flat |
| 4.9821, 114.9920 | no name | Jalan Muara |  | drawn flat |
| 4.9425, 114.9090 | Lebuhraya Rimba | Lebuhraya Tungku |  | drawn flat |
| 4.8764, 114.9511 | Jambatan Raja Isteri Pengiran Anak Hajah Saleha | Jalan Residency |  | drawn flat |
| 4.9681, 115.0050 | no name | Jalan Utama Mentiri / Jalan Penghubung Tanah Jambu |  | drawn flat |
| 4.9001, 114.9196 | Pusing Keliling Kiarong | Lebuhraya Sultan Hassanal Bolkiah |  | drawn flat |
| 4.9288, 114.9241 | Jalan Menteri Besar | Lebuhraya Sultan Hassanal Bolkiah | 4.5 m | raised |
| 4.8922, 114.9297 | Jalan Putera Al-Muhtadee Billah | Lebuhraya Sultan Hassanal Bolkiah |  | raised |
| 4.9015, 114.9196 | Pusing Keliling Kiarong | Lebuhraya Sultan Hassanal Bolkiah |  | drawn flat |
| 4.9682, 114.8853 | Jalan Universiti | Lebuhraya Tungku | 4.5 m | a road is missing |
| 4.9539, 114.9019 | Jalan Dang Kumala | Lebuhraya Tungku |  | a road is missing |
| 4.9099, 115.0432 | Jambatan Temburong | no name |  | a road is missing |
| 4.8769, 114.9458 | no name | no name |  | drawn flat |
| 4.8751, 114.9529 | no name | Jalan Kota Batu |  | drawn flat |

## 7. Possible gaps in the map

31 road ends lie within 14 m of another road without a shared point. They stay apart, because the map doesn't join them. 3 of them are on different levels.

## 8. What the map leaves blank

| Fact | The map has it for |
| --- | --- |
| Lane count | 926 km (76%) |
| Speed limit | 377 km (31%) |
| Surface | 1,120 km (92%) |
| Turn arrows | 18 km (1%) |
| Clearance sign on the road below | 4 of 23 places |
| Deck or tunnel height | none |

## 9. Turn rules, for Phase 3

581 of 607 are ready to use. 26 also need a road of the next area. All of them fit their roads on the map.

Road data © OpenStreetMap contributors, Open Database License 1.0.
