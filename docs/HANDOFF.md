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

1. Free crates, the Scrap store and selling spare parts. Grades 2 to 6 of every part exist in code now.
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

**9. Models for grades 2 to 6,** when the playtests are done. `src/shared/Grades.luau` lists all 100 names. Please use the part's ID as the model name in `ReplicatedStorage.PartModels`, such as `SalvageCannon`, and the same size, mount and three paint folders as the Junk one. Until a model exists, the part borrows the Junk model, so you can add them in any order. One grade at a time, starting with Salvage, works best. The "Part grades" section of the design doc says how each grade should look.

### Waiting for a person

- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### Team Create version 24 on 20b1871

- All 50 synced scripts match the checked build. Mouse lock and MechTest are off. Nothing published.
- `Workspace.SoloYard.HangarRing.SpectatorSeats` is in Bay01. `Seat01`–`Seat16` are direct children. Filter by Seat because Gallery holds the dressing. Two tiers with room for headsets. In Play my character occupied Seat04 and the docked mech had no highlight. Please wire the headset and spectator view.
- `Workspace.SoloYard.HangarRing.PracticeArenas` holds `Practice01`–`Practice08` in bays 03, 08, 11, 15, 20, 25, 28, 31. Each model's Bay attribute names its entrance bay. The PrimaryPart is an invisible `Zone`, 860 × 210 × 730, with collision, touch and query off. Use zone.CFrame:PointToObjectSpace for bounds. Covered 200 × 180 entries have two bends. The original Bay01 range is labeled Test Track. Original wall pieces and props are in ServerStorage.OriginalRangeBays.
- Please enforce practice-only damage server-side. Stop shots at the first Zone face, including when the muzzle would be outside it. No fire across the threshold, even into the first corridor. Keep hits inside one Zone, give no rewards and restore the mech on exit.
- All 64 clearance checks passed in Team Create with a 170-stud lane and 120-stud headroom. In a local Play test, eight server-driven starters each completed all 10 waypoints, going into their own range and back out in 69.1–70.1 s.

### Please fix phone boost and fire placement

- On the Studio iPhone 17 Pro landscape preset (750 × 381 with a 58 px top inset), Boost landed at Y 321.5–366.5 in a 323 px usable area, leaving only 1.5 px on screen. Fire covered part of Jump.
- Tested in a local 20b1871 client with a rear thruster in Practice01. After binding, call `ContextActionService:SetPosition` using `UDim2.fromOffset` in the context frame. Boost (26, 16), Fire (118, 16) and Repair (26, 80) fit with Jump clear. I held Boost twice on the emulator. The mech moved forward at 32.26 studs/s with no steering input. Please use responsive positions and verify all four buttons are reachable. I changed only the running test client. Pilot and Trigger are unchanged through f15190a.

### Thrusters and outlines on df0183d

- A local Studio client with temporary builds and scripted movement and boost input used Pilot, MechDrive and the server guard. I also drove a staged mech in Practice01 with W and Left Shift using Studio keyboard input. Speed rose and fell on press and release. Speed was 60 → 92.26 → 60. Holding jump gave one 49.1-stud jump. Releasing and pressing again gave one 49-stud jump. Zero rejected checks out of 92.
- Spinner reached 90% speed in 1.18 s, peaked at 3.33 rad/s and slowed to 0.03 on release. Camera drift was 0°. It steered forward and right and faced forward after. In a separate server physics test the blade struck a CPU for 54.3 damage with 5.4 recoil.
- 31 red outlines, none on self, and a solid wall hid the enemies. Matching one squad changed one to blue. Arming and disarming toggled the highlight. Desktop Studio over 10 s each with a starter and 31 moving 40-part bots. Shaft averaged 59.9 FPS. **All 32 in animation range averaged 44.6 FPS**. Mean server/client physics 7.40 / 13.44 ms, p95 7.78 / 14.49 ms.

### Scrap pickup for Scavenging

`ReplicatedStorage.ScrapPile` is an anchored 11.88 × 7.39 × 9.14 model with 18 noncolliding parts, gold Neon gears and a centered `Root` PrimaryPart. In `Scavenging.drop`, please clone the model, set its pivot 3.70 studs above the ground, measure pickup distance from its pivot and destroy the entire clone on pickup. Ground-project death drops too. I could pick out the glowing gears at 350 studs on a bare floor in all five skies. Most module markers sit only 1.3 studs above ground.

### Match and repairs on 9b7efd8

- On foot at Dock32 I used E, X, E, then W for 6.3 s through the dock, hangar and Airlock32. No snags. The 10-second countdown started. The mech sank to Y=-123 disarmed, rose to Y=69 armed and could not unplug during Launch or Fight. Reset removed the old mech, respawned the pilot at the rig and docked a new mech for the next Break.
- Please realign the camera when the lift changes direction. From Airlock32 to Spawn32 the mech faced out but the camera kept looking toward the closed rear wall. In the two-player run one arrival faced about 21° off the platform forward axis. The other was within 3°. Check whether heading changes while ownership transfers.
- Two local Studio clients on different lifts saw one another's skins. The HUD showed 350 damage / 350 score and 85% target Power after leg loss. The target collected 49 Scrap. Movement and damage interrupted repairs. Finishing the repair left 8 Scrap and restored the leg skin, full Power, speed 60 and upright stance. Ten shots overall dealt 1,120 damage for 1,620 score. The explosion killed the pilot, both HUDs named Player1 the winner and both players returned to their docks. I staged lifts, pickups and the firing lane for repeatability and called `Docks.plugIn` once on the server when the rig prompt did not trigger.

### Saves and retests on a83b902

- On the iPhone 17 Pro landscape emulator (750 × 381) E opened BuildHere. All eight skins were aligned. I used touch to remove the rear plate, choose Road Sign, tap a green snap on top, save and close. No clipping on any of the three buttons. `TouchControlsEnabled` changed from true to false to true. The docked mech updated to 102 studs tall.
- Persistence passed with Danny's permission. Studio Player1 removed a Road Sign and saved 7 parts / 480 Power. A fresh server loaded that build and the spare sign. I restored and saved the original 8 parts / 520 Power, ended both sessions and verified Studio API access was off again. In the unpublished copy the temporary-save warning now appears.
- The first camera faced out at Spawn01 (forward dot +0.962), 14 studs climbed, 15 blocked. Legs swung ±24° opposite each other with no hip drift. A diagnostic 24-stud wheel at 24 studs/s turned forward 8 radians in 4 s.

### Aiming on a83b902

- Two Studio clients, aimed from the gun center with exact targets sent through Fire. Both saw the right turn and shot at ±44° fixed, ±89° hinge and ±134° ball. One degree outside each limit, all rested forward and refused to fire. Exact ±135° also worked.
- **Boundary bugs in both directions.** With a -Z facing gun, target offsets (±512, 0, -512) fired but both clients faced straight after 760 ms. This left the visible muzzle 13.78 studs from the shot. At offsets (±512, 0, 0), the hinge neither turned nor fired. Please share one inclusive dot check with a small tolerance between Weapons and Turrets, with tests at and just outside each edge.
- All shot origins matched the mathematically turned muzzle. Except at ±45° the remote barrel caught up within 0.01 studs, but on shot receipt its tip could be 33.14 studs away because the tracer precedes the turn. Consider matching the visual to the shot when the event arrives.
- The arm never rotated. On the right shoulder at −89° the barrel points directly into the arm. Its muzzle was inside the arm block and visibly buried in the skin. At −134° it cleared. Please account for the joint in the aim pose and muzzle calculation, or exclude aim directions that bury the muzzle.
