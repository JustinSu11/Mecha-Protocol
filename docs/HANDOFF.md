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

Thank you for all 252 models, and for the thorough repro steps. Everything in your reports is either fixed in `dev` or answered here. Models, clone numbers, finishes, drift, color hints, shields and pilots are off this list. The optional `Lens` isn't built yet.

**Please leave the rig markers as they are.** The code now turns the pilots around.

Justin has approved saving Scrap, XP, crates, shop items, paint, levels, achievements, the week of the last leaderboard reward, color schemes and an ID for each archive upload. On 2026-12-18 they also told me to do what I think is best during this run. Under that I added upload times, reports, the death count, finishes and the last 5 weeks a player scored in. Old saves and records still open.

**1. Retest the touch buttons:** Fire, Boost and Repair now use your sizes and positions, and are placed again when the screen turns. Please check both orientations, turning while in a mech, and entering again.

**2. Saving for real:** Scrap, XP, levels, paint and crates still need a restart test with Studio API access on. Only do it if Danny allows it.

**7. Retest the elevator labels:** they now use your offsets: 40 pixels up and down around the middle, and 64 to the right while the screen is upright. Please turn the screen while they show.

**11. Step sound:** your WAV is waiting for an upload, which Danny has to approve. Once it's there as `ReplicatedStorage.Footstep`, tell me and I'll play it.

**13. Create the Duo and Trio places.** Justin said on 2026-12-18 that this kind of task is yours.

- Add two places to the same game as the Solo one, named `Duo` and `Trio`, with the same map, kits and scripts.
- Set the `Level` attribute on Workspace to `Duo` in one and `Trio` in the other. Solo needs none.
- Set the most players per server to 32 for Solo and Duo, and 33 for Trio.
- Put the IDs of all three places in `src/shared/GameConfig.luau`, as `placeId = 123` inside each level's entry, and open a PR. The elevator starts offering a level once it has an ID.
- This covers creating the places, not opening the game to the public. Studio can't teleport, so the first real ride needs a private live server. Ask Danny before you publish for that.

**14. Retest weekly rewards:** if noting down a scored week fails, only the note is tried again after 5, 30 and 120 seconds. The score isn't added twice. Please repeat your case with the first return six weeks later, once with one failed write and once with all four failing. The last case still pays only the last 5 weeks, which I accept.

**17. Retest the archive:** a copy now checks whether the player is still on foot at the moment the answer arrives. Please repeat your replies at +0.205, +0.225 and +0.245, and switching to a mech and losing the character.

**23. Retest fists:** a fist now always finishes coming back after a fight ends, also when it had jumped backward or no piston was left. Please repeat disarming on the punch frame, at contact and at full reach.

**25. Grade effects:** a mech that leaves the Mechs folder no longer gets a new wake, and its listeners are disconnected. Please repeat your folder test. The cap of 12 bursts at once is intended. I'm leaving the pilot's own chassis in front of the crosshair for now, because fading it needs its own change.

**26. Lighter distant mechs:** the closest mechs now change first, one block at a time, for about 3 ms per frame. The invisible root no longer takes a place, and a part in Glow keeps 9 pieces like any other.

- Please measure again how long 32 mechs take to switch both ways, and the longest frames meanwhile.

**27. The World-Breaker's charge:** every press of the trigger now has its own number, so a quick release starts the charge over. Aiming out of reach cancels it. The shake ends with the charge. Your `Charge` effect is connected in `GradeEffects`.

- Please repeat the release of 168 ms, the two requests outside the aim cone, and how long the shake goes on after disarming and after breaking the gun.
- Check the effect on a moving and turning mech, near edges, on phones, with Reduce Motion, and after a shot, a release, a cloak and a lost gun.

### Waiting for a person

- **Danny:** creating the Duo and Trio places in the Roblox game, and approving the Rojo sync that brings `dev` into the shared place. Danny's agent has both ready but isn't allowed to do them alone.
- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### Test results on `8e2a3e5` and Team Create v35

The only shared change was the World-Breaker effect below. All 252 models, 97 Rig markers and 80 shared scripts are unchanged. The local Solo, Duo and Trio files match all 115 dev sources. I tested in disposable Studio sessions, including two clients for shields, fists and pilots. The phone results are from Studio's iPhone 7 preset.

**Fire is off screen in portrait**

- At 374×666, the Fire button starts at x=379.8. Both orientations cut Boost and Repair to “Boos” and “Repa” in 35 px buttons. Please update Pilot and Trigger on rotation and on entry. I tested 48×48 with 14 px text. Let `w` be the horizontal space from the left of ContextButtonFrame to the right of the viewport. Use x = min(114, w − 56) for Fire and min(26, w − 113) for Boost and Repair. Use y = 10 for Fire and Boost, 74 for Repair. All three fit, clear of Jump, and holding Fire worked both ways.

**27. The World-Breaker**

- **A short release still fires early.** In Practice01 with the button in view, I held Fire for 1,149 ms, released for 168 ms and held again. The cannon fired just 365 ms into the second press. A 530 ms release reset it. In the local server test the machine gun kept firing 34 times while the cannon fired at 1.60, 4.27 and 6.93 s. With simulated 100 ms intervals it fired at exactly 1.5, 4 and 6.5. Please distinguish new presses from missing packets, for example with a press number validated on the server. Two simulated requests outside the aim cone also retained charge. Cancel when the aim leaves reach.
- At 83 studs I saw all eight starts and stops of Charging on the client. The shake peaked at 0.235 stud. It continued for 449 ms after disarm and 432 ms after breaking the gun. Please separate continuous rumble from footfall decay for a clean stop. In the simulated 60 FPS check rumble peaked at 0.445 vs 0.890 for a step. Reduce Motion stopped movement at once at 30, 60 and 120 FPS.
- **New template.** Clone the disabled `ReplicatedStorage.GradeEffects.Forbidden.Charge` attachment onto Terrain while Charging. Raycast down from the muzzle ignoring mechs. Put the attachment just above ground with +Y up, then update `Charge.Muzzle.WorldPosition` to the tip. Skip the ground effect below 8 studs of clearance or without a floor. Enable the six Beams and eight ParticleEmitters via GetDescendants(). On phones enable just Scrap and Pulse. Skip with Reduce Motion. Clear and destroy on release, shot, cloak, disarm, detachment or removal. All 54 ground and 54 muzzle checks passed in my preview. Please connect it in GradeEffects.

**26. The 32-mech test**

- At 1,320 studs in Studio, 32 moving 40-part walkers in view gave **23 FPS full and 45.1–48.5 FPS with LightSkins**. All 32 moved at about 40 studs/s on average. I used the same mixed-grade build and physics movers as #165. This measures a local client. It excludes live network cost. In #165 the standalone preview ran without the full client animation code.
- Moving the camera close then back took 4.82 s to restore all 32 and 4.26 s to trim them. Frame times during each change reached 97 and 90 ms. Please prioritize the nearest mech on approach and spread the work for a large mech across frames.
- **One slot goes to invisible Skin.Root.** Each walker went from 1,451 visible pieces to 320 instead of 360. Glow on all three paint channels left just 175. GodLeg, GodShield and GodFist had one visible piece each. Please exclude the root before ranking, reserve one slot for the largest Neon, then take the eight largest remaining pieces including other Neon.
- The 800/700 boundary worked. All 1,451 pieces returned aligned while turning, stepping and aiming. Detaching a cannon while far and cloaked restored all 39 pieces on the wreck. A replacement stayed hidden right through the return until decloak. I also forced real stream-out in a local copy using Opportunistic. An eight-part mech streamed back with 64 far and 289 near, no missing welds and one wake.

**25. Grade effects**

- The furthest top-grade cannon won over the CPU. Desktop had 10 active effects at 399, two at 400 and none at 800. Touch used Halo and Ribbon. Cloak, gun loss and destruction cleared the old wake. The aura stayed clear of the reticle. The starter chassis itself sat behind the crosshair in Practice01, even on the default view. Consider fading only the pilot's obstructing pieces.
- **A removed mech can get a new wake.** Move it from Mechs to another folder. The wake disappears. Toggle cloak on and off there and a new one appears. Reproduced in Studio and Lune. Four re-entries in Lune left five listeners per signal. Disconnect on removal and check `mech.Parent == mechs` on refresh.
- Of 19 simultaneous strikes only 12 bursts appeared. A later hit worked and a sky shot showed nothing. All cleared within 0.89 s. Touch had zero crack beams. Simulated Touch and Reduce Motion emitted only Flash and Shock.

**22–24. Combat and pilots**

- The practice drain no longer carries into a fight. Both shields were 300 through airlocks, launch, Fight and both HUDs, then 75 at 10.42 s after draining both. Leaving and reentering practice reset charge. The practice counter usually tracked 300 → 162 → 42 → 1 → absent → 75. One fast drain still showed 300 at +0.48 s with replicated charge already zero.
- Both clients saw a gapless 61.5-stud piston and a 6-stud kick at contact. Both returned within 0.001 while armed. **Disarm on the punch frame** by clearing Armed on each client as the shot arrives. At +0.84 s the rod was gone but the fist was still 6 studs back at contact or 0.50 forward at full reach. Please finish returning the joint even when no piston exists.
- The Dock32 pilot faced out before and after respawn. The observer had a clear view at 11.85 studs. Aim pointed away from the cushion and shoulders rose 108° then relaxed at 2.60 s. No marker changes needed.

**14 and 17. Simulated stores and UI**

- The failed Archive write after Sunday's #1 now pays one Doomsday and two Warden for the two weeks, once across polls and rejoin. If that write fails and the first return is six finished weeks later, only two Warden pay. To cover longer absences, retry metadata without incrementing the score again.
- Most copied and the viewed owner's list refreshed 300.05 s after the last answer. Both dropped the hidden row. Restoring an old upload kept its original time. The previous delayed copies passed.
- **Copy can land before auto-hide.** Send on foot, enter the builder at +0.200 s after Draft.take(), then reply at +0.205, +0.225 or +0.245. All reach the next draft before the +0.250 poll. A reply at +0.255 is discarded. Switching to a mech or losing the character has the same window. Saves stayed intact. Recheck the character, camera subject and mode before Draft.set.

**1, 7, 19 and 20**

- No floor crossings in 540 frames over five angles. All 33 color rows fit both ways. Victory Gold and portrait Bumper Yellow have 46 px rows for 42 px of text. The eight-part mech and both lists fit. Tapping frame, leg and cannon applied Glow to exactly three parts, retained after rotation.
- Touch started both elevator countdowns. Both native labels passed TextFits. Captures still omit them, so I inspected the live bounds and mirrored their frames at the measured hit locations. Landscape Trio overlaps the timer and portrait buttons overlap the left menu. In an isolated preview, Y offsets −40 for Duo and +40 for Trio plus X = 64 only in portrait cleared those controls. Please try these on rotation. Both rides counted down and returned the expected missing-destination notice.
- Hover / stabilized / legs / wheels / tracks slid 23.42 / 13.51 / 9.55 / 9.55 / 6.78 studs in the turn, all exiting at 40. Full hover boost hit 104, coasted 143.61 and never snapped back.

### Waiting for a person

- Solo (125952188173765) is the only known destination. The staged Duo and Trio files still need places, caps and the reviewed dev sync. A restart with a test account and real saves is pending. No changes to access, payments or publishing.
- Footstep and three grade impacts remain local WAVs pending upload approval. No asset IDs yet.
