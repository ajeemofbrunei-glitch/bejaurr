// Bejaurr Stage 3 road heights: Tutong, and Belait's inland end at Labi. Built by tools/build_heights.py; don't edit by hand. Estimates, see the note.
window.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};
window.BEJ_HEIGHTS.tutong = Object.assign({"v":1,"area":"tutong","note":"Road surface above the ground, in centimetres, at tenths of a metre along each road. OpenStreetMap has no deck heights: every height here is an estimate, except where \"given\" says otherwise.","gap":{"m":6.8,"from":"estimate","why":"Road surface to road surface where one road passes over another. It is the height the live game already uses for its raised flyovers. OpenStreetMap has no deck heights."},"least":{"m":6.0,"from":"estimate","why":"The least gap allowed anywhere: a 4.5 m clearance, which is the one signed on the Bandar underpasses in OpenStreetMap, plus 1.5 m of deck. Used only where the real road is too short to climb to the usual gap."},"deck":{"m":1.5,"from":"estimate","why":"Thickness of a deck. A clearance sign plus this is the least a gap may be."},"given":[],"underServiceRoads":[],"licence":"Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright"}, {
roads: `285167100|0:439 675:102 780:58 885:26 989:7 1094:0 8637:0 9228:0 9694:0 15807:0 17460:0 29767:0 30960:0 43917:0 44598:0
285167101|0:437 532:702 638:676 754:633 1783:118 1898:67 2012:30 2124:8 2236:0 2997:0
285167102|0:0 861:0 978:15 1097:46 1216:93 2264:617 2380:670 2492:706 2604:664 3054:439
295697858|0:0 2123:0 2231:10 2339:59 2863:426
406119764|0:539 225:697 338:729 450:719 563:666 675:587
438127412|0:587 712:89 794:37 875:7 956:0 4917:0
528672458|0:0 4054:0 4151:26 4248:82 4971:589
536860010|0:0 55787:0 58422:0 60518:0 60632:3 60745:20 60859:51 60973:97 61887:554
536860021|0:531 209:426 925:72 1023:38 1130:13 1236:0 5023:0 6107:0 6783:0 62022:0
664528622|0:539 706:45 824:0 2906:0
664528623|0:589 112:668 225:719 337:729 450:697 675:539
664528624|0:0 2082:0 2202:37 2920:539
672993751|0:0 8152:3 8258:19 8365:47 8472:88 9168:437
1042595564|0:0 41207:0 44586:0 44692:7 44798:26 44903:57 45014:103 45787:490
1042595565|0:490 345:662 460:703 805:531
1042595566|0:472 730:107 830:64 931:31 1031:10 1140:0 1685:0 45856:0
1042595567|0:554 228:668 342:700 799:472`,
crossings: `285167101|487|285167103|27661|600|
285167102|2562|285167103|27788|600|
406119764|201|406119743|2319|600|
406119764|419|528672453|585|600|
406119764|533|528672457|1458|600|
406119764|303|655981282|2333|600|
664528623|474|406119743|2231|600|
664528623|255|528672453|671|600|
664528623|139|528672457|1544|600|
664528623|372|655981282|2246|600|
1042595565|506|492596222|8257|600|
1042595565|395|492596223|1493|600|
1042595567|271|492596222|8392|600|
1042595567|383|492596223|1360|600|`
});
