# Stage 3 road topology: how it works

This is the design for Phase 2. Bandar is the first area. Every later area uses the same files, tests and report.

## The idea

The live game guesses which roads meet from how near they are. The new graph doesn't guess. Two roads join only when OpenStreetMap gives them the same point, known by its ID. A flyover and the road below it have no point in common, so they never join, however close they are.

## The files

| File | What it does | When it loads |
| --- | --- | --- |
| data-bsb-topology.js | Bandar's roads: IDs, points, directions, levels and turn rules | Only when Bandar's switch is on |
| road-engine.js | Turns road files into a graph | Only when a switch is on |
| stage3/switch.patch | The switch for index.html, one for each area, all off | Goes in with the test copy |
| stage3/areas.json | Which roads belong to which area | Tools only |
| stage3/source/ | The map data each file was built from | Tools only |
| tools/build_topology.py | Builds an area's road file | By hand |
| tools/check_topology.py | Checks the road file against the map | By hand |
| tools/diagnose_topology.js | Writes the diagnostic report | By hand |
| tests/roads3/ | The tests | By hand |

data-bn.js isn't changed, read or replaced by any of these.

## What the road file holds

- **Points:** the OpenStreetMap node ID, and the place in the game's own metres to 0.1 m. Each is marked when it has traffic lights, a stop sign, a mini roundabout or a crossing, or when a road carries on into the next area.
- **Roads:** the OpenStreetMap way ID, type, name, direction, lanes, speed limit and level, and its points in order. Bridges, tunnels, roundabouts and private roads are marked.
- **Other facts, when the map has them:** lanes each way, turn arrows, width, surface, lights, clearance signs, slope and road numbers.
- **Turn rules:** the relation ID, the kind of rule, and the roads and point it applies to. They are stored now and used from Phase 3.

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
- No heights are set in Phase 2. Phase 3 adds them in their own file, each marked as an estimate or as coming from a clearance sign.

## How areas join

A road is never cut at the edge of an area. The file keeps the whole road, and marks the points where it carries on. When the next area loads, both files hold the same point ID, so they join there. A test cuts Bandar in two and gets the same graph back.

## The switch and going back

- Each area has its own switch, and all of them are off.
- With a switch off, nothing new is loaded.
- ?roads3=bsb in the web address turns Bandar on for one phone only, for testing.
- In Phase 2 the switch only loads the graph beside the old navigation. It drives nothing.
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

## What Phase 2 doesn't do

It doesn't plan routes, use turn rules, match the car to a road, or draw anything. Those are Phases 3 and 4.

Road data © OpenStreetMap contributors, Open Database License 1.0.
