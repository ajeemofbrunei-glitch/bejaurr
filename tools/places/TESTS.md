# Test report, 26 December 2026

Tested in a desktop browser on a cloud machine, with software graphics. **Not tested on a real phone, and not tested with two players online.**

| Check | Result |
|---|---|
| Roads | The same 12,071 roads and 70,550 road pieces, same places, widths, names and heights, with the new buildings on and off (checksums match). |
| The seven stores | The same place, size and direction on and off (checksums match). |
| Buildings standing twice | None: 1,544 new building boxes, none within 3 m of an old box. |
| New buildings on a road | None in the game. Whatever touched a road was cut away or left out when the files were made. |
| Auto drive, new roads | 43 drives to and from the seven stores with the buildings on, up to 18 km. 42 arrived. One, near Jerudong, started off the main roads, where auto drive does not work in the live game either. |
| The same drives with the buildings off | 27 of the 43 repeated. One got stuck for good against the old plain box beside Sg. Tilong (73032, -39502). With the new buildings it arrives. |
| Auto drive, old roads (`?roads3=off`) | Works. A drive from Sg. Tilong to Jerudong sometimes stops for good behind a waiting car at 71651, -38183. It happens with the new buildings on and off, 2 km from any store: an older fault, not fixed here. |
| Scrapes at Gadong | Cars starting at or reaching the Gadong store rub against a building at 66454, -33357 and 66469, -33372, on and off alike. An older fault. |
| Memory, one store area on | 1 to 4 MB more than off, of about 930 MB: KB 926 (925 off), Seria 926 (924), Jerudong 929 (928), Gadong 933 (930), Airport Mall 931 (929), Lambak 932 (930), Sg. Tilong 931 (929). |
| Memory, all seven on | 942 MB, against 927 MB off. |
| Loading | No slower that could be measured: 33.9 and 34.4 s off, 34.1 and 33.4 s with Gadong on, 27.8 s with all on. |
| Night | Windows light up, walls and roofs stay readable. |
| Phone-sized screen | Loads and draws at 844 x 390 in the desktop browser. |
| Multiplayer | No online code was changed. Players with a store's switch on and players without it would see different buildings, so a store should go live for everyone at once. |

After these tests the Airport Mall's front wing was taken away, and the Jerudong surau got its gold dome back. Four Airport Mall drives were run again and arrived.

One thing looks different beside the roads: the game itself puts red footpaths and kerbs where buildings are close to a road. As the buildings moved, some footpaths near the stores begin or end in other places. The roads do not change.

## Second round, 27 December 2026 (Brunei), on top of the Tutong release

Jerudong Park changed: the big wheel stands across the road from McDonald's instead of 330 m away, and the two round food courts have stall fronts along their curves. Six drives to and from the Jerudong store all arrived. Memory with Jerudong on: 688 MB (the Tutong release made the whole game lighter).
