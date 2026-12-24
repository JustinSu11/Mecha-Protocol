# Second and last Studio try of the new screen colors

This branch, `tmp/ui-colors-joint`, is PR 1277 (new colors, with dev from 11 UTC merged in) plus PR 1292 (upright phones). It is only for this test and never gets merged. All rules of `JOB.md` (branch `tmp/ui-colors-try`) still count: a local copy only, never the shared place, nothing published, no edits of the game's code.

**Before opening Studio:** drive C needs at least 20 GB free and at most four other Studio windows may be open. Otherwise wait and tell me. One window of your own, closed at the end, the empty window too.

## A. The fixes

1. **Errors:** join, open every shop tab, the leaderboard, the emote wheel and a fight. List every error or warning that names a script of ours.
2. **Featured, 0 Scrap:** the big deal's price is light red with a lock, like the small cards. With enough Scrap it is gold, and the old price stays white and struck through. Picture of both.
3. **Leaderboard:** the box behind the 3D preview is dark gray, not navy.
4. **Emote wheel:** point at a wedge. The figure on the white wedge is dark and easy to see. Point at the next one: the first figure is pale again. The same in Change emotes, on the wheel, after picking an emote.
5. **Season tab:** FREE and PREMIUM stand on a dark panel, lined up with the rewards beside them (top, bottom, gap). PC and iPhone on its side.
6. **Shop tabs:** all six show, and none is cut off, on PC, TV, iPad (both ways) and iPhone 17 Pro on its side. On a Galaxy A06 on its side a small part of SEASON may be cut. On an upright iPhone they stand on a line of their own under SHOP, nothing overlaps, and at most the end of SEASON is cut. Note the width of the row and of the tabs in pixels. Turn the phone while the shop is open, both ways: the tabs and the cards below move along. Open a part's page and go back, upright: BACK and the panel are in the right place. On PC the tabs still show their keys, [1] to [6].
7. **Power bar in a fight:** upright iPhone: the bar, "100%" and "explodes at 25%" are clear of the thumbstick, Jump, Boost, Repair, Fire and the weapon row. On its side it sits at the bottom as before. Turn the phone during the fight.

## B. What the first try left out

8. Match results on PC, once as winner and once not.
9. The wheel around another pilot, if a second player can be made in a local server test. Skip it if that needs a second Studio process that breaks the limit above.
10. Our own Invite window. If INVITE opens Roblox's window, say what decides that. Send no invite.
11. The shop's parts list on an iPhone on its side.
12. A Buy button with enough Scrap, selected with `GuiService.SelectedObject`: it turns white with dark words, and is green again after.

## Report

Pictures and `report2.md` on your own branch as last time (`claude/project-thread-qm7spr`), pictures in `pictures2/`, at most 1280 wide. Keep the picture of each fix, upright ones at their full height. Then answer with the branch, what failed, and whether your window is closed.
