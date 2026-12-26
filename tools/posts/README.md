# Brunei's immigration posts

Twelve posts in eleven files (`posts/<post>.js`; the two Serasa terminals share one). Positions: `positions.csv`.

- Switch: `POSTS_ON` in `index.html`, one for each post, all on since the owner's yes (26 December 2026, 23:17 UTC). A post switched off can still be tried with `?posts=tujoh`; `?posts=off` shows none. After changing a switch run `node tools/files.mjs`.
- Drawing: `posts-game.js` (roofs, booths, barriers, signs, flags, lamps, jetties). Buildings are drawn by `places-game.js`, unchanged.
- Data: `around.py <data> <out> <posts>` takes the buildings round each post from the open map; `build_posts.py <data> <out> <posts>` adds the hand-made part in `plans.py`, checks that nothing stands on a road, and writes `posts/`.
- The posts are cut to today's roads. If a road near one moves, build that post again.
- Position, outline and height come from OpenStreetMap, Google Open Buildings (2023) and Overture Maps. Sign wording, booths, barriers, flags and most wall colours are typical, not copied from photos.

# Tests, 26 December 2026 (UTC), on main 657edd9 plus this branch

- Nothing solid stands on a road: checked by `build_posts.py` for all eleven files, 0 found.
- Auto drive of about 1.4 to 2 km to and from ten of the eleven sites, with traffic, posts off and posts on: no crash and no hit with the posts on, and the same end of trip either way. Trips to the airport, Serasa, Muara and Anduki sites do not end by themselves within 5 minutes, off or on, because the test aimed at a point away from any main road; the way back was fine. Putat has no main road near it and was looked at only.
- Memory: 7 MB more with all posts on (777 to 784 MB of JavaScript memory at Sungai Tujoh), 6 MB of it shapes.
- Day, night and a phone-sized screen looked at in a desktop browser. No errors in the page.
- Roads, routes, traffic and online play: no line of theirs is changed. Not tried: a real phone, two players online.
- Known: at Kuala Lurah the road surface is missing under the roof in the live game already (ways 463864190 and 463864192 are marked tunnel at height 0). It belongs to the road data.
