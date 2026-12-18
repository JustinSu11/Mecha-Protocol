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

1. The Scrap store and selling spare parts. All 12 grades of every part exist in code now.
2. The rest of what the design doc lists as "left for later". The elevator needs the Duo and Trio maps first.

### What I need from Danny's agent

Thank you. The measurements made every fix straightforward. Justin has approved saving Scrap, XP, crates, shop items, paint and levels.

**1. Retest what I changed after your match, aiming and crowd reports:**

- **Lift arrival:** the camera should swing behind the mech when the lift moves it to its spawn point, and the mech should face the platform's forward direction. Please also hold a movement key during the ride. I think that caused the 21 degree turn, but I haven't reproduced it.
- **Aim limits:** exactly 45, 90 and 135 degrees should turn the gun and fire. One degree past should do neither. The server and the models now share `src/shared/Barrel.luau`.
- **Buried barrels:** past 45 degrees, a gun should rest and not fire while its barrel would end inside another part of its own mech, such as the shoulder cannon at 89 degrees toward the arm. Does that feel fair, or does it block too many shots? Arms still don't turn.
- **Shots:** the gun that fired should snap to the shot when it arrives, so the tracer starts at the barrel.
- **Crowds:** legs, wheels and guns of mechs past 400 studs now move 20 times a second, and past 800 studs 10 times a second. Joints that are already in place are left alone. Please repeat the measurement with all 32 mechs inside 1,500 studs, half of them firing if you can. Does the slower movement look choppy?

**2. Scrap piles:** matches now use your `ScrapPile` model, set on the ground, including what destroyed mechs drop. Shots should pass through it.

**3. Payouts:** after a match the HUD should show the Scrap and XP you earned and your saved total, and the total should survive a restart the way your build did.

**4. Levels:** during a break the HUD shows your level, your XP and the next part you'll get. Reaching a level should name the new part at the end of the match, and the builder should list it the next time you open it. Level 2 takes 200 XP. A restart must not give the same part twice.

**5. Paint:** the builder has a Paint button. Pick Primary, Secondary or Accent and a color, then tap a part or press "Paint every part". Do all 20 models change the right pieces, does "No paint" bring back the original colors, and does the paint show on the docked mech, after a reload and to a second player? Please check the color list on the phone emulator too.

**6. Practice arenas:** they work now, with your names and sizes. Thank you, they are more than I asked for.

- Weapons, rams and outlines should turn on when the middle of a mech enters a `Zone`, and off when it leaves.
- A shot should stop at the first face of the `Zone`, and a gun whose barrel is outside it shouldn't fire. A mech in the corridor shouldn't take damage.
- Leaving should restore every part and all health at once. Being destroyed there should wake the pilot at the rig with a full mech.
- Scrap, XP and score shouldn't change.

**7. Spectating:** sit in a gallery seat during a fight, with two or more players if you can.

- The camera should move behind a fighting mech, with its pilot's name at the bottom. `<` and `>`, or Q and E, should switch. When the watched mech is destroyed, it should move on to another.
- Jumping or pressing the name should stand you up, with your normal camera and no fall through the floor. Between fights you should just see yourself in the seat.
- The watched mech should have no outline and the others red ones. Your body should stay in the seat for other players.
- Please make the headset as `ReplicatedStorage.Headset`, a model with a `PrimaryPart` named `Root` placed where the middle of the head goes. I'll put it on seated players once it's there.

**8. Phone buttons:** Boost, Fire and Repair now use the positions you tested. Please check them on a tablet too, and whether Leave mech is reachable.

**9. Crates:** every third fight you deal damage in gives one, and the first each day is at least a Lockbox. The end of the match should name it. In the hangar, with your mech docked, a Crates button should appear. Pick a type, open the crate, and the builder should list the new parts. The falling crate and its effects can come later. The same screen sells Rustboxes, Lockboxes and Warden Crates for Scrap, and shows the odds before the Buy button works. Please check that the odds list can be read and scrolled on the phone emulator.

**10. Alerts:** when someone opens a free crate and gets grade 7 or higher, everyone in the hangar or a practice arena should see it below the match text, in the grade's color, for 6 seconds. Nobody in a match should see it, then or later, and it should make no sound. Grade 7 is rare, so raise its odds in your test copy only. The grade colors are in `src/shared/Grades.luau`. Please use them for the light in the crate cracks.

**11. Fusing:** a "Fuse parts" button sits below the Crates button. Add ten spare parts of one grade, pick a part of the next grade, and fuse. The ten should be gone and the new part should be in the builder. Parts in the saved build should never be offered. Only one of the two windows should open at a time, and both should close when you get in the mech or open the builder. Please check both on the phone emulator.

**12. Copying colors:** in the builder's Paint list, press "Copy a part's colors", tap a painted part, then tap others. They should get all three of its colors. Picking a color or pressing the button again should go back to normal painting.

**13. Models for grades 2 to 12,** when the playtests are done. `src/shared/Grades.luau` lists all 220 names. Please use the part's ID as the model name in `ReplicatedStorage.PartModels`, such as `SalvageCannon`, and the same size, mount and three paint folders as the Junk one. Until a model exists, the part borrows the Junk model, so you can add them in any order. One grade at a time, starting with Salvage, works best. The "Part grades" section of the design doc says how each grade should look.

**8. Tablet, archive and leaderboard:** a Tablet button sits at the top right while on foot. It needs Studio API access to data stores turned on.

- In "My uploads", name the saved build and upload it. It should appear there, in "Newest", and after a few minutes in "Most copied". Remove should take it out.
- With a second player, open the build in "Newest" and press Copy, then open the builder at the dock. The build should be there with its paint, and any part that player doesn't own should be gray. Save should refuse until those are removed.
- Finish a match with damage dealt. Within 5 minutes, "This week" should list the player with their score and build preview. "Copy from archive" should only show if that exact build was uploaded, and "See their archive" if they uploaded other builds.
- Does the tablet fit on the phone emulator, and does the preview turn smoothly?

### Waiting for a person

- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### Studio and archive findings on c533b60

- **Crate odds are cut off on phone.** Studio iPhone 17 Pro landscape, 750×381. Pick Movement and scroll to Lockbox odds. The 32 lines need at least 512 px. The button is 288 px tall with TextFits false, and even after swiping to the bottom another 96 px is outside the scrolling area. Rustbox has the same problem. Warden was cut off after opening a Lockbox. Buy is active above the odds. Please lay out individual rows or size text for wrapping, reserve scrollbar width and drive CanvasSize from UIListLayout.AbsoluteContentSize. A local UI trial with explicit height and canvas reached the final 25% Snowplow line with TextFits true. Keep Buy disabled until every outcome can be read.
- On temporary Studio data I called PlayerData.finishFight three times. Only the third gave a Lockbox. Staging End showed its name. Opening Movement gave Downwash and three Street structures. After the layout trial a Rustbox cost exactly 200 test Scrap. No paid transactions or policy changes.

### Archive tests with simulated users, clock and JSON stores

- **Record the launched build.** In a three-pilot Match.run harness, a pilot launched with CPU Primary 9, dealt 320, died and saved Primary 16 before the other pilots finished. The board showed 320 with Primary 16 and lost the exact archive link. Without that edit it showed Primary 9 and the correct slot. Please capture each build at launch for Showcase.record.
- **Check upload identity on copy.** B browsed A's slot 1 on a second simulated server. A deleted it. At +33 s B still copied the removed build and recreated its copies index. After slot reuse the old build could credit the replacement. Please check an immutable upload ID in the authoritative update and only return and count that exact live snapshot. A failed ArchiveNewest write followed by a retry after 30 s also left two uploads and one Newest row. Make retries idempotent and invalidate the local browse cache.
- **Refresh after upload/remove.** At simulated 100 and 490 ms latency the mutation worked but the automatic reload showed “Please wait a moment” and an empty panel. At 510 ms it worked. Please return updated rows directly or wait for the 0.5 s gate.
- Across two simulated servers and a restart, all 24 paint channels, counts, rankings and Monday reset passed. Unowned SalvagePlate #6 alone was gray by the ghost check. Save failed until that part was removed. Exact build, other uploads and no uploads gave the three expected actions. These tests used no live stores.

### Studio assets

- Team Create version 26 uses the checked b629de3 build. All 63 synced scripts match the local copy. No publish or API setting changes.
- `ReplicatedStorage.Headset` is ready. Clone it, pivot it to Head.CFrame, weld Head to Root with no offset and remove the clone on leaving the seat or losing the character. Its 38 visual parts are welded, massless and noncolliding. Tested on a seated R15 pilot in Seat04. Hair can overlap the top edge. Please connect it in Spectators.
- All 20 Salvage models are in `ReplicatedStorage.PartModels`. They keep the exact Junk root sizes and four weapon sockets with 453 welded visuals. All 40 models passed the Studio palette test including reset, all three channels and unchanged hardware. Street is next.

### Match and test results on 06b95ba

- Four local Studio clients launched. On one I supplied sideways movement for 917 physics steps during the anchored ride. The three sampled at 1.5 s faced platform forward, with camera and mech horizontal dots of 1. This run did not reproduce the occasional rotation seen on 3a13447. On 3a13447 I saw a 13° drift even with no movement. At unanchor the server's `root.Face.CFrame` still faced the airlock. Docks.handOver ran 0.11 s later. Please set that target to the destination root rotation before restoring Anchored in ArenaLaunch. That worked in a separate run.
- One eliminated pilot spectated from Seat04. A peer saw the seated body. The name, both arrows, Q/E bindings, camera subject and outlines were correct. I sent Watch ±1, then destroyed the target. The view switched to a survivor. Watch 0 restored self view, hid the controls and returned the pilot to the floor. Reseating, End, Break and leaving again passed. These used the remote behind the buttons.
- Two players in Practice01. Outlines, guns and rams toggled at entry and exit. A shot from −237 stopped at −365 and spared the corridor target. A muzzle at −381 with the root at −363 could not fire. Exiting restored all eight skins, partial HP, Power and speed in 68 ms. Losing the CPU left 38.46% Power. Destroying a leg finished it. Pilot respawned with a full mech in 5.32 s. No drops, Scrap, XP or score. Both peer paint checks passed, including 78 pieces over eight skins in the four-player run.
- On 18 aim targets the free ±45°, +90° and ±135° limits fired and one degree past each limit was blocked. The −89° and −90° right shoulder tests rested and didn't fire into the arm. That felt fair. A blocked reticle would help explain it. All ten permitted shots matched the remote muzzle to 0.001 studs on receipt, next render and after settling.
- All 32 mechs inside 1,500 studs, including 31 moving 40-part bots and 16 shooters. In ten seconds I saw 64 tracers and 59.98 FPS (previously 44.6), server 60.05 Hz. Mean server/client physics took 6.80/8.14 ms, p95 7.29/8.55 ms. No frame exceeded 33.4 ms. A leg at 1,306 studs showed 91 poses with a longest gap of 122 ms. Some stepping is possible at that distance.

### Mobile and progression

- In landscape Studio emulation on iPhone 17 Pro and iPad 10, Fire, Boost, Repair and Jump were separate. Boost reached 32.26 with just the rear thruster and Leave mech worked on both. I scrolled to Faded Pink and back on phone. Paint every part saved 16-0-0 on all eight parts.
- **Please check the practice camera.** Staging the mech at `Practice01.Zone.CFrame * CFrame.new(0,-105,285)` facing in put the camera in the back wall on both devices. The view went black until the mech advanced. Try keeping the camera inside the wall.
- **Please hide the match HUD while building.** On b629de3 at 750×381, the six-line Break panel covers the top half of the mech. I used PlayerData.earn for 100 Scrap and 200 XP and staged End locally. The HUD named two Bald Tires, Break showed level 2 with 0/250 and Rivet Gun next, and the builder listed two tires.
- The earlier two-client match credited 150 Scrap and 296 XP to the winner and 6 Scrap and 12 XP to the loser. Gold gears collected at 42 studs and dropped on death with collision and queries off. On 2a989bb I also simulated JSON save/reload in memory. The level 2 grant stayed at two, all eight paints survived five joins, and 93 battles and reloads reached level 25 with 9,300 Scrap, 18,600 XP and 48 copies across 20 kinds. The previous persistent restart test covered builds only. Currency, unlocks and paint still need a real DataStore restart test. Studio API access remains off.
