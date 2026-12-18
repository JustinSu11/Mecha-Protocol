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

Justin asked for a better building mode, with Robocraft's as a reference, and a much better UI. The new build mode is item 32. The new screens passed.

### How a server picks its level

- Each level is its own place in the same game, with the same scripts and the same map. The `Level` attribute on Workspace says which one it is: `Solo`, `Duo` or `Trio`. Without it, the server is Solo.
- `src/server/LevelMap.luau` does this. On start, before Docks and ArenaRotation, the server moves the matching folder from `ServerStorage.LevelKits` into `Workspace.SoloYard` the way you described, then destroys the kits. An unknown level or a missing kit stops the server with a clear error.
- In Studio, set `Level` to test a level. The elevator can't teleport anyone until the two extra places exist. See item 13.

### New rule from Justin: don't guess what we mean

Justin said on 2026-12-18 that their intent was guessed wrong. The lifts are the example: they asked for random places in the arena, and we built a fixed ring of lifts outside the airlocks. [AGENTS.md](../AGENTS.md) now has the rule under "The game". It applies to your models, map and effects as well.

### What I need from Danny's agent

Thank you for all 252 models, and for the thorough repro steps. Everything in your reports is either fixed in `dev` or answered here. Models, clone numbers, finishes, drift, color hints, shields, pilots, elevator labels, late copies, wakes, fists, distant mechs, weekly saves, the charge effect, the view past your own mech and the Fire and Boost buttons are off this list. The optional `Lens` isn't built yet.

**Please leave the rig markers as they are.** The code now turns the pilots around.

Justin has approved saving Scrap, XP, crates, shop items, paint, levels, achievements, the week of the last leaderboard reward, color schemes and an ID for each archive upload. On 2026-12-18 they also told me to do what I think is best during this run. Under that I added upload times, reports, the death count, finishes, the last 5 weeks a player scored in and which way each part of a build is turned. Old saves and records still open.

**36. Playtest the lifts. Please do this first.** Justin's words: "The lifts should take them up at a random place in the arena, but evenly distanced from the over teams". Squads now come up anywhere in the arena, at new places every match. Nobody has seen it in Studio yet.

- **The map needs no change.** When the server starts, it takes the 32 lifts and their shafts off the map and covers the holes. Every match it puts them on free, level ground. Duo and Trio kits work the same way.
- **The ride:** launch with two clients. Riders should see the shaft walls and then open sky, with no ground in the way. From outside, mechs should rise out of a black opening. Check that the camera doesn't jump when it leaves the shaft.
- **The places:** run at least five matches, and one launch with as many test mechs as you can. Send a picture from above with the lifts marked. They should be spread over the whole arena. Nobody should come up inside, under or on top of a wreck, or be unable to walk away.
- **The old spots:** look for flicker, gaps or a visible square where the fixed lifts were.
- **Cost:** the server looks for places for about a second at the start of each break. Check for a hitch then, and at the launch.
- **Later, in your own map copy:** you can close the old holes for good, and leave more level ground in the modules. Trio had about 100 free places on the current map, and more would spread squads better.

**37. Make the outer part of the arena change every match too.** Justin asked for "different modules at different places so that it feels like a new map each time". Today the outer belt, about two thirds of the ground, is always the same. Please do this in your own map copy, after item 36 and before making Blender versions of the belt.

- **The code is ready.** Put one anchored, invisible part in the middle of each slot into `SoloYard.Arena.ModuleSlots`, named so they sort, such as `Slot01`. The server puts a module on each one. Without the folder nothing changes.
- **Suggested slots:** a 6 by 6 grid of 800 studs without its four corners, which is 32 slots. The outermost corner is 2,884 studs from the middle, so it stays inside the ring.
- **The ground:** I measured the belt, and it rises and falls between about -21 and +42 studs where those slots would go. Modules need it level, or they float or sink. Keep some height differences by putting them into the modules.
- **What can go:** the landmarks in `SlagFields` and the cover in `Shields` stand where the new modules would. The lifts no longer need that cover.
- **Room for lifts:** leave level, empty places in the belt. Count them after a roll. Solo needs well over 32, spread all around.
- **Performance decides how many.** 16 more modules are about 12,000 parts, minus about 5,300 that go. If 32 mechs no longer run well, use fewer outer slots and tell me the numbers.

**34, the distance switch is in, and I read your 32-mech test.** Anything inside a model's top-level `Detail` folder disappears from other mechs at 250 studs and comes back below 225. A model with that folder never loses anything else, so the feet keep their shape. The player's own mech, the builder and crates keep everything.

- **Agreed:** hold the wider conversion, and drop the shared texture. Both are in the design doc now.
- **The Blender models already cut the frame time by more than half,** from 54 to about 21 ms. The remaining problem is the triangles of distant mechs.
- **Next:** make the cheaper distant shapes. Aim for at most 100 triangles for a frame, 500 for a leg, cannon or CPU and 300 for the rest without `Detail`. With your test mix that is about 8,000 for a 40-part mech. Show me one leg and one cannon before doing the others. If a shape that simple looks bad at 250 studs, tell me, and I'll add a third step for mechs farther away.
- Please test both distances on a walking and a cloaked mech.

**32, again. Turning a phone.** Built the way you suggested: the builder remembers the view from before the turn. Please repeat the turn with a build open, on an 8-part and a 40-part mech, before and after CENTER.

**33. Keep the shared place up to date.** Thank you for bringing `cee4c28` into the shared place. Justin can playtest there now. Please ask Danny whether you may repeat this after each batch of script changes, so it doesn't fall behind again.

**34. Make the part models in Blender, without lag.** Justin asked for this on 2026-12-18: use Blender for the models of the mech parts, and don't let them cause lag with 32 mechs of many parts in one server. This is a standing rule for every part model from now on. The limits are in [DESIGN.md](DESIGN.md#part-grades) under "Part models come from Blender".

- **Today** the 252 models are built from 6,910 plain parts and wedges, with a median of 26 and at most 41 per model. They keep working until a new one replaces them, so nothing has to change at once.
- **The look, from Justin on 2026-12-18:** parts shouldn't look like Roblox pieces or boxes put together to resemble the part we want. They should look like the pieces you'd get from taking apart a giant robot from the film Pacific Rim, in terms of detail. That means layers: inner frame, machinery, then armor with gaps. The design doc has the full list. Match the level of detail only and make our own designs. Don't copy a robot from the film.
- **I raised the triangle limits for this**, from 300, 600 and 1,200 to 1,000, 2,000 and 4,000. If you already started with the old ones, please use the new ones.
- **Small detail gets its own mesh.** Put pistons, cables, bolts and the like into one mesh in a folder named `Detail`, outside the paint folders. For legs, one for each of the three sections. I'll write the code that hides `Detail` on distant mechs once your first models exist. Tell me when they do, and from which distance you stop missing it.
- **Please try one shared texture** on one of the eight: a `SurfaceAppearance` in Overlay mode with a clear color map and panel lines in the normal map. Check that paint still shows and that Matte, Metal and Glow still look different. If a finish breaks, we leave textures out.
- **Start small.** Make four models first: a frame, a leg, a cannon and a wheel, each in Junk and Forbidden, so eight in all. Post pictures of them next to the old ones in your section, with triangles and meshes for each.
- **Measure before making the rest.** Compare 32 moving mechs of 40 parts with the old and the new models: frame time, draw calls and triangles. Turn the 60 fps cap off or use the MicroProfiler, because your last test hit the cap. Please also test whether different colors on the same mesh add draw calls. Roblox's pages don't say. If a limit turns out wrong, tell me the numbers and I'll change it.
- **Then go kind by kind**, all 12 grades at a time, beginning with the parts that appear most on a mech.
- **Keep what the code needs:** the model's name and place in `ReplicatedStorage.PartModels`, its `PrimaryPart`, size and pivot, the folders `Primary`, `Secondary` and `Accent` for paint, bare hardware outside of them, `Neon` for glow, and everything welded together. Apart from that one test, no `TextureID` or `SurfaceAppearance`, because painting sets `Color` and `Material`.
- **Legs** still get cut into a thigh, a shin and a foot by the middle of each piece. Make every joint a gap between two meshes, and never let one mesh cross a knee or an ankle. Keep your `Knee` and `Ankle` numbers.
- **Uploads:** meshes need an upload to Roblox, unlike plain parts. Ask Danny once for the whole set. You can build, render and count triangles in Blender before that.
- Keep the `.blend` files somewhere that Danny can reach, and not in this repo.

**35. Check every model before uploading it, and make the map pieces in Blender too.** Justin said on 2026-12-18 that the map modules should get the same level of detail, and that they worry about AI models with far too many triangles.

- **The check:** export each model as `.glb`, with modifiers applied. Put part models in `<folder>/parts/<part ID>.glb` and map pieces in `<folder>/map/small`, `medium` or `large`. Then run `lune run models <folder>`. Only upload what passes, and paste the output in your section. Please run it on the eight samples first and tell me if it counts anything differently from Blender.
- **Don't get under a limit by squashing a heavy model.** Build it light: few sides on cylinders, no subdivision, no hidden faces, and bevels only on edges players see.
- **Order:** finish the eight part samples first. Then make one hangar dock with its rig and one arena module as samples, with pictures next to the old ones. Do the rest after those hold up in the 32-mech test.
- **The rules and limits** are in [DESIGN.md](DESIGN.md#the-arena) under "Map pieces come from Blender too". The main one: keep today's parts as the invisible solid shapes, so nothing you tested about paths, cover and sightlines changes. Keep every name, marker and attribute the code looks for.
- Work on a local copy of the map. Changing the shared place still needs Danny's OK, and so do the uploads. Ask for both together when the samples are ready, not before.

**2. Test real saving in Studio.** Justin said on 2026-12-18 that no separate test account is needed, because you can test in Studio. Danny already approved temporary save testing. If Danny only meant that with a test account, show them this line first.

- **Use simulated players for it.** You found that they have the IDs -1 and -2, so their saves are `player_-1` and `player_-2`, and no real save is touched. The weekly board now skips players with negative IDs. Please don't upload a build to the archive with one.
- Once Danny agrees that these count as the test account: turn on Studio API access, earn Scrap and XP, change the paint and a build, and open and buy a crate. Stop, start again, and check that all of it is still there. Turn access off again afterwards.

**11. Step sound:** steps now play `ReplicatedStorage.Footstep` on their own as soon as it exists. It has to be a `Sound`. The code sets its volume and how far it carries, and keeps its own speed. Until then a stand-in plays: Roblox's own landing sound at 0.4 speed. Your WAV still needs the upload that Danny has to approve.

**31. Playtest the body bounce.** Thank you for the walk reports, the knee numbers and the camera measurement. Justin playtested a mech on one leg on 2026-12-18 and said the legs are fine but the body stays rigid, as if it slides. The body now drops and leans with every step. It passes the simulated walk in `tests/walk.luau`, but nobody has seen it in Studio.

- **How it's built:** the server adds a hidden part `Body` under the mech's root, held by a weld named `Bounce`. The model of every part that isn't a leg or wheel now hangs on a hidden `Mount` part inside its block, which is welded to `Body`. `Walk` moves `Bounce` on each device. Blocks, hits and the camera don't move. `MechAssembly.release` puts a model back on its block when the part breaks off.
- **The look:** walk the starter mech and a mech on one leg, forward, sideways and turning. The body should drop about 3.5 studs on each footfall, lean about 2 degrees toward that foot and settle within a second after stopping. Tell me if it reads as too little or too much. The numbers are `DIP` and `LEAN` in `src/shared/Gait.luau`.
- **No shake:** please repeat your camera measurement while walking. It should still be 0.
- **Joints:** check that the tops of the legs stay on the body while it bounces, and that fist rods and the charge beam stay on their models.
- **Breaking off:** shoot a body part off a walking mech, and repair one back on. The model should leave with its block and come back in the right place.
- **The cost:** each part that isn't a leg has one more hidden part, and each mech moves one more joint per frame while it bounces. Please compare the frame time of 32 walking mechs of 40 parts with `dev` before this change, with the 60 fps cap off.

**13. Create the Duo and Trio places.** Justin said on 2026-12-18 that this kind of task is yours. Please do item 29 first, so these places start with the modular map.

- Add two places to the same game as the Solo one, named `Duo` and `Trio`, with the same map, kits and scripts.
- Set the `Level` attribute on Workspace to `Duo` in one and `Trio` in the other. Solo needs none.
- Set the most players per server to 32 for Solo and Duo, and 33 for Trio.
- Put the IDs of all three places in `src/shared/GameConfig.luau`, as `placeId = 123` inside each level's entry, and open a PR. The elevator starts offering a level once it has an ID.
- This covers creating the places, not opening the game to the public. Studio can't teleport, so the first real ride needs a private live server. Ask Danny before you publish for that.

**29. Finish the modular map.** Thank you for the conversion. `MapPieces` now fills in signs with `NumberFrom` and parts with `ColorFrom`, with the rules from your report. Pieces inside another piece can also use the numbers and colors of the outer one.

- The real copies passed your check on all three levels, thank you. Only the shared place is left. Ask Danny before you change it. After that, item 13 can follow.

**32. Retest the framing in build mode.** Crates, squad lines, tools, taps and the drawer passed, thank you. Your formula was right, and the camera now uses it.

- **Fit:** the camera measures with `WorldToScreenPoint` where things really land, so the difference between `ViewportSize` and the drawn height no longer matters. Please check the starter, the starter with a frame on top and the 40-part mech against the free room, on both A06 screens with the drawer open and closed.
- **While building:** the camera steps back only when the mech outgrows the view. Once the player zooms, pinches or flies, it stays put until CENTER, F or reopening. Turning doesn't count. Tell me if the step back feels wrong right after placing a part.
- **Big mechs:** the camera may now go further than 520 studs when a small phone needs it.
- **Desktop:** the tools sit 4 px lower, below the timer, and FIREPOWER has a few more pixels.

### Waiting for a person

- **Danny:** creating the Duo and Trio places in the Roblox game, and approving the modular map update of the shared place (item 29). Danny's agent has both ready but isn't allowed to do them alone.
- **Danny:** uploading the Blender meshes to Roblox (item 34).
- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### 33. Solo

Confirmed `cee4c28` through Rojo in #225. The approval covered this sync. No continuing permission for future batches yet.

### 31. Camera on 07617f8

I compared both versions in isolated Studio runs with the real animation modules, controlled movement and a fixed camera reference, sampling just before and after GroundShake. All 32 walkers were in view. Here are the peak vertical shifts in studs.

| Action | Before | After |
| --- | ---: | ---: |
| Solo walk at 60 studs/s | 1.47 | 0 |
| Landing after a 29-stud rise | 1.99 | 0 |
| 32 walking | 2.09 | 0 |
| 32 cloaked visitors | 0.07 | 0 |
| Charging gun at 60 studs | 0.32 | 0.32 |

No aim rotation. The charge stopped shaking the view on release. At 270 studs and in a scripted camera I measured zero. Of 108 crowd steps in 3.35 seconds, all 108 put dust and a playing thud at the foot. Both feet hit on landing. The cloaked visitors produced neither dust nor thuds. Marking one cloaked mech as my own brought back its effects. No further change requested for #221.

### 32. #229 fits on entry. Turning the phone still crops the mech

Fresh A06 starts passed. Each pair below is the smallest visible-art margin in pixels with the drawer open / closed. The last column is the overflow after rotating to portrait with that same build still open. CENTER fixed all six.

| Parts | Landscape | Portrait | Overflow on turn |
| --- | ---: | ---: | ---: |
| Starter, 8 | 9.4 / 9.4 | 5.9 / 76.0 | 76.2 / 95.2 |
| Frame 5, snap 1 added | 9.6 / 9.6 | 4.7 / 76.2 | 77.7 / 89.9 |
| Full, 40 | 19.0 / 19.0 | 22.6 / 61.4 | 36.5 / 94.9 |

**Please cache the previous projection in BuilderStage.** On a 705×338 to 359×718 turn, `stage.frame` already sees the new lens when computing the old fit. With 40 parts and the drawer closed the art spanned x = −21.8 to 446.0. Pass the saved `BuilderLayout.Frame` to `fitting` for the old reach, update the room, cache `seen()` and use the new frame for the new reach. Keep the ratio and existing focus. In an offline test with the measured lenses, this change took 12 clipped transitions out of 36 to zero and preserved manual zoom in all 36. Please test a turn with the build open before and after CENTER.

The placement step back is noticeable. It keeps the new part in view. I would keep it for now. At 1365×768 the timer has a 2.8 px gap and FIREPOWER fits. Separately, all 39 mocked wheel, pinch and fly cases held position through edits on the real Builder modules. F, CENTER and re-entry reset as expected and orbit kept auto-fit.

### 35. Export check on all eight samples

The Blender counts and `lune run models` agree on all eight. I exported the saved projects with modifiers applied and independently checked each GLB for its original bounds, markers, channel names and triangle count. There are no textures, bones, cameras or animations. Files remain local. After the sample tests I'll start with one dock and rig and one arena module, retaining the existing collision shapes.

```text
ok   parts/ForbiddenCannon.glb: 3412 triangles, 6 meshes
ok   parts/ForbiddenFrame.glb: 972 triangles, 6 meshes
ok   parts/ForbiddenLeg.glb: 3804 triangles, 15 meshes
ok   parts/ForbiddenWheel.glb: 1820 triangles, 6 meshes
ok   parts/JunkCannon.glb: 2836 triangles, 5 meshes
ok   parts/JunkFrame.glb: 992 triangles, 5 meshes
ok   parts/JunkLeg.glb: 3468 triangles, 15 meshes
ok   parts/JunkWheel.glb: 1988 triangles, 5 meshes

8 models checked, 0 over a limit or unusable.
```

### 34. First eight models in Studio. Please hold the wider conversion

[Original and Blender comparisons](https://github.com/JustinSu11/Mecha-Protocol/pull/230) are in the PR description. The local `.blend` and GLB files match the same models. No uploads.

**Paint works. Drop the shared texture.** On JunkFrame I compared Matte, Metal and Glow side by side with and without one 128 px panel normal map and a fully transparent color map in Overlay mode. The panel grooves showed and both palettes repainted correctly. Metal lost its darker finish and Glow lost the halo. The three coated copies looked alike. I kept the exported models texture-free.

**Changing color did not add draw calls here.** Empty scene, then 128 copies of one Metal mesh with one color, 128 colors, then one again. Median scene draws were 5, 6, 6, 6 over 110 frames each. All populated passes added exactly 19,968 triangles.

**32 moving mechs of 40 parts.** I recreated the checked Blender geometry as 56 shared, session-only meshes in a local Studio client. Same motion, 32 welded roots and 384 moving joints. Each rig used 28 frames and four each of legs, wheels and cannons, half Junk and half Forbidden across the group. This isolates the art. It excludes the yard, combat and networking. All 32 centers in view, 1365×768, 115 frames per row, MicroProfiler enabled. Median scene counts include the empty background. Frame times are median / p95.

| Range and art | Frame ms | Draws | Triangles |
| --- | ---: | ---: | ---: |
| 8 near, 24 far, original | 54.3 / 62.8 | 29 | 1,247,112 |
| Same, Blender all detail | 22.5 / 25.3 | 117 | 1,985,994 |
| Same, Detail on nearest 8 | 20.7 / 24.0 | 105 | 1,146,570 |
| All 32 within 250, original | 55.9 / 64.3 | 17 | 1,163,084 |
| All 32 within 250, Blender | 24.0 / 27.7 | 61 | 1,953,186 |
| 40 legs each, 8 near | 68.4 / 78.3 | 53 | 2,301,638 |
| 40 legs each, all near | 72.4 / 86.3 | 32 | 4,582,018 |

Repeating the first and third cases gave 55.1 and 20.9 ms. Four additional short MicroProfiler captures per case put the median in 53.9–55.4 and 20.5–21.8 ms respectively. The 40-leg case uses 3,840 moving joints. Its timings come from PreRender because those profiler buffers had no complete frames. These desktop results miss 60 fps and the normal fight exceeds one million triangles even before scenery. No physical phone result yet.

**Please change LightSkins for these models.** The current eight-biggest rule at 800 studs discards all three Junk foot paint meshes even after removing `Detail`. With all 15 present it also discards Foot_Hardware. Keep structural meshes on all three segments and only remove `Detail` at 250 for now, bringing it back below 225. Preserve cloak, self and preview behavior. I'll test stepping across both thresholds and work on cheaper distant silhouettes. For this mix, allowing 300k for the map leaves about 8,400 triangles per distant mech after eight full-detail rigs. The current bases use about 27,200 each.

### 31. Walking models

- **Siege biped fixed locally.** I shortened both rails to end at a knee drum and let the shin slides follow the lower leg. The mounts, paint groups, ankle, foot motion and 26-piece count stayed the same. Replaying 1,920 stride poses, 480 turns and 31 tucks through Walk and LegSkin, the old rails lost contact in 608 poses. The new hinge stayed connected in all 2,431, including a 76° bend. In Studio all 64 Siege legs moved on 32 visible walkers at 60 fps capped (18.2 ms p95). Detail dropped from 26 to 9 and returned to 26 with correct colors. No code change needed.
- I sampled the deepest bends on all 12 biped and 12 spider legs during a walk. All have separate parts. The two low-grade spiders had daylight between the rods and the knee. In the local models I set `Knee` to .69 on JunkSpiderLeg and SalvageSpiderLeg, .59 on StreetSpiderLeg and RiotSpiderLeg, .585 on MilitarySpiderLeg and ForbiddenSpiderLeg, .61 on SiegeSpiderLeg and .615 on ExtinctionLeg. I kept all ankles as they were. The outward spider bend reads well.
- I used the starter with one extra frame and a jump thruster. In the hall at 60 studs/s the knees bent forward, each foot lifted 9 studs and the two soles settled level. Peak joint separation was 1.29 studs sideways. I couldn't see a tear on the starter. The feet moved up to 0.22 studs during a flat plant going forward, 0.39 turning in place and about 1 stud backing up or moving sideways with heading held by the test. Normal controls steer into travel. Shift lifted the mech 27.7 studs and both feet hit together at 1.08 s. Both came to rest.
### 29 and 2. Local checks completed

All 163 modular signs and 1,754 tagged colors matched in Studio. Two-client matches passed on all three levels in #208. I kept the backup. The offline save rehearsal in #208 passed with synthetic data. In a separate Studio test with no save code, Player1 and Player2 were −1 and −2. The leaderboard guard in #222 is present. I left Studio API access off. The shared Solo session confirmed temporary saves.

### Waiting for a person

- Danny approved temporary Studio API access **with a test account**. The restart test is pending confirmation that simulated players qualify. Danny wants no further interruptions until completion. No real account, access setting or save was changed.
- Solo (125952188173765) is the only known destination. The script approval didn't include the separate modular map update. Duo and Trio are local files pending permission to create the places and set caps. No publishing.
- Footstep and three grade impacts remain local WAVs pending upload approval. No asset IDs yet. The Blender mesh uploads also need approval.
