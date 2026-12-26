// Bejaurr Stage 3 road heights: Belait: Kuala Belait, Seria, Lumut and Sungai Liang. Built by tools/build_heights.py; don't edit by hand. Estimates, see the note.
window.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};
window.BEJ_HEIGHTS.belait = Object.assign({"v":1,"area":"belait","note":"Road surface above the ground, in centimetres, at tenths of a metre along each road. OpenStreetMap has no deck heights: every height here is an estimate, except where \"given\" says otherwise.","gap":{"m":6.8,"from":"estimate","why":"Road surface to road surface where one road passes over another. It is the height the live game already uses for its raised flyovers. OpenStreetMap has no deck heights."},"least":{"m":6.0,"from":"estimate","why":"The least gap allowed anywhere: a 4.5 m clearance, which is the one signed on the Bandar underpasses in OpenStreetMap, plus 1.5 m of deck. Used only where the real road is too short to climb to the usual gap."},"deck":{"m":1.5,"from":"estimate","why":"Thickness of a deck. A clearance sign plus this is the least a gap may be."},"given":[],"underServiceRoads":[],"licence":"Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright"}, {
roads: `285077454|0:0 46733:0 47360:0 48321:0 60585:0 61987:0 69539:0 70669:0 79638:0 83687:0 83800:14 83913:42 84025:84 85039:591
656092358|0:0 10662:0 10780:11 10899:37 11017:79 12083:610
656092359|0:591 116:649 232:694 348:636
656092360|0:636 1066:103 1185:54 1303:20 1422:2 11598:0 12803:0 14436:0
656092361|0:610 92:656 184:693 369:600
656092362|0:600 1052:77 1169:36 1286:10 1402:0 5181:0 6708:0 24215:0 37335:0 84920:0`,
crossings: `656092359|196|497350837|308|600|
656092361|152|497350837|138|600|`
});
