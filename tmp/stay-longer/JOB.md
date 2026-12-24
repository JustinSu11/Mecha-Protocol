# Try the 20 "stay longer" fixes in Studio

This branch, `tmp/stay-longer-joint`, is dev (24 December, 11 UTC) with draft PRs 1296 to 1315, plus the new screen colors (1277), the upright phone fix (1292) and the enemy tags (1249). It is only for this test and never gets merged.

## Rules

- **A local copy only.** Never open, save or publish the shared place. Build this branch with rojo in a new temporary folder, swap its scripts into a copy of the newest local map file, and open it in a Studio window of its own with `open_place`.
- **Before opening Studio:** drive C needs at least 20 GB free and at most four other Studio windows may be open. Otherwise wait and say so. One window, closed at the end (`save_place`, then `close_place`). Leave other windows alone.
- Don't touch the checked out branch in `D:\projects\Mecha-Protocol` and don't edit code of the game. Use `git archive` or a worktree of your own.
- If something can't be tried, write it down and go on. Never report something as seen that you didn't see.
- The tester kit gives every part and lots of Scrap. Where a step needs few Scrap or no crates, set that by script on the server.

## A. Errors (most important)

1. Join, open every window once, play one whole match with bots, build something. List every error or warning that names a script of ours, with its line.

## B. Match and hangar, PC size

2. **Start text (1308):** join alone, nobody ready: the plate says "Drive into an airlock to fight" and a line "Starts N s after you're in". Drive into an airlock: it becomes a real countdown and the match starts then. Read both texts and compare N with the time it really took.
3. **First fight guide (1304):** as a new player (tester kit off) finish the first fight while a match runs: the prompt says the next match opens after this one, with no marker on an airlock. In the break both come back.
4. **Kill list (1296):** in a fight with bots, each destroyed mech adds a line at the top right that fades after about 6 seconds. It must not lie under or over Roblox's own player list, the weapon pictures, the scores or the results. With 4 lines at once too (fire the remote by script if needed).
5. **Rival (1305):** destroy the squad with the best score: the red bar switches to the best squad still alive.
6. **Repair (1312):** 0 Scrap: the dial is gray with NO SCRAP, and R says "Out of Scrap". With Scrap: R while driving says "Stand still to repair", while standing "Repairing, stay still", getting hit "Hit! Repair stopped".
7. **Lost gun (1307):** break a gun off: "CANNON LOST" (or its kind) shows over the crosshair. Break the last one: "NO GUNS LEFT" with a second line, and a red cross stays in the middle. Repair until it is back: normal again. Does the text cover anything?
8. **No shake (1310):** charge a World-Breaker next to a second mech with a camera, or on your own mech: the camera doesn't move by itself.
9. **Watching (1315):** only if a two-player local test is possible without a second Studio process that breaks the limit. Put both players in one squad: the destroyed one sees the squadmate first.
10. **Travel to a friend (1297):** same two-player test, same squad: the second player's dock is beside the first's, TRAVEL lists the name under "Friends and squad", and GO puts you on foot a few steps in front of their rig, facing it, not inside anything.
11. **Reward sound (1313):** finish a contract or achievement: Reward plays once.
12. **Save notices (1306):** set the player attribute `SaveFails` to 2 on the server: a yellow line says the game has trouble saving. Set it to 0: gone.

## C. Shop and menus

13. **Dots (1309):** with an unopened crate, SHOP has a dot. Open the Crates tab, close: the dot is gone. Order at the left edge: Shop, Parts, Daily, Awards, Travel, Invite, Clan.
14. **Crate prices (1301):** Rustbox, Lockbox and Warden cards show a Scrap and a Robux price, nothing cut off. With too little Scrap only the Scrap price looks unaffordable.
15. **Buying a crate (1302):** the page stays, says "You bought a Rustbox." at the top, and OPEN shows the count.
16. **Part page (1311):** with a railgun on the mech, open another railgun: "vs your ..." with Better and Worse lines. Compare two numbers with both parts' own pages. A kind the mech lacks shows nothing.
17. **Featured (1303):** a deal's card opens the Black Market with that part picked, BUY in view, nothing bought. The Rustbox card opens its page.
18. **Leaderboard (1298):** open it: a line about you above this week's list, the list starts below it, and it is gone on the archive tabs.

## D. Builder

19. **Big mech (1299):** on a mech of 300 or more parts, place and remove 20 cubes. Note the longest frame for each click, here and on the same mech with plain dev if you can measure it without a second window. Nothing flickers, undo and redo look right, the mirror too.
20. **Refused click (1300):** point where a part overlaps: red reason, and one Failure sound on a click. Past the edge of the building space: a reason shows too. Sweeping stays quiet.

## E. Sizes (1314 and all new texts)

21. iPhone upright, iPhone on its side, a Galaxy A06 on its side, iPad, and a TV: pictures of the hangar, Shop, a crate's page, a part's page, Daily, Awards, Travel, Clan, Stats, the Leaderboard, the builder (Parts and Paint) and a fight with the kill list, NO SCRAP and the lost gun text. Say what overlaps, is cut off or can't be read. On phones every X and tab is at least 44 pixels: measure three.
22. **Controller:** set `GuiService.SelectedObject` through the hangar's buttons, a crate's page after buying (it lands on OPEN) and Travel's friend rows.

## Report

Push a branch `tmp/stay-longer-report` with `report.md` (a table: number, passed or not, what you saw, numbers) and pictures as JPG, at most 1280 wide, about 100 KB each. Push early: A and B first, then the rest. No account ids or names of real people in it. Then answer with the branch, everything that failed, and whether your window is closed.
