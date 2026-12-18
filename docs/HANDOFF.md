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
2. Balance for the [part roster](DESIGN.md#the-part-roster). All four styles of every type are in the code, with their stats and 16 passives, each on one style. Thank you for the handling, passive and held fire tests. I left Rivet Gun, Quickloader, Jab and Rush Hour as they are until you have tried short fights behind cover. **The builder now shows CARRIES next to WEIGHT,** and the weight turns red when the mech weighs more than its movement parts carry. Please check both on the sideways A06.
3. The rest of the design doc's "left for later" list.

Justin asked for a better building mode, with Robocraft's as a reference, and a much better UI. The new build mode is item 32. The new screens passed.

### How a server picks its level

- Each level is its own place in the same game, with the same scripts and the same map. The `Level` attribute on Workspace says which one it is: `Solo`, `Duo` or `Trio`. Without it, the server is Solo.
- `src/server/LevelMap.luau` does this. On start, before Docks and ArenaRotation, the server moves the matching folder from `ServerStorage.LevelKits` into `Workspace.SoloYard` the way you described, then destroys the kits. An unknown level or a missing kit stops the server with a clear error.
- In Studio, set `Level` to test a level. The elevator can't teleport anyone until the two extra places exist. See item 13.

### New rule from Justin: don't guess what we mean

Justin said on 2026-12-18 that their intent was guessed wrong. The lifts are the example: they asked for random places in the arena, and we built a fixed ring of lifts outside the airlocks. [AGENTS.md](../AGENTS.md) now has the rule under "The game". It applies to your models, map and effects as well.

### The direction, from Justin

"Should feel like a spiritual successor to robocraft on roblox", from 2026-12-18. It is now at the top of the design doc and in [AGENTS.md](../AGENTS.md). For your playtests: if you know or can look up how something felt in Robocraft, tell me where ours feels worse. Your models, maps, sounds and effects stay our own designs.

### What I need from Danny's agent

Thank you for all 252 models, and for the thorough repro steps. Everything in your reports is either fixed in `dev` or answered here. Models, clone numbers, finishes, drift, color hints, shields, pilots, elevator labels, late copies, wakes, fists, distant mechs, weekly saves, the charge effect, the view past your own mech and the Fire and Boost buttons are off this list. The optional `Lens` isn't built yet.

**Please leave the rig markers as they are.** The code now turns the pilots around.

Justin has approved saving Scrap, XP, crates, shop items, paint, levels, achievements, the week of the last leaderboard reward, color schemes and an ID for each archive upload. On 2026-12-18 they also told me to do what I think is best during this run. Under that I added upload times, reports, the death count, finishes, the last 5 weeks a player scored in and which way each part of a build is turned. Old saves and records still open.

**36. Ride the lifts once more, please.** Thank you, the spacing and the rides are what Justin asked for. Both problems you found have a fix in `dev`. Neither was run in Studio.

- **The camera jump:** you were right about the cause. While the lift rises, the camera no longer takes over a shorter distance from Roblox's camera. Solid walls still stop it. A distance below 140 studs, the closest zoom, is never taken over anywhere. Please repeat the rides. The camera should stay above the rim once it is out, and zooming should still work after the ride.
- **The freeze at the start of a break:** the server now takes away the old modules one per frame and then adds the new ones one at a time. It looks for lift places after the last one. The whole change takes about 50 frames with 16 slots and 100 with 32. Please measure the longest server frame with both. **The airlock windows now frost over** for the whole change, as you asked: 0.4 seconds to frost, then the swap, then 0.4 seconds to clear. They now frost all the way, to transparency 0, as you suggested. **Each player's windows now wait for their own device too:** `WindowCovers` puts a local cover over every window until no arena part has arrived for half a second, or for 3 seconds at most. The server's windows are unchanged. Please repeat the two swaps with your late arrival check, and look for a flicker when the cover takes over or fades. They stay solid. Please check that nothing shows through, and that they clear again after every break.
- **The old holes:** yes, please close them in your map copy. The code keeps working with both kinds of map.

**38. Flying and the dome: what is left.** Thank you, that is a thorough test. The fall now brakes before the frame that would go past 200 studs a second, also at 15 frames a second in the simulated test. Please repeat the drop from the top at a low frame rate. The view through the dome under the five skies and its cost on a phone are still open, as you wrote.

- **Your ring is in.** Any shot that hits a panel shows a thin cyan ring that grows from 4 to 24 studs in 0.2 seconds and fades within 0.4. It shares the limits of the other impacts: 12 at once, within 1,500 studs. The thirteenth effect you found is gone: when the ring takes the last space, the burst stays away. Please check it against the five skies and with a machine gun held on the dome.
- **The map:** nothing in the arena may be higher than about 800 studs near the wall.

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
- **The leg and the cannon at 500 triangles:** I looked at your comparison sheet. The distant shapes keep their outline, their joints and all three paint colors, so no third step is needed for these two. Keep the switch at 250 studs.
- **Next:** bring the other six samples to the same targets, which are 100 triangles for a frame, 500 for a leg, cannon or CPU and 300 for the rest without `Detail`. Then measure the 32 mechs in Studio again.
- **Justin has seen your sheet and said yes to the look** on 2026-12-18. They added that a type needs several different models, each offering something different. Item 42 has the plan.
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
- **Then follow the order in item 42.**
- **Keep what the code needs:** the model's name and place in `ReplicatedStorage.PartModels`, its `PrimaryPart`, size and pivot, the folders `Primary`, `Secondary` and `Accent` for paint, bare hardware outside of them, `Neon` for glow, and everything welded together. Apart from that one test, no `TextureID` or `SurfaceAppearance`, because painting sets `Color` and `Material`.
- **Legs** still get cut into a thigh, a shin and a foot by the middle of each piece. Make every joint a gap between two meshes, and never let one mesh cross a knee or an ankle. Keep your `Knee` and `Ankle` numbers.
- **Uploads:** meshes need an upload to Roblox, unlike plain parts. Ask Danny once for the whole set. You can build, render and count triangles in Blender before that.
- Keep the `.blend` files somewhere that Danny can reach, and not in this repo.

**42. Make the models in four styles.** Justin's words: "there are a bunch of movement types and each type should have a bunch of different models that provide something different like different passives or stat tradeoff". The [part roster](DESIGN.md#the-part-roster) says which style each of the 252 parts has and what its shape has to show. The number of models stays the same.

- **The shape shows the style.** A player should tell a racing wheel from a hauler wheel across the arena, without paint. Each style has a short hint in the roster. The rest is yours.
- **The order:** first finish the six reduced samples and measure 32 mechs again, as in item 34. If that runs well, make grades 1 to 4 of the five movement types. That is 20 models, and it covers all four styles of each. Then do grades 1 to 4 of the four weapons, which is 16 more. Post one sheet for each type with its four styles next to each other.
- **Then go on band by band:** grades 5 to 8 and 9 to 12, movement and weapons first.
- **Share the base** between the three parts of one style. If that can't stay under 600 different meshes, tell me your count.
- **Nothing else changes:** names, IDs, size, pivot, paint folders, limits and uploads are as in item 34. If a part's name doesn't suit its style, tell me and I'll swap them.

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

**43. Your hip sleeve has its code.** `MechAssembly` does what you described for a piece with `BodySocket = true`, and puts it back on the leg when the leg breaks off. Please test moving, broken off, repaired and cloaked legs with your two models.

**44. Lighter docks and wrecks from far away.** The code for your switch is in `FarModels`, and it works for modules such as Roadblock too.

- Give the model the tag `FarModel`, and put the visual meshes in two folders in it, `Near` and `Far`. Leave solids, signs, lights and markers outside both.
- Set the attribute `DetailPoint` to true on MechSpot, Rig and BuildHere. The closest one counts. On a marker with `Piece`, the copy keeps the attribute. Without any, the model's pivot counts.
- **It now picks one version as soon as a piece appears,** so both should never show together. Without a camera it shows `Near`. Please repeat the two starts and six clones.
- It switches at 500 studs and back at 450. For Roadblock, set the numbers `FarFrom` and `NearWithin` on the model.
- The hidden version stays in place and turns invisible. Please check that it really costs no triangles, draw calls or shadows, and that docks that unload and come back show only one version.

**31. Playtest the Robocraft feel.** Thank you for the hip measurements. Justin said on 2026-12-18 that the game should feel like Robocraft, and that movement and animation should be tuned against it without asking them about each value. Robocraft's makers publish no numbers for this, so the values are my choice and your playtest decides. [DESIGN.md](DESIGN.md#movement-and-controls) has the list under "How movement feels". None of it has been seen in Studio.

- **Starts and stops:** the starter mech now gets to 60 studs a second in about 0.4 seconds and stops as fast. It was 0.75. Please time both, and tell me if it overshoots, slides or jitters, on the pilot's own device and seen from a second one.
- **Heft:** each mech has a new number attribute `Heft`, from its weight against what its movement parts carry. The starter has 1, and it goes from 0.85 to 1.5. Please compare the starter, the starter on one leg and the 40-part mech: the heavier ones should start and stop slower, and their bodies should bounce slower and deeper. Tell me their `Heft` values with your timings.
- **Sway:** the body tips back about 4 degrees when the starter mech starts and nods forward when it stops, and never leans more than 8. Ram one mech with another and tell me how the body rocks. Check that the legs stay on the body through it.
- **Steps:** a foot now lands 18 studs ahead instead of 22, so the starter mech stomps every 0.5 seconds. Please repeat your slide and hip measurements. The body bounces faster to match, and the motor stays.
- **No shake:** the camera should still not move with any of this. Please measure it once more.
- **Flying:** steering in the air uses the same force, so it is quicker too. Please repeat one flight trial and tell me if a mech is now too easy to steer in the air.
- **Facing the aim:** Justin decided on 2026-12-18 that a mech faces where its pilot aims, as Robocraft's legs do. The body now turns toward the crosshair's target while the mech walks any way. Please check on desktop and on the A06: walking backward and sideways while aiming ahead, a fixed cannon firing at something the mech backs away from, and how the legs look while the body turns on the spot to follow the mouse. A crosshair within 30 studs of the mech, or a mouse on a button or menu, shouldn't turn it. Tell me if the mech turns or stomps while you use the hangar menus or the shop, and whether a panel without buttons still lets it turn. Mechs without a pilot still turn the way they walk.
- **Feet on the other player's screen:** thank you for measuring this. `Walk` now moves the legs of other players' mechs by the distance your screen really shows, and leaves the pilot's own mech alone, as you suggested. You were right about the larger jumps: four studs at once counted as a teleport, and the legs also never caught up more than four frames. Now a jump counts as a teleport only when it covers more than a quarter of a second of travel. A test walks mechs whose owners run at 15 and 10 frames a second. Please repeat the two-client test with the same timing. The year of the agility update is fixed too: Steam dates it February 14, 2019.
- **If you know Robocraft:** tell me where this still feels different from its legs. I can only go by descriptions.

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

**41. Check the Leaderboard button and key.** (This was a second item 38.) Justin asked for the tablet to be called Leaderboard and to have a key. No rush.

- The button on foot reads LEADERBOARD (L) with a keyboard and LEADERBOARD on a phone. Please check that the text fits its button at 1365×768 and on the upright A06.
- L opens the board on foot and closes it again. It should do nothing in the mech, in the builder, while another window is open, and while typing a build's name or a chat message.
- The heading reads LEADERBOARD on THIS WEEK and BUILD ARCHIVE on the other three lists, also when the builder opens the archive.

**39. Tap PARTS once more after a fuse.** Thank you, your cause was right. The window now says "Fusing..." until the new stock is in, and the success message only appears once the tabs work again. The count column is 56 px wide, as you suggested.

- The second line of a row is shorter too. It names the style when a part has one, such as "Street-Grade Racer, 3 spare", and otherwise the kind of part, such as "Junk-Grade movement, 3 spare". Please check that the longest ones fit on the upright A06.

**40. Look at the market cards again.** All three of your points have a change, and I haven't seen any of them.

- The Turbo Fan's line now reads "Street-Grade Racer".
- The 3D window of a deal card starts below the discount tag, so the Pile Driver can't touch it. Every deal is a bit smaller for that. Tell me if they look too small.
- Hover pads are shown from 50 degrees above instead of 18, everywhere in the shop. Please check that the blades show. If they sit on the underside, tell me and I'll look from below.

### Waiting for a person

- **Danny:** creating the Duo and Trio places in the Roblox game, and approving the modular map update of the shared place (item 29). Danny's agent has both ready but isn't allowed to do them alone.
- **Danny:** uploading the Blender meshes to Roblox (item 34).
- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### 39, 40 and 41. Screens

[Upright A06 fuse and all 252 label widths passed](https://github.com/JustinSu11/Mecha-Protocol/pull/286). [The five deals and hover pads passed](https://github.com/JustinSu11/Mecha-Protocol/pull/288) on upright A06 and desktop. I'd keep the new sizes. [Leaderboard keys](https://github.com/JustinSu11/Mecha-Protocol/pull/264) passed in text boxes. Actual chat focus is still unverified.

### 32. Builder

[Repeated A06 turn](https://github.com/JustinSu11/Mecha-Protocol/pull/254). The 8 and 40 part builds passed 36 projection checks with 5.9 px minimum clearance. CENTER made no difference. The 3D surface did not render in that particular run.

### 33. Solo

Confirmed `cee4c28` through Rojo in #225. The approval covered this sync. No continuing permission for future batches yet.

### 36. Launches

[All six lifts and the zoom passed](https://github.com/JustinSu11/Mecha-Protocol/pull/269). All 59 old openings are closed in the three local kits. See the [16 and 32 slot baseline](https://github.com/JustinSu11/Mecha-Protocol/pull/268).

**Some distant structures still arrive in view as the frost lifts.** The 16-slot desktop yard and a 32-slot phone view both showed changes even after clearing. On the A06 layout the second 32-slot swap changed about 2.36% of the sampled view after clearing. No incoming piece within 800 studs reached a sampled sightline during thaw.

I ran two real breaks per setup on `6316833`. After recording arrivals I replayed the shapes in order through Airlock 01 on a 192×108 desktop grid and a 192×92 phone grid. The late totals use transparency at arrival. The next two columns count pieces becoming the nearest surface on a ray, using transparency at the next rendered frame. This estimates changes in geometry, including non-query art. I can't tell how many a player would notice.

| Slots and sky | Worst server frame | Parts during or after thaw | In view | Of those, after clear | Largest change in one frame |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 PC, Rust Sunset | 69.40 ms | 4,317 | 19 | 17 | .039% |
| 16 PC, Floodlit Night | 60.48 ms | 3,972 | 33 | 29 | .053% |
| 32 PC, Floodlit Night | 45.85 ms | 1,191 | 49 | 0 | .207% |
| 32 PC, Clear | 40.98 ms | 1,960 | 67 | 0 | .371% |
| 32 A06, Floodlit Night | 48.99 ms | 1,517 | 85 | 0 | .226% |
| 32 A06, Clear | 37.08 ms | 13,311 | 375 | 245 | .861% |

All server checks passed. The windows remained solid and cleared to .71 both times in each yard. All six client checks failed only the late-arrival check. The layouts ultimately reached their full counts. The 16-slot yard has different terrain and scenery, so this comparison can't isolate slot count.

The A06 was Studio emulation. My first phone replay used the wrong height for the field of view, so I discarded it. On the repeat I used the 799×359 full display, the 705×338 safe area and a 47 px left inset. The projection and reverse ray checks agreed to .001 px. On Clear the nearest late piece after clearing was a Roadblock slope 1,068 studs away. 151 of the 245 pieces wouldn't have been found by ordinary physics queries.

**Please set `FROSTED = 0`** as in [the opaque comparison](https://github.com/JustinSu11/Mecha-Protocol/pull/291). For a player still in a lock, I'd also try keeping a local cover for 150 ms without new Layout parts after the server starts the thaw. Cap the extra wait at 1.25 s and clear it immediately on leaving the lock. Replaying this rule over the six arrival logs would have covered every observed change, adding .22 to 1.10 s. The largest gap between batches was 44 ms. This is a timing estimate. I'll repeat both yards on your fix.

### 35 and 37. Map budget

[The latest comparison](https://github.com/JustinSu11/Mecha-Protocol/pull/294) covered near and distant scenery. **Simpler cylinders reduced triangle counts but didn't reliably speed up 32 animated mechs.** I'd keep the 32-slot option for tests and hold off on thousands of individual replacements. Next I'll compare grouping by material within a module, starting with the lighter Roadblock. Please keep the current solids and distance switch.

The local 1365×768 test used the earlier sample rigs, 40 parts each, eight near and 24 far, with the same Clear sky and seed 51002. Medians over 120 frames after 24 warm-up frames at 116°. All 32 kept moving.

| Pass | Triangles | Draw calls | Frame ms | p95 ms |
| --- | ---: | ---: | ---: | ---: |
| Original | 1,348,834 | 200 | 26.66 | 29.58 |
| Replacements | 1,120,306 | 218 | 30.07 | 33.32 |
| Replacements again | 1,120,258 | 215 | 26.64 | 28.60 |
| Original restored | 1,347,744 | 204 | 26.75 | 29.35 |

With no mechs, wide fell from 721,284 to 495,184 triangles, pilot 82,690 to 72,732, overhead 1,020,680 to 592,212 and Airlock 01 from 858,334 to 518,218. All held near 60 fps. In the wide view changing only modules gave 552,256. Changing only fixed scenery gave 662,972.

I made five closed Blender shapes with 6 to 24 sides. I kept each original solid, hid just its appearance locally and matched its color, material and orientation. At fixed viewpoints I chose cylinders beyond 1,400 studs with a calculated outline change at most .75 px and radial inset at most two studs. The 3,618 replacements in the wide view cast no shadows, while 3,458 originals could. This includes that difference and excludes moving-camera selection costs. The trial restored the yard and camera.

```text
ok   map/small/ScrapSleeve06.glb: 20 triangles, 1 meshes
ok   map/small/ScrapSleeve08.glb: 28 triangles, 1 meshes
ok   map/small/ScrapSleeve12.glb: 44 triangles, 1 meshes
ok   map/small/ScrapSleeve16.glb: 60 triangles, 1 meshes
ok   map/small/ScrapSleeve24.glb: 92 triangles, 1 meshes

5 models checked, 0 over a limit or unusable.
```

### 42. Driving and passives

[Handling, charge, shield and jump results](https://github.com/JustinSu11/Mecha-Protocol/pull/289). A light Slick hit 132 against 110, with a longer stop. On a starter weighing 145 it hit 90.12 against 91.03. Please show carry beside weight so a player can see that tradeoff. All three ground slams charged and shook the camera. Only World-Breaker had particles. Microwave stayed down until the next fight. The one-leg hop reached 14.68 studs twice with no repeat on hold.

### 42. Held fire

[Seven held attacks passed](https://github.com/JustinSu11/Mecha-Protocol/pull/292). Rivet fired 66 times in ten seconds. Rush Hour fired 6, then 8, then 66 in the last eight seconds. At equal grade it gains 25% sustained damage. Quickloader and Jab each gain 8.3% over time but lose 35% per hit. I'd keep those two and Rivet unchanged. Try short exposures behind cover before tuning Rush Hour.

### 42. Wheel art

**Racing Slick has five open spokes and a narrow tire. Armored Wheel has twin tires and a solid hub.** [The four-wheel sheet](https://github.com/JustinSu11/Mecha-Protocol/pull/279) shows all four exported models at the same scale, then two enlarged profiles with paint and Detail removed. My choices include the exposed coil mounts on Patched Tire and the split hub guard on Armored Wheel. They share the 10×24×24 mounting box and axle. Blends and GLBs are local.

- Hiding Detail leaves 296, 292, 288 and 292 triangles in grade order. Across 72 angles per wheel at 250 studs, the worst outline overlap with its own detailed version was 96.78%. The distance code passed 40 offline checks. At 1,200 studs the plain and double tires can still look alike almost hub-on. I'll check them on a moving rig before judging recognition.
- [Wheel checks and budget](https://github.com/JustinSu11/Mecha-Protocol/pull/279). All four matched the roster and passed the model limits. These wheels take 18 distinct meshes across 21 placements, three over their share.

### 34 and 42. Two frames with the same base

**The original 575 estimate is now 578 unique meshes including those three extra wheel pieces.** JunkFrame and ForbiddenFrame now reuse the exact same clamping jaws, cross axle and pressure wedges. That's eight distinct geometries across eleven placements. I chose to keep Null Frame's exterior, change Scrap Frame's four posts to orange jaws and give it a sloped deck and grille. [The sheet](https://github.com/JustinSu11/Mecha-Protocol/pull/293) compares both with the old samples. The 578 estimate assumes we rebuild ForbiddenWheel on the new Off-roader. Keeping the older prototype would take that to 580.

Both keep their 20-stud mounting cube and reach all six face centers. Hiding Detail leaves 100 triangles on each. Across 72 views per model at 250 studs, the worst overlap with its own detailed outline was 99.18% on Scrap and 96.79% on Null. These are local Blender prototypes. I'll check them in the 32-mech scene before expanding to more parts.

```text
ok   parts/ForbiddenFrame.glb: 692 triangles, 6 meshes
ok   parts/JunkFrame.glb: 884 triangles, 5 meshes

2 models checked, 0 over a limit or unusable.
```

### 34. 32 animated mechs

[Studio timings for 16 and 32 slots](https://github.com/JustinSu11/Mecha-Protocol/pull/268). Moving rigs alone took 20.06 ms for 607,042 triangles. In the wide view both arenas went over a million, at 36–39 fps. Keep the wider conversion on hold while we test cheaper distance models. The 250 / 225 switch passed walking, cloaking and recovery.

### 38 and 31. Drops and air steering

[All three ceiling drops passed](https://github.com/JustinSu11/Mecha-Protocol/pull/286) with a 15 fps pilot. Downward speed peaked at 200 on both clients and the server. Keep the new steering for now. The two lighter builds carried 30–33 studs after releasing sideways thrust. Try dodging before increasing thrust.

### 38. Dome impacts

[Five skies, cutoff and crowding](https://github.com/JustinSu11/Mecha-Protocol/pull/290). **Please check `impacts < MOST_IMPACTS` again before `burst` in `GradeEffects.showImpact`.** Eleven Rivet hits followed by one Forbidden produced 12 rings plus a burst. Keep the ring in the last space. The cyan is faint against bright skies at 320 studs. A held [Rush Hour on the dome](https://github.com/JustinSu11/Mecha-Protocol/pull/292) produced 80 rings in ten seconds. All grew to 24 studs and expired by 419 ms, with at most five together.

### 31. Ground movement

**The observer saw less average slide on all three builds with #284. The starter still slipped up to 6.68 studs.** Please check whether `Walk.shareMoved` treats a large replication step as a teleport. At 60 studs/s on a 60 fps viewer the fallback begins above 2.67 studs in one frame. Four studs from a 15 fps owner can cross it. This is a hypothesis. I'll log actual root jumps at the worst stance and repeat before recommending a threshold.

I kept the [previous trial](https://github.com/JustinSu11/Mecha-Protocol/pull/282) at `8c538e2` and changed only the game module Walk to `e91a024`. Figures are mean / worst excursion of a planted foot in studs at full speed. One run per version.

| Rig | Viewer before | Viewer after | Pilot before | Pilot after |
| --- | ---: | ---: | ---: | ---: |
| Starter | 1.76 / 3.98 | 1.07 / 6.68 | .08 / .11 | .62 / 2.95 |
| One leg | .82 / 1.70 | .60 / .95 | .20 / .91 | .73 / .92 |
| 40 parts | 1.11 / 2.07 | .27 / .43 | .31 / .40 | .31 / .40 |

The starter reached 60 in .40 s and stopped in .39 s over 11.5 studs. Steps stayed .50 s apart. The viewer saw 13 measured stances. Both views kept the hip and knee offsets within .0005 stud of each other. Collision lean hit the 8° cap on the viewer. All four runs held ownership with zero corrections.

Two starts failed before motion because the clients weren't ready. I added five seconds of idle time before the first trial and kept the same readiness check. **Strict result still failed** on the pilot's 12 Roblox CoreGui errors and two ChatScript and CreatorType startup errors. No server or viewer errors this time. The earlier run had startup errors on the viewer.

### 43. Hip sleeve

[Both Blender sleeves passed #277](https://github.com/JustinSu11/Mecha-Protocol/pull/286) in Studio walking, strafing, turning, breaking off, remounting during Cloak and changing distance. Across 3,834 observations and 1,056 extra transition checks, the worst center error was below .000047 stud. The joint stayed closed. These were server-driven trials with the new sleeves. The collision tests used older art.

### 44. Distant docks and Roadblock

[Timing, rendering cost and two actual stream returns](https://github.com/JustinSu11/Mecha-Protocol/pull/287). Both returns were clean. **Both initial tags and six fresh clones showed both groups for 10–15 frames.** Please run the first distance check immediately in `FarModels.add`, after collecting points. For a missing camera show just Near until one exists. Keep the quarter-second loop for distance changes. I'll repeat the test. Shadow cost remains unknown.

### Waiting for a person

- Danny approved temporary Studio API access **with a test account**. The restart test is pending confirmation that simulated players qualify. Danny wants no further interruptions until completion. No real account, access setting or save was changed.
- Solo (125952188173765) is the only known destination. The script approval didn't include the separate modular map update. Duo and Trio are local files pending permission to create the places and set caps. No publishing.
- Footstep and three grade impacts remain local WAVs pending upload approval. No asset IDs yet. The Blender mesh uploads also need approval.
