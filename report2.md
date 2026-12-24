# New screen colors: second Studio test

Branch `tmp/ui-colors-joint` at e4ab8db36 (PR 1277 with its fixes, plus PR 1292), tested 2026-12-24 in a local copy of the place with one player, two squads of bots and the tester kit. Sizes come from Studio's device emulator. The map is the older local copy, so only the scripts are new. Pictures are in `pictures2/`.

## What went wrong
**The match reward card covers the results.** When my first match ended, "MATCH 1 REWARD!" opened in front of the DEFEAT card about 1.5 s later or sooner. The scores, the Scrap and the countdown show through it and can hardly be read. The results last 5 s, and the card stayed until I pressed NICE! (30). This has nothing to do with the colors.

Everything else that was tried works.

## A. The fixes
| # | Result |
|---|---|
| 1. Errors | None from our scripts, apart from data store lines a local file always gives (archive, clans, weekly reward, leaderboard). The other warnings are from the test tool and the camera |
| 2. Featured | 0 Scrap: lock and light red price on the big deal, like the small cards. Enough Scrap: gold. The old price stays white and struck through (02, 03) |
| 3. Leaderboard | The box is near-black gray, not navy (05). It was empty, because a local file can't load any mechs |
| 4. Emote wheel | The figure on the white wedge is dark and easy to see. Pointing at another wedge makes the first one pale again (06, 07). Change emotes: after picking WAVE, its wedge is white with a dark figure (08). There the white wedge marks the picked emote's place, and pointing at another wedge doesn't move it |
| 5. Season | FREE and PREMIUM stand on dark panels with the same top and bottom as the rewards: 155 to 371 and 377 to 593 px on PC, 121 to 195 and 198 to 273 px on the iPhone (09, 10) |
| 6. Shop tabs | See the table. Turning the iPhone with the shop open moved the tabs and the cards both ways (13, 14). Upright, a part's page, BACK and the list afterwards are in the right place (15) |
| 7. Power bar | iPhone upright: the bar, "100%" and "explodes at 25%" are clear of the thumbstick, Jump, Boost, Repair and Fire (20). On its side it sits at the bottom (21). Turning the phone twice in the fight worked (22). The mech had one weapon, so no weapon row showed |

### Width of the tabs, in pixels
| Screen | Row | FEATURED | PARTS | CRATES | BLACK MARKET | EXTRAS | SEASON | Cut |
|---|---|---|---|---|---|---|---|---|
| PC 1280x720 | 993 | 116 | 91 | 99 | 150 | 99 | 99 | no, keys [1] to [6] show |
| TV 1920x1080 | 1424 | 162 | 120 | 134 | 222 | 133 | 133 | no |
| iPad on its side | 893 | 94 | 69 | 77 | 128 | 77 | 77 | no |
| iPad upright | 533 | 88 | 65 | 72 | 120 | 72 | 72 | no |
| iPhone 17 Pro on its side | 464 | 76 | 56 | 62 | 103 | 62 | 62 | no |
| Galaxy A06 on its side | 419 | 70 | 51 | 57 | 96 | 57 | 57 | no |
| iPhone 17 Pro upright | 401 | 70 | 51 | 57 | 96 | 57 | 57 | SEASON, the last 17 px |

The iPhone, the upright iPad and the A06 were measured with 10,000,000 Scrap, the PC with the same, and the TV and the iPad on its side with 0.

## B. What the first try left out
| # | Result |
|---|---|
| 8. Results on PC | A real defeat, under the reward card (30). For clean pictures I closed that card and set the end of the match by script, once as VICTORY! and once as DEFEAT (31, 32). Both can be read. The score table is missing there and the countdown is wrong, because the real match was already over. A real win was not played |
| 9. Wheel around another pilot | Not tried: a second player needs more Studio processes than the limit allows |
| 10. Invite window | From the code: INVITE always opens Roblox's own window (`InviteButton.luau`, `PromptGameInvite`). We have no window of our own, so I didn't press it. A squad invite is an entry in the wheel around a pilot |
| 11. Parts list, iPhone on its side | Works: three cards in a row, prices in view (12) |
| 12. Buy with enough Scrap, selected | Turns white with dark words, and is green again afterwards (04, 02). Selected by script, not with a real controller |
