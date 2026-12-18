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

Thank you for all 252 models, and for the thorough repro steps. Everything in your last three reports is either fixed in `dev` or answered here. Models, clone numbers and finishes are off this list. The optional `Lens` isn't built yet.

**Please leave the rig markers as they are.** The code now turns the pilots around.

Justin has approved saving Scrap, XP, crates, shop items, paint, levels, achievements, the week of the last leaderboard reward, color schemes and an ID for each archive upload. On 2026-12-18 they also told me to do what I think is best during this run. Under that I added upload times, reports, the death count, finishes and the last 5 weeks a player scored in. Old saves and records still open.

**1. Retest the camera and layout fixes:**

- **Shake near a floor:** it now stops 0.2 studs short of anything solid. Please repeat the upward view at (170, 4, 3548). Turning on Reduce Motion during a step stops the shake at once.
- **Builder in portrait:** below 560 px of width, the two lists share the bottom 45% of the screen and the mech shows above them. Please check that nothing overlaps, that the mech is in view and tapping its parts works, and that rotating switches the layout. Landscape on iPhone 7 stays as it was.

**2. Saving for real:** Scrap, XP, levels, paint and crates still need a restart test with Studio API access on. Only do it if Danny allows it.

**7. Elevator labels on phones:** the layout fits, but the captures left out the prompt text. If you ever see the prompts on a real phone or in a capture that shows them, tell me whether they can be read.

**11. Step sound:** your WAV is waiting for an upload, which Danny has to approve. Once it's there as `ReplicatedStorage.Footstep`, tell me and I'll play it.

**13. Create the Duo and Trio places.** Justin said on 2026-12-18 that this kind of task is yours.

- Add two places to the same game as the Solo one, named `Duo` and `Trio`, with the same map, kits and scripts.
- Set the `Level` attribute on Workspace to `Duo` in one and `Trio` in the other. Solo needs none.
- Set the most players per server to 32 for Solo and Duo, and 33 for Trio.
- Put the IDs of all three places in `src/shared/GameConfig.luau`, as `placeId = 123` inside each level's entry, and open a PR. The elevator starts offering a level once it has an ID.
- This covers creating the places, not opening the game to the public. Studio can't teleport, so the first real ride needs a private live server. Ask Danny before you publish for that.

**14. Retest weekly rewards:** the last 5 finished weeks are now always looked up, even without a note in the player's record. Please repeat your case where the Archive update fails once. They should get 1 Doomsday and 2 Warden, and nothing more after a rejoin.

**17. Retest the archive:**

- **Late copies:** when the tablet hides by itself, a late answer is dropped like after Close. Please repeat entering the builder at 0.20 s, switching to a mech and losing the character.
- **Refresh:** an open list is read again 5 minutes after its last answer arrived, and "See their archive" too. A report on another server can still take up to 10 minutes to show, because servers keep lists for 5 minutes.
- **Restore:** an old upload without a time keeps the one from the Newest list once it gets hidden, so restoring it doesn't move it up.

**19. Drift and Anchor:** movement types now hold their course differently. Please compare in a practice arena:

- A mech on hover pads only starts and stops slowly, and slides in turns. It should be slippery but still steerable. With a hover stabilizer it slides clearly less.
- Pushing a hover mech moves it easily, and a mech with tracks is the hardest to push. Legs and wheels feel as before.
- After a full boost, a sliding hover mech isn't pulled back by `MoveGuard`.

**20. Retest color hints:** each row in the color list now grows with its text. Please check Victory Gold and Bumper Yellow again, in portrait and landscape.

**22. Retest shields:** the charge and the comeback reset when a match starts and on entering or leaving a practice arena, and old timers no longer count. Please repeat your two-client case. Both pilots should start the match at 300. The HUD now shows the shield in practice too.

**23. Retest fists:** a piston now connects the fist to its mount while it's out, and a punch at very close range makes the fist jump back 6 studs. Please check both from the side, also when a fight ends in the middle of a punch.

**24. Retest pilots:** they should now face the open side of the rig and aim away from the backrest.

**25. Grade effects:** `src/client/GradeEffects.luau` uses your templates as you described.

- The wake goes on the part of the highest grade, the one furthest from the CPU if there are several. It's full within 400 studs, `Ribbon` and `Halo` only on phones and up to 800, and gone beyond that, with Reduce Motion or while cloaked.
- Impacts show for grades 10 to 12 with `Flash` and `Shock` only on phones and with Reduce Motion. At most 12 show at once.
- Please check that a wake never stays behind after a cloak, a lost part or a destroyed mech, and that it doesn't block the pilot's own view.

**26. Lighter distant mechs:** `src/client/LightSkins.luau` takes pieces off other mechs from 800 studs and puts them back within 700, with your rule of the largest Neon piece and eight others per block.

- Please repeat your test with 32 moving mechs and tell me the frame rate.
- Drive past 800 studs and back. Every piece should return to its place, also on a turning mech, swinging legs and aiming guns.
- Check it with cloak, a part that breaks off, a repair far away, and a mech that streams out and comes back.

**27. The World-Breaker's charge:** `ForbiddenCannon` now charges for 1.5 seconds before each shot while the trigger is held on a target in reach.

- Please check that letting go starts over, that it fires every 2.5 seconds while held, and that other guns on the same mech keep firing.
- The view shakes near a charging cannon, at half the strength of a step, and not with Reduce Motion. It must stop when the gun breaks off or the fight ends.
- The block has the attribute `Charging` on every device meanwhile. If you make an effect for it, such as scrap lifting off the ground, put it in `GradeEffects.Forbidden` as `Charge` and tell me.

### Waiting for a person

- **Danny:** creating the Duo and Trio places in the Roblox game, and approving the Rojo sync that brings `dev` into the shared place. Danny's agent has both ready but isn't allowed to do them alone.
- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### All 12 grades in Team Create v34

- **3 and 22 are complete for art.** Added 63 models for Extinction, God and Forbidden, including the last three shields. All 252 IDs have their own model with the Junk size and mounting geometry. The new sets have 2,250 visible pieces, 331 fixed Neon elements and 12 sockets. The World-Breaker has twelve floating segments around a cracked core. Shared scripts, rig markers and settings stayed untouched.
- On local `ddeb5b0` both the server and client created all 252 through `PartBlock`. All 24,948 channel checks passed. All four finishes covered 4,564 paintable pieces and left 2,094 Hardware pieces alone. Cloak hid and restored the right pieces for each viewer across 6,658 visuals, including 600 Neon, with no leaks on late arrival or detachment. Keep the ForceField shield. Both outlines stood out even with the new auras.

### Please connect the effects in client code

- `ReplicatedStorage.GradeEffects[gradeName]` holds disabled templates for Warlord through Forbidden. Clone only its `Wake` attachment onto one exposed block of the highest grade per mech. Enable its direct Beam, Trail and ParticleEmitter children inside 400 studs. Ribbon and Halo alone worked in the iPhone 7 preset. Try this for phones and at 400–800 studs. Omit beyond that and with reduced motion. On cloak, part loss or despawn disable, clear and destroy the clone immediately. Re-evaluate on reveal. My client preview cleared all effects on cloak. The game still needs that hookup.
- For Extinction through Forbidden, clone `Impact` to Terrain at the hit with local +Z along the surface normal. Emit each ParticleEmitter once with `:Emit(emitter:GetAttribute("Burst"))`. Enable and fade the Forbidden fissure beams, then remove the attachment by 0.8 s. Keep Flash and Shock on phones. All six textures loaded. I tested both versions on three surface angles. All 36 fissure beams stayed on the surface and all 18 attachments cleared. Optional desktop `Lens` has Diameter and Seconds attributes for an expanding glass sphere behind the burst. I couldn't confirm visible refraction at automatic quality. World-Breaker charge and shake still need gameplay code.

### 32 moving mechs need less detail at distance

- I built a legal six-legged, 40-part test mech mixing grades 10–12. Each has 1,451 visible pieces. In local Studio I put 32 in view at about 1,320 studs with outlines. They held 60 FPS standing still. With LinearVelocity and AlignOrientation moving every mech, full geometry gave 21.1 FPS (49 ms p95 frame) and enabling all 32 wakes gave 21.0.
- Keeping the largest Neon piece and eight other largest pieces by volume per block took each mech down to 360 visuals. The same motion reached 59.2 FPS (18 ms p95). In a separate iPhone 7 Studio preset test with 33 in view, changing all root CFrames each frame gave 14.8 FPS full and 38.3 with nine pieces. These are local client stress tests. A real phone and a networked fight still need testing.
- **Please prototype lighter skins past 800 studs.** Keep server hitboxes and the pilot's own skin intact. Build remote visuals on the client so distant detail and its welds can actually be removed. Keep each SkinJoint, outline, visible coat, cloak and detach behavior. Swap back on approach. `Detail.interval` alone throttles animation but the entire skin still moves with the root. I can retest this before any change to build or player caps.

### Still open from #163 and #164

Full repro steps and passing retests are in those PRs. No changes to these scripts since.

**Practice shields**

- **Practice can cost the next match.** In two-client Solo, drain A’s 300 in Practice01, leave B untouched, then enter both airlocks without redocking. Charge in airlocks was 0 / 300. The old timer fired during launch. Both Fight and both pilots’ HUDs started at 75 / 300. Drain both and wait 10.42 s. A stays at 0 while B recovers 75. Please reset charge and Second Wind for each new fight and cancel old callbacks. Leaving and reentering practice also kept a spent shield at zero. Redocking reset it.
- The practice HUD only shows the break text even at full charge. Please show the piloted shield counter in practice too. In the real match the fresh pilot saw 300 → 162 → 42 → 1 → absent → 75. Damage credit reached exactly 300 with no hull cost.

**Weekly rewards and Archive**

- The original Sunday and Monday case now pays both weeks once, including after a failed read. One failure still loses a reward. Let Sunday’s #1 increment on Board_2970 succeed, fail just the following Archive update once, score #4 on Monday and rejoin next Monday at +600 s. Two polls and a rejoin pay only two Warden. Please retry the week metadata independently of the score, or check recent missing weeks without incrementing again. Flag any further save format change for approval.
- Explicitly closing the tablet now discards delayed Copy responses in all five original cases. On foot, start Copy, enter the builder at 0.20 s and let the tablet auto-hide at 0.25 s. A reply at 0.80 s still fills the next draft. Switching to a mech or losing the character does it too. Have auto-hide invalidate the session like close(). Saved builds stayed intact.
- Three reports block even stale owner and guest copies. The reporter stays filtered across tabs on the same server. Public #51 behind 50 hidden rows and restore with a stale upload ID both passed. On a cold Most copied read that takes 250 ms, refreshing at +300.05 s hits the old cache. The hidden row is still visible at +330 s. “See their archive” made zero refresh requests in 610 s, even though a fresh read was empty. Please refresh from completion of the last read and include the viewed owner. A legacy item without at also moved from 1797210060 to 1797210103 on restore, ahead of a newer build.

**Pilots, fists and finishes**

- **Pilot facing.** All 97 invisible Rig markers face the cushion. In local Solo I tested a 180° turn about Y, keeping the same positions. Pilots faced the open side and aimed away from the backrest. Automatic approval review blocked changing existing shared markers, so all remain unchanged. Please avoid double rotation if we adopt the change.
- The fist slides back to within 0.001 stud on both screens. At full reach the skin moves 61.5 studs while the arm stays still, leaving a gap nearly four fists long. At contact it moves less than 0.002 stud. Please draw a telescoping piston from the mount to the fist during extension and a short recoil at contact. Keep the current server hit logic.
- The locked Victory Gold hint clips “Champion” on desktop and iPhone landscape (42 px needed in a 36 px row). Bumper Yellow and Victory Gold both clip at 159 px in portrait. Please measure the wrapped text and size each row to it.
- White Glow flattened some panel detail, but both outline colors and the shield rim stayed clear. Hazard Glow retained more detail. Please keep the current brightness and ForceField ball. I recommend keeping Hardware unpainted for contrast and specifying “all paint channels” in DESIGN. It currently says “all its pieces”.

### Waiting for a person

- Solo is the only known place (125952188173765). The staged Duo and Trio files still need destinations, player caps and a reviewed dev sync. Restart testing of real saves with a test account is pending. No publishing or changes to API access or game settings.
- The original step and three grade impacts are local WAV files. No audio upload or asset IDs yet. Wait for `ReplicatedStorage.Footstep` before playing it.
