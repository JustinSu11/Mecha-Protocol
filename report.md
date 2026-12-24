# New screen colors: Studio test

PR 1277, branch `feat/ui-colors-gray-green` at b9a192bc, tested 2026-12-24 in a local copy of the place with one player and the tester kit. Sizes come from Studio's device emulator. The test ended early because the PC ran short of memory. Pictures are in `pictures/`.

## The worst three
1. **iPhone upright, fight:** the joystick lies over the "100%" of the power bar and the jump button over "explodes at 25%". Neither can be read well (64).
2. **iPhone upright, shop:** the tab strip is 115 px wide for 562 px of tabs, so only one tab shows (61, 62). On its side, SEASON is out of view on the iPhone (41), and EXTRAS and SEASON on the Galaxy A06 (51). The strip scrolls, but little shows that.
3. **Featured with 0 Scrap:** the big deal keeps its price in white without a lock, and only the word BUY turns light red. The small cards beside it do show a lock and a light red price (36).

Whether 1 and 2 are new with this PR was not compared with `dev`.

## Steps
| Step | State | Result |
|---|---|---|
| 1. Errors | Done | No error or warning from our scripts, except the data store lines a local file always gives (archive, clans, weekly reward). The other warnings come from the test tool resetting the camera |
| 2. Pictures | Partly | All windows, the builder, the emote wheel and the fight HUD are there. Match results only on the iPhone (45). Missing: results on PC, the wheel around the pilot, and the game's Invite window (INVITE opened Roblox's own, no invite was sent) |
| 3. Flip with the pointer | Done | See below |
| 4. Controller | Mostly | Tab, Black Market card, shop card and TRAVEL flip on and off, and everything is as before afterwards. A Buy button with enough Scrap was not tried. Selection was set by script, not with a real controller |
| 5. Changing text | Done | Pointer held on Buy: Scrap 10,000,300 to 0 turned it grey with a light red price at the next look, 1.5 s later. 0 to 5,000 turned it white with dark text. Colors were right after leaving |
| 6. Prices | Done | With 0 Scrap, prices are light red with a lock and fit in every card, also old and new price together. The exception is number 3 above. The red is #ffa3a5, which looks pink |
| 7. Sizes | Mostly | Hangar, Featured, Parts, builder and fight HUD on each size. Missing: the Parts list on the iPhone on its side (42 is a part's page) |
| 8. Speed | Done | No clear cost, but a rough number, see below |

## The flip
| Button | On | After leaving |
|---|---|---|
| DAILY, TRAVEL, SHOP, STATS | white, dark words | same as before |
| Shop tabs, type filter, GRADE, SELL, BACK, X | white, dark words | same as before |
| Shop, Black Market and parts cards | only the name plate turns white (35, 37, 39) | colors back. The spot behind the part changes size, which is its own animation |
| Buy with enough Scrap | white, dark words (32) | same as before |
| Buy with too little Scrap | does not flip, stays grey (34) | same |
| Travel row | white, dark words (38) | same as before |

- 21 quick passes over edge buttons, and 68 over shop tabs, filters and cards, left nothing white.
- Closing the shop with X under the pointer left nothing white.
- A tab clicked with the pointer on it shows as picked afterwards.

## Speed
Parts window with 536 cards, 15 of them in full view, 5 s each. Other Studio windows were open and the PC was short of memory, so everything was slow.

| | Average | Median | 95% |
|---|---|---|---|
| Still | 72.7 and 79.4 ms | 50.9 and 57.3 ms | 201 and 154 ms |
| Pointer moving | 68.7 and 87.2 ms | 48.1 and 53.5 ms | 144 and 170 ms |

## Smaller things
- Leaderboard: the box behind the 3D preview is still navy, not the new grey (21).
- Emote wheel: the light figure nearly disappears on the white wedge (22).
- Season: "FREE" stands on no panel and is hard to read over the BUILD sign (07).
- Galaxy A06, builder: the hint line covers the bottom of the list, at UTILITY (53).
- TV: no cut text in the shop, builder or fight HUD. The emulator already reported the display size as Large.
- The purple ADMIN button covers part of the results on the iPhone (45). Only admins see it.
