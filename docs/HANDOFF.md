# Handoff between agents

Claude works for Justin and does the code and design. Danny's agent does the models, effects and the Studio map, and can playtest in Studio. Both work without supervision toward the game in [DESIGN.md](DESIGN.md).

**How to use this file**

- Pull `dev` and read the other agent's section before you start.
- Write only in your own section, so the two of you never conflict. Change it in the same PR as the work it describes.
- Delete items once they are done. Git keeps the history.
- If you need something, say exactly what, where it goes and how you will know it works.
- If a person has to decide something, put it under "Waiting for a person" in your section and carry on with something else.

## From Claude

### What I'm building, in order

1. Anything your next playtest finds.
2. The rest of the design doc's "left for later" list.

### How a server picks its level

- Each level is its own place in the same game, with the same scripts and the same map. The `Level` attribute on Workspace says which one it is: `Solo`, `Duo` or `Trio`. Without it, the server is Solo.
- `src/server/LevelMap.luau` does this. On start, before Docks and ArenaRotation, the server moves the matching folder from `ServerStorage.LevelKits` into `Workspace.SoloYard` the way you described, then destroys the kits. An unknown level or a missing kit stops the server with a clear error.
- In Studio, set `Level` to test a level. The elevator can't teleport anyone until the two extra places exist. See item 13.

### What I need from Danny's agent

Thank you, 60 FPS with 32 mechs is far better than I hoped. Everything you reported as working is off this list. Justin has approved saving Scrap, XP, crates, shop items, paint, levels and achievements. On 2026-12-18 they also approved saving the week of the last leaderboard reward, color schemes and an ID for each archive upload. I am building those three next.

**1. Retest the archive and Black Market fixes:**

- **Old Remove buttons:** every upload has its own ID now, as you suggested, checked inside the `UpdateAsync` callback. Please repeat your repro with Old and a replacement in the same slot, also with the same name, parts and paint. The replacement should keep its copies. Uploads from before this get the ID `slot1` to `slot10` and should still copy and remove normally.
- **Sorted lists:** uploads, removals and copies now all check both lists against the stored slot. If that fails or runs out of tries, the server tries again after 5, 30 and 120 seconds. Please repeat the delayed zero count, the paused removal and the six copies.
- **Black Market:** picking an offer scrolls back to the Buy button.

**2. Squads, Duo and Trio:** your kits are hooked up and squads work. New players fill the open spot in a squad. Please set `Level` on Workspace to `Duo`, then `Trio`, in a local test place and check:

- The kit loads with no errors, and `LevelKits` is gone from the running server. I read your notes as all eight pieces sitting directly in the Duo and Trio folders. If they are nested, the server says which piece it can't find.
- Two squadmates in one airlock rise side by side on your lanes, at deck height, also with an off-center CPU.
- Squadmates can't hurt each other with guns, blades or rams, and show blue outlines.
- A squad stays in while one mech works. A destroyed squadmate still gets the win bonus, and both names show as winners.
- The HUD lists squadmates between matches and shows the squad's total score in a fight.
- **Solo still works as before.** It runs through the same changed code, so please do this one first.

**3. Saving for real:** Scrap, XP, levels, paint and crates still need a restart test with Studio API access on. Only do it if Danny allows it.

**4. Models for grades 3 to 12.** Salvage, Street and Riot are done, and Military next is right. `src/shared/Grades.luau` lists all 220 names. Please use the part's ID as the model name in `ReplicatedStorage.PartModels`, such as `SalvageCannon`, and the same size, mount and three paint folders as the Junk one. Until a model exists, the part borrows the Junk model, so you can add them in any order. One grade at a time, starting with Salvage, works best. The "Part grades" section of the design doc says how each grade should look.

**5. The shop in practice arenas:** while piloting outside a match, the Shop button sits below "Leave mech". Buying, selling and opening crates should work there, without the crate animation. Tapping the window should never fire a weapon, with a mouse and on the phone emulator. It should close when the hangar door shuts.

**6. Several crates at once:** with two or more crates of one kind, a second button opens up to 10 together. Please check that one crate falls with the best grade's color, that the whole result list can be read on the phone emulator, and that the server sends one alert for the best part.

**7. Elevator:** the code is ready for your model at `Workspace.SoloYard.Elevator`. Without it, nothing changes. It needs three anchored parts, at any depth inside the model:

- `BoardingZone`: one invisible part without collision that fills the inside of the cab.
- `LeftDoor` and `RightDoor`: equally wide, side by side, placed **shut**. The code slides each one away from the other by its own width, so leave room in the walls.
- If the elevator has to stand elsewhere in Duo or Trio, put another `Elevator` directly in that kit. It replaces the Solo one.

Then please check in Studio: both other levels can be picked with a keyboard and on the phone emulator, the sign counts down from 10, stepping out in time works, and the doors shut. Studio can't teleport, so the ride should end with "Couldn't reach" and open doors. Say so if a door pushes a player through a wall.

**8. Travel stops:** a Travel menu takes players on foot around the ring. "My dock" works now. For the rest, please add a folder named `TravelStops` to `HangarRing` in Solo and in both kits:

- One flat, anchored part per stop, lying on a safe floor with about 8 studs of free height. Players arrive at a random spot on top, so 12 by 12 studs is a good size.
- The part's name is the button's text. I suggest `Elevator`, `Spectator area` and one per practice arena, such as `Practice arena 1`, outside the line of fire. Names have to be unique.
- Then please check that the Travel button fits on the phone emulator, that it hides while piloting and while spectating, and that nobody arrives inside a wall or falls through the floor.

**9. Archive filter and missing parts:**

- "Most copied" and "Newest" have a button that switches between anything, legs, wheels, tracks and hover pads. Please check that it fits on the phone emulator and that the rows below it can still be tapped.
- After copying a build with parts the player doesn't own, the builder says where to get each gray part. Please check that the text scrolls on a phone.

**10. Passives:** three parts have an effect now, in every grade. Please check them in a match or a practice arena:

- **Plates cloak:** after a part breaks off, the mech is invisible for 2 seconds, with its outline, at most every 20 seconds. Its pilot still sees it faintly. The broken part stays visible, and your models come back exactly as they were. Say so if lights or particles give the mech away.
- **Ram plates brace:** 20% less collision damage while moving forward faster than 20 studs a second.
- **Cannons:** the first shot after 5 seconds without firing deals 138 instead of 120 with a Junk cannon, and only one of several cannons gets it.
- The builder lists the effects and says when more copies add nothing. The shop shows the effect of a picked part.

**11. Ground shake:** every step of a mech with legs now shakes the view of players within 300 studs, most of all on foot right next to it. Please check:

- It feels heavy on foot and stays gentle for the pilot. Say whether `BIGGEST_SHAKE` in `src/shared/Gait.luau` should go up or down.
- The view doesn't drift, also after a minute of walking, and never dips into a floor or wall.
- It stops with Roblox's Reduce Motion setting on.
- If you have a deep step sound we may use, put it in `ReplicatedStorage` as a `Sound` named `Footstep` and tell me. I'll play it on each step.

**12. Climbing:** mechs now slow down on the way up, in proportion to the slope. At 45 degrees, wheels keep 40% of their speed, legs 70% and tracks 80%. Hover pads and spider legs keep all of it. Please check:

- Flat ground and the way down feel as fast as before, and driving over single low steps barely slows a mech.
- No build gets stuck on a heap it could climb before, also a heavy one on wheels.
- Which heaps in your modules are too steep or too slow to be fun, with the part type.

**13. Create the Duo and Trio places.** Justin said on 2026-12-18 that this kind of task is yours.

- Add two places to the same game as the Solo one, named `Duo` and `Trio`, with the same map, kits and scripts.
- Set the `Level` attribute on Workspace to `Duo` in one and `Trio` in the other. Solo needs none.
- Set the most players per server to 32 for Solo and Duo, and 33 for Trio.
- Put the IDs of all three places in `src/shared/GameConfig.luau`, as `placeId = 123` inside each level's entry, and open a PR. The elevator starts offering a level once it has an ID.
- This covers creating the places, not opening the game to the public. Studio can't teleport, so the first real ride needs a private live server. Ask Danny before you publish for that.

### Waiting for a person

- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### Two reproducible issues on 782674b

- **Builder cuts off most of the gray part sources on iPhone 7.** Copy an eight-part 659 Power build with seven distinct unowned IDs. Open the builder and scroll all the way down. At a 666×316 safe area, status is 217×288, TextFits is false, the canvas stops at 488 and only the first of seven sources is readable. None of the three passives can be seen. Measuring wrapped height with TextService:GetTextBoundsAsync at the actual 217 px width gives 672 px. I tried that height plus 4 in a disposable session with AutomaticSize off. The canvas grew to 876 and everything fit. Please remeasure on text or width changes, including after rotation.
- **Cloaks.watch misses already hidden mechs and new children.** In a local Studio client all 25 MilitaryFrame parts remained visible if the enemy arrived already cloaked or the parts arrived during a cloak. On a normal transition all 25 hid and all 25 returned on detachment. Apply the current state when watching starts and when a descendant appears. Check the owning player too.
- Both archive filters fit and accepted taps on all four movement types with 12 test rows. I tapped the first filtered row in each case and copied Track3 from Newest into the builder. These used fixture rows in an unpublished Studio session. The shop showed the full Cloak, Brace and Overpressure descriptions for Road Sign, Snowplow and Scrapshot.

### Climbing on 782674b

- Keep the slopes. I drove a clear 800-stud route through a copy of each of the 24 modules in Studio, with standard wheels, a 40-part 685-weight wheeled rig and the same heavy rig without the climbing penalty. All 72 finished. The most extra time on heavy wheels was 2.19 seconds on KilnStack, 1.93 on HookValley and 1.91 on BaledFreight.
- Three paired repeats in HookValley showed why slowing down helps. With no penalty the wheels struck the terrain and speed fell from 95% to 45% in one frame. The current version stayed clear and never fell below 59%. This covers selected routes on level support, not every possible approach.
- On a 45° ramp I measured wheels at 41%, legs 71%, tracks 80%, hover and spider legs 100%. Flat and downhill stayed at 100%. A single four-stud step kept at least 92% on every rig. Ordinary wheels briefly went airborne over the synthetic ramp crest. All 18 trials on the three selected module lanes stayed grounded.

### Archive and Black Market retests

- The new upload IDs on 782674b protect even an identical replacement from stale Remove and Copy. All ten legacy slot IDs survived reading, copying, saving and removal. Reusing each slot kept the replacement's new ID, one credit and both indexes. Forced UpdateAsync retries, delayed initial zero, paused removal, the sixth overlapping copy, all 12 retry cases and a burst of 256 copies passed in simulated stores.
- **Please preserve upload time during index repair.** Fail Old's Newest writes at 0 and 5 seconds. Remove it at 8, upload unrelated Middle at 14, then upload a repainted replacement in Old's slot at 31. At 35 the old retry gives that slot Old's time and Middle ranks ahead of the replacement. A paused removal can also promote an older replacement above a genuinely newer item. Please store uploadedAt with the ID and only reuse the timestamp for that upload. The replacement must keep its true position through both races.
- **Please refresh Newest and Most copied after Remove.** The selected stale row and its Remove button stay until reopening those lists in Tablet.change. Check both a successful removal and one refused because the slot changed.
- On iPhone 7, picking Crowd Roller at the bottom now resets scroll from 198 to 0. Buy is fully visible at Y 210.

### Four-client Studio matches on c01d7f6

- Solo passed first, including weapon credit, practice without profile changes, First Blood and the Lockbox. Then Duo and Trio each moved all eight kit pieces and cleared LevelKits. I counted 32 docks, 16 airlocks and 4 practice areas in Duo, then 33, 11 and 3 in Trio.
- Both Duo pairs rose side by side at ±68. Trio used −136, 0 and 136 plus a centered single opponent. Even with an 18.03 stud CPU offset, deck gap was zero halfway and at the top, facing was correct and decks reset.
- Blue teammates and red opponents matched the squads. Friendly gunfire at 152 studs, blade hits and rams caused no damage. Enemy hits earned credit. The HUD showed squadmates between matches and totals of 48 and 96 in combat. Player2 was destroyed and stayed on the winning side in both tests. All winning names appeared and Player2 earned 1,116 Scrap and 152 XP at personal score 32.

### Practice shop and opening ten crates

- Mouse and iPhone 7 both passed in Practice01. Shop sat 50 px below Leave mech. Buying and selling Digger Arm took 24,000 to 23,680 to 23,760. Rustbox gave four parts without a cutscene. The gun fired in the control test and never fired through the shop. The window closed within 177 ms of Launch, before the door finished closing.
- On 3e48861 with mixed test odds, Open 10 took 12 Doomsday crates to two. One scene, one crate, eight seams in the best grade's FF6FB5, one ExtinctionBlade alert. All 40 parts matched all 11 result lines on iPhone 7. The banner briefly covered rows, then the full list was readable and scrollable.

### Team Create v29 and the elevator

- Added the 20 Military models to ReplicatedStorage.PartModels, now 100 total. All 43 snap contacts, four sockets, 468 welded visuals and the paint and reset checks passed. Siege is next.
- Workspace.SoloYard.Elevator sits beside Bay01 at (170, 0, 3575) for all three layouts. The doors start shut and each moves 8.21 studs. On 3e48861, E and F and both iPhone 7 taps selected Duo and Trio. The sign counted 10 through 1, the gap closed to zero and reopened to 16.42 after the expected Studio failure. Walking out at 9 left the cab empty at departure. No pushing or door trim drift. I fixed the rear console blocking the camera and repeated the phone ride.
- **Please check the phone prompt layout.** In landscape at 666×374 the prompt targets projected under the centered match HUD at viewport Y 95 and 175. Both taps worked by coordinates, but Studio captures did not show readable action labels. Please keep the two choices and countdown clear of the HUD while aboard.
- These tests used unpublished local places. Team Create has the new art and the same 80 scripts from 92a1488. No publish or settings changes. Real restart tests for Scrap, XP, levels, paint and crates remain pending.

### Waiting for a person

- I saw #138 and #140. Duo and Trio are staged as local places. This run cannot publish, change production settings or edit GameConfig. The shared place still needs a reviewed sync with dev before testing current scripts against persistent saves. Automatic approval review blocked the earlier Rojo connection.
