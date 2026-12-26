# Stage 3 road topology: how it works

This is the design for Phases 2 and 3. Bandar is the first area. Every later area uses the same files, tests and reports.

## The idea

The live game guesses which roads meet from how near they are. The new graph doesn't guess. Two roads join only when OpenStreetMap gives them the same point, known by its ID. A flyover and the road below it have no point in common, so they never join, however close they are.

## The files

| File | What it does | When it loads |
| --- | --- | --- |
| data-bsb-topology.js | Bandar's roads: IDs, points, directions, levels and turn rules | Only when Bandar's switch is on |
| data-bsb-heights.js | How high each road is above the ground, where it leaves the ground | Only when Bandar's switch is on |
| road-engine.js | Turns road files into a graph, and answers questions about levels, turns, junctions, roundabouts and lanes | Only when a switch is on |
| stage3/switch.patch | The switch for index.html, one for each area, all off | Goes in with the test copy |
| stage3/areas.json | Which roads belong to which area | Tools only |
| stage3/bsb-structures.json | The few heights that are given, not worked out, each with where it came from | Tools only |
| stage3/source/ | The map data each file was built from | Tools only |
| tools/build_topology.py | Builds an area's road file | By hand |
| tools/check_topology.py | Checks the road file against the map | By hand |
| tools/build_heights.py | Works out an area's heights file | By hand |
| tools/diagnose_topology.js | Writes the diagnostic report | By hand |
| tools/report_levels.js | Writes the levels, turns and lanes report | By hand |
| tools/draw_levels.mjs | Draws the flyovers as sketches | By hand |
| tests/roads3/ | The tests | By hand |

data-bn.js isn't changed, read or replaced by any of these.

## What the road file holds

- **Points:** the OpenStreetMap node ID, and the place in the game's own metres to 0.1 m. Each is marked when it has traffic lights, a stop sign, a mini roundabout or a crossing, or when a road carries on into the next area.
- **Roads:** the OpenStreetMap way ID, type, name, direction, lanes, speed limit and level, and its points in order. Bridges, tunnels, roundabouts and private roads are marked.
- **Other facts, when the map has them:** lanes each way, turn arrows, width, surface, lights, clearance signs, slope and road numbers.
- **Turn rules:** the relation ID, the kind of rule, and the roads and point it applies to. The engine uses them from Phase 3.

A fact that the map doesn't have stays blank in the file, and null in the engine.

## How the graph is made

1. Each point carries the list of roads that use it.
2. A point is a joint when a road ends there, or when two roads share it.
3. Between two joints there is one link for each direction a car may drive. A one-way road has one link, and a two-way road has two.
4. Private roads stay in the file, but aren't used for driving.

## Direction

Direction comes from the map's one-way tag. A roundabout or motorway without the tag is one way, which is OpenStreetMap's own rule.

## Levels and heights

- The level is the map's layer number: 1 is above the ground, -1 is below.
- When a bridge has no layer number, it counts as 1, and a tunnel as -1. The engine marks these as "not from the map".

## How heights are made

OpenStreetMap says which road is on top. It doesn't say how high. So every height here is an estimate, and the file says so.

1. **One height for each point.** Roads that share a point share its height. So a car can only change level by driving up or down a road.
2. **Where two roads cross,** the top one is 6.8 m above the lower one, the same as the raised flyovers in today's game. Where the real road is too short to climb that far, it is at least 6.0 m: a 4.5 m clearance, as signed on Bandar's underpasses, plus 1.5 m of deck.
3. **Ramps climb along their own real length.** Main roads rise up to 5%, other through roads 6%, and ramps and small roads 7%. Slopes change gently.
4. **Roundabouts are level** all the way round.
5. **Roads go down only near a tunnel.** A road under a bridge isn't dug out for it.
6. **Given heights.** The Temburong Bridge keeps the heights it has in today's game. The two channel spans come from published clearances. The bridge over the river from Sungai Kebun keeps the 16 m of the test copy.
7. The tool finds the lowest set of heights that keeps all these rules. Where a real road is too short for a rule, the slope gives way, and the road is listed in the report.

Heights are above the ground, not above the sea. The game adds its own hills under them.

## Turns

- The engine offers only the roads that start where the last one ends, in the direction the map allows.
- A "no" rule takes its turn away. An "only" rule takes every other turn away.
- Some rules run over a short road in between, such as a U-turn through a gap in the middle of a highway. The engine remembers that a car came from the first road, and stops only that drive. Other cars may still use the gap.
- A car may turn round on the spot only where there is no other way on. That is the engine's own rule, not the map's.
- A rule that needs a road in an area that isn't loaded waits until that area is.

## Junctions and roundabouts

- What stands at a junction comes from the map: lights, a stop sign or a give way sign.
- Where the map shows nothing, the bigger road goes first. The engine marks that as "derived", so it is never taken for a real sign.
- Roundabouts run clockwise, because traffic keeps left. Exits are numbered from the entrance a car used. The road it came from, when it can also leave there, is the last.
- A mini roundabout is one point on the map. Its exits are counted clockwise from the left.

## Lanes and speed limits

- The lane count, painted arrows and speed limit are the map's own.
- When a two-way road has an even total, each direction gets half, marked as "derived". An odd total can't be shared, so it stays blank.
- Where the map has nothing, the answer is blank. Nothing is filled in.

## How areas join

A road is never cut at the edge of an area. The file keeps the whole road, and marks the points where it carries on. When the next area loads, both files hold the same point ID, so they join there. A test cuts Bandar in two and gets the same graph back.

## The switch and going back

- Each area has its own switch, and all of them are off.
- With a switch off, nothing new is loaded.
- ?roads3=bsb in the web address turns Bandar on for one phone only, for testing.
- For now the switch only loads the new roads beside the old navigation. They drive nothing.
- If a file is missing or broken, the new graph stays off and the game carries on as today.
- Turning one area off leaves the other areas, the new code and the reports as they are.

## What came from Stage 1 and Stage 2

| Idea | Where it is now |
| --- | --- |
| Keep the map's facts with each road | In the road file, with the tag list from Stage 1 |
| Run the new graph beside the old one | The switch |
| Join roads by shared points | road-engine.js |
| Diagnostics for each area | tools/diagnose_topology.js |

Left out on purpose: the Stage 1 rule that didn't join a road to a bridge, and the Stage 2 job that wrote topology into data-bn.js.

## What isn't here yet

The engine doesn't plan routes, match the car to a road, drive by itself or draw anything in the game. Those are Phase 4.

Road data © OpenStreetMap contributors, Open Database License 1.0.
