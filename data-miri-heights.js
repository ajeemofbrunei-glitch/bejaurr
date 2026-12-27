// Bejaurr Stage 3 road heights: Miri: the Malaysian border to Emart Riam. Built by tools/build_heights.py; don't edit by hand. Estimates, see the note.
window.BEJ_HEIGHTS = window.BEJ_HEIGHTS || {};
window.BEJ_HEIGHTS.miri = Object.assign({"v":1,"area":"miri","note":"Road surface above the ground, in centimetres, at tenths of a metre along each road. OpenStreetMap has no deck heights: every height here is an estimate, except where \"given\" says otherwise.","gap":{"m":6.8,"from":"estimate","why":"Road surface to road surface where one road passes over another. It is the height the live game already uses for its raised flyovers. OpenStreetMap has no deck heights."},"least":{"m":6.0,"from":"estimate","why":"The least gap allowed anywhere: a 4.5 m clearance, which is the one signed on the Bandar underpasses in OpenStreetMap, plus 1.5 m of deck. Used only where the real road is too short to climb to the usual gap."},"deck":{"m":1.5,"from":"estimate","why":"Thickness of a deck. A clearance sign plus this is the least a gap may be."},"given":[{"ways":[157188796,271055214],"what":"ASEAN Bridge over the Batang Baram","from":"estimate","why":"OpenStreetMap has no deck height for this 1,040 m river bridge. 11 m in the middle, coming down to the banks at both ends, is the game's own estimate."}],"underServiceRoads":[],"licence":"Map data © OpenStreetMap contributors, Open Database License 1.0, https://www.openstreetmap.org/copyright"}, {
roads: `157188796|0:0 98:5 293:39 507:109 624:160 740:217 974:347 1674:781 1907:907 2024:962 2140:1009 2257:1048 2374:1076 2490:1094 2607:1100 7798:1100 7916:1094 8035:1076 8153:1046 8272:1006 8509:902 8628:840 8865:701 9457:332 9694:202 9813:145 9931:96 10050:56 10168:26 10287:7 10405:0
271055214|0:0 118:7 237:26 355:56 474:96 592:145 710:202 947:332 1658:771 1895:901 2013:957 2131:1006 2250:1046 2368:1075 2487:1094 2605:1100 7716:1100 7836:1100 7956:1089 8076:1067 8196:1033 8316:989 8556:878 8796:743 9395:369 9635:232 9755:172 9875:118 9995:73 10098:42 10200:19 10303:5 10405:0
1047010194|0:0 1341:0 1461:37 2420:612 2539:675 2659:691 2779:659 3738:84 3857:18 3977:0 5960:0
1047010195|0:0 1960:0 2079:20 3152:660 3271:692 3390:676 3509:613 4462:41 4582:0 5920:0
1075988777|0:0 3376:0 3491:5 3607:55 4440:639 4545:679 4649:684 4754:652 4821:612 4985:497 5095:434 5213:411 5282:419 5351:442 5422:483 5610:615 5698:667 5796:695 5894:692 5951:675 6042:625 6133:603 6212:606 6291:630 6405:681 6520:688 6634:652 7519:35 7619:1 9999:0
1127661601|0:0 2296:0 2400:9 2505:53 3398:678 3510:715 3623:709 3742:749 3850:753 3959:718 4510:335 4580:304 4642:291 4704:290 4779:306 4854:341 5275:635 5367:671 5451:680 5534:665 5621:625 6408:74 6516:18 6623:0 9752:0`,
crossings: `1047010194|2574|262329156|216|600|
1047010194|2701|1304112964|108|600|
1047010195|3358|262329156|97|600|
1047010195|3227|1304112964|228|600|
1075988777|4558|284850597|813|600|
1075988777|5742|1127661603|564|600|
1075988777|6545|1560968269|217|600|
1127661601|5450|284850597|975|600|
1127661601|4014|1127661603|370|600|
1127661601|3403|1560968269|123|600|`
});
