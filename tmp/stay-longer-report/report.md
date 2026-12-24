# The twenty fixes in Studio

Tried on 24 December 2026 in a local copy: commit 0aba4e09 in the newest full map that could be read from disk (22 December). The shared place was never opened, saved or published. PC view 1920 x 1080 with the tester kit on, unless a line says otherwise. Studio ran at about 33 frames a second because other windows were open.

**Complete, except steps 9 and 10 (watching, travel to a friend), which were left out.** Part E used Studio's device simulator, with a new Play session for each device. No real phone, tablet, TV or controller was used.

## A. Errors

No error from a script of ours, on the server or the client. That covers joining, two whole matches with bots (one lost, one won, both ended by themselves), every window except Invite and Admin, and building. The only two errors in the client log came from the tester's own commands.

Warnings that name our work, all because a local file has no data stores:

- The archive and the clans can't reach their data stores
- Couldn't look up the weekly reward (`ServerScriptService.Server.Showcase:64`)
- Tablet board and clan request board failed
- The notice that the tester kit is on

Not opened: Invite, because it opens Roblox's own invite window, and Admin.

## Steps

| Step | Result | What was seen |
|---|---|---|
| 2 Start text | Passed | "DRIVE INTO AN AIRLOCK TO FIGHT" and "Starts 10 s after you're in". The launch came 10.26 s after getting in. |
| 3 First fight guide | Passed, with a made-up match | New player, tester kit off. In the mech while a match runs: "The next match opens after this one", no marker. In the break: "Walk into an airlock for a real match", and the marker is on an airlock. With one player no match can run meanwhile, so a script published the phase "Fight". A script also moved the mech to the target and destroyed it. Repairing and opening the Rustbox were done by hand. |
| 4 Kill list | Passed, one part not seen | Four lines at once at the top right, clear of the scores. Each was gone after about 6.2 s. Long names end in "…". The four lines were sent by a script with made-up names; real kills also added lines. The list is empty when the results show. Not seen: next to Roblox's own player list, which wasn't on screen. |
| 5 Rival | Passed | Destroying the best rival (1,360) switched the bar to the next one (1,108) at once. |
| 6 Repair | Passed | NO SCRAP on the dial, "Out of Scrap", "Stand still to repair", "Repairing, stay still", "Hit! Repair stopped", "Fully repaired". Small: while driving, "Repairing, stay still" flashes for about 0.05 s first. |
| 7 Lost gun | Passed | Last gun: "CANNON LOST: NO GUNS LEFT" and "Ram them, or stand still and repair" for about 6 s, and the red cross stays. One of several: "MACHINE GUN LOST" for about 3 s. With 0 Scrap: "Ram them, or find Scrap to repair". |
| 8 No shake | Passed | A full World-Breaker charge (1.54 s) and shot moved the camera 0.049 studs in 6 s. Standing idle moved it 0.054 in 2 s. Turn 0.02 degrees, no zoom. A script fired the gun, on an anchored mech. |
| 9 Watching | Not tried | Needs a two-player test, which starts three more Studio processes. Three other windows were open, so that breaks the limit. |
| 10 Travel to a friend | Not tried | Same reason. Travel itself opens and lists the dock, elevator, arenas and spectator area. |
| 11 Reward sound | Passed | Two contracts finished together and Reward rang once. The Win sound started 0.26 s later, over it. |
| 12 Save notices | Passed | With `SaveFails` at 2: "The game is having trouble saving. It keeps trying." Gone at 0. |
| 13 Dots | Passed | The dot on SHOP went away after opening the Crates tab and stayed away after buying a crate. |
| 14 Crate prices | Passed | Rustbox 1,600 Scrap or 9 Robux, Lockbox 4,800 or 15, Warden 19,200 or 19. With 100 Scrap only the Scrap prices turn red with a lock. |
| 15 Buying a crate | Passed | The page stays and scrolls up, "You bought a Rustbox.", "You have 54 to open" (was 53), 1,600 Scrap less. BUY is about five screens below the top. |
| 16 Part page | Passed | Lattice Rail: "vs your Rebar Rifle: Better: +9 Health. Worse: -1.2 Damage a second, +6 Power". The numbers are right. No comparison for a kind the mech lacks, or for the part itself. |
| 17 Featured | Passed | A deal's card opens the Black Market with it picked and BUY in view. Nothing was bought. The Rustbox card opens its page with no crates to open; with crates it opens the crate list, as the code intends. |
| 18 Leaderboard | Passed with made-up rows | "You: 4,120. 5,881 more to reach the top 50." above the list, which starts below it. Gone on Most copied. The other two archive tabs weren't opened with rows. Rows and score were made up, the sentence is the game's own. |
| 19 Big mech | Passed | 339 parts, 20 cubes placed and 20 removed. Longest frame per click: placing 75 to 113 ms, removing 58 to 99 ms, against about 30 ms for a normal frame. Each click rebuilt only the one to three pieces that changed, and the number of parts shown never dipped, so no flicker. Undo, redo and mirror gave the right counts. Not compared with plain dev yet. |
| 20 Refused click | Passed, one text not seen | Overlap: red part, "Another part is in the way", one Failure sound. Too big: "That makes the mech bigger than 120 studs", one Failure per click. A sweep made one Failure for the press and none while moving. The text is yellow, only the part is red. Not seen: "past the edge of the building space". Opening the builder moves every mech to the middle and 120 studs is the limit, so the edge at 320 studs doesn't seem reachable. |
| 21 TV | Passed, one flaw | Android TV, 1080p. Hangar, Shop, a crate's page, a part's page, Daily, Awards, Travel, Clan, Stats, builder (Parts and Paint) and a fight: nothing cut, overlapping or too small. The kill list, NO SCRAP and the lost gun text are clear of each other. The Leaderboard covers half of the menu buttons (finding 10). |
| 22 Controller | Passed, buttons not pressed | A script selected things, a mouse did the clicks. All ten hangar buttons take the selection. After buying, it lands on OPEN. Each Travel row takes it and scrolls into view. Windows start with something selected. Not seen: friend rows, because no friend was there. The D-pad and A presses that Studio's test tool sent had no effect in the hangar, so real controller buttons weren't tested. |

## Phones and tablet

Tried on each: hangar, Shop, crate page, part page, Daily, Awards, Travel, Clan, Stats, Leaderboard, builder (Parts and Paint) and a fight with four kill lines and a lost gun.

| Device | Result |
|---|---|
| iPhone 16 on its side | Everything fits. X and the shop tabs are 44 high. |
| iPhone 16 upright | Everything fits. The Clan tab INVITES is cut off by the X. |
| Galaxy A06 on its side | Three problems: findings 7, 8 and 9. Clan, Stats and the part page need scrolling. |
| iPad 10th generation on its side | The builder shows keyboard hints (finding 6). The rest is fine. Building by tapping works. |

## Found on the way

Fix first:

1. **Crates are black at first.** The first time the Crates tab opens after joining, five of the six crates are solid black. Normal when looked at 8 s later.
2. **Part pictures are empty at first.** Right after opening Your Parts, about half the cards in view are empty, and nothing says they are loading. All were there about 15 s later, including the five from the first report. So nothing is missing, it is only slow. The PC was busy.
3. **"0 things to fix" in red.** Take away the blocks above a leg and the leg turns red, but YOUR MECH says "0 things to fix" (`BuilderUi.luau:906`). It should name the loose part.
4. **The results countdown sticks on 1.** "BACK IN THE HANGAR IN 1" stayed for 4 to 5.5 s in both matches.
5. **The red damage flash stops short** of the left and right edges on phones with a notch (`FightFeedback.luau:76` sets `IgnoreGuiInset` but not `ScreenInsets`).
6. **iPad: the builder shows keyboard hints** (W A S D, "Press Q to pick a part") and a crosshair. REMOVE, ROTATE, REDO, CENTER and ARCHIVE only show while Parts or Paint is open. `BuilderLayout.of` picks the PC layout by size and never asks for touch.
7. **Galaxy A06: the kill list covers the jump button.** It moves to the bottom right there.
8. **Galaxy A06: Daily's cards are cut off** at the bottom, and the "MATCH 1" labels are missing.
9. **Galaxy A06: small builder buttons.** REMOVE, ROTATE and the others are 84 x 30, below the 44 that thumbs need. On the iPhone they are 41 high, on the iPad 34.
10. **The Leaderboard doesn't hide the menu** like other windows do, so it covers half of the buttons on iPad and TV.

Smaller:

11. **Mirror hint starts a sentence in lowercase:** "The mirrored side is left out: nothing holds it there. put it on a square side of a cube or a frame".
12. **The player's name tag shows through** the results band behind DEFEAT.
13. **Weak colors:** the pink-red lost gun and kill texts on orange sand, and grey Junk names on dark panels.
14. **The ADMIN button covers the LEADERBOARD title** on phones on their side. Only admins see it.
15. **Paint with a controller** starts on black, although Bone is the chosen color.
