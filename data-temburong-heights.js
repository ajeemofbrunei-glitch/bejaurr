// Bejaurr Stage 3 road heights: Temburong: Bangar, Puni, Labu and Batang Duri. Built by tools/build_heights.py; don't edit by hand. Estimates, see the note.
window.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};
window.BEJ_HEIGHTS.temburong = Object.assign({"v":1,"area":"temburong","note":"Road surface above the ground, in centimetres, at tenths of a metre along each road. OpenStreetMap has no deck heights: every height here is an estimate, except where \"given\" says otherwise.","gap":{"m":6.8,"from":"estimate","why":"Road surface to road surface where one road passes over another. It is the height the live game already uses for its raised flyovers. OpenStreetMap has no deck heights."},"least":{"m":6.0,"from":"estimate","why":"The least gap allowed anywhere: a 4.5 m clearance, which is the one signed on the Bandar underpasses in OpenStreetMap, plus 1.5 m of deck. Used only where the real road is too short to climb to the usual gap."},"deck":{"m":1.5,"from":"estimate","why":"Thickness of a deck. A clearance sign plus this is the least a gap may be."},"given":[],"underServiceRoads":[],"licence":"Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright"}, {
roads: `261500971|0:265 373:80 484:40 595:13 704:0 1304:0
317042070|0:0 3943:0 4059:2 4176:18 4276:44 4370:80 4746:265
370275556|0:13 69:0 375:0 435:3 495:18
1006381944|0:155 952:631 1071:675 1190:703 1667:465
1006381945|0:465 401:265`,
crossings: `1006381944|1237|256688728|5513|600|`
});
