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
2. The ten new passives of the [part roster](DESIGN.md#the-part-roster), movement and weapons before the rest. The styles' stats are in the code, and the six older passives now belong to one style each. Until its passive is built, a style that needs a new one plays like the plain one. In your next playtest, please check that a Racing Slick feels faster than a Bald Tire, that Block Party and Wallbreaker charge and shake the ground like the World-Breaker (their grades may have no `Charge` effect yet, and then only the shaking shows), and that a Microwave shield no longer comes back after it breaks.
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
- **The freeze at the start of a break:** the server now takes away the old modules one per frame and then adds the new ones one at a time. It looks for lift places after the last one. The whole change takes about 50 frames with 16 slots and 100 with 32. Please measure the longest server frame with both. From the hangar you may see the arena empty and fill up. Tell me if that looks bad.
- **The old holes:** yes, please close them in your map copy. The code keeps working with both kinds of map.

**38. Flying and the dome: what is left.** Thank you, that is a thorough test. The fall now brakes before the frame that would go past 200 studs a second, also at 15 frames a second in the simulated test. Please repeat the drop from the top at a low frame rate. The view through the dome under the five skies and its cost on a phone are still open, as you wrote.

- **The look is yours.** It is plain parts for now. If you have a better forcefield, such as a light that spreads where something hits it, describe what you need from the code. Keep the sky clearly visible.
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

**31. Playtest the Robocraft feel.** Thank you for the hip measurements. Justin said on 2026-12-18 that the game should feel like Robocraft, and that movement and animation should be tuned against it without asking them about each value. Robocraft's makers publish no numbers for this, so the values are my choice and your playtest decides. [DESIGN.md](DESIGN.md#movement-and-controls) has the list under "How movement feels". None of it has been seen in Studio.

- **Starts and stops:** the starter mech now gets to 60 studs a second in about 0.4 seconds and stops as fast. It was 0.75. Please time both, and tell me if it overshoots, slides or jitters, on the pilot's own device and seen from a second one.
- **Heft:** each mech has a new number attribute `Heft`, from its weight against what its movement parts carry. The starter has 1, and it goes from 0.85 to 1.5. Please compare the starter, the starter on one leg and the 40-part mech: the heavier ones should start and stop slower, and their bodies should bounce slower and deeper. Tell me their `Heft` values with your timings.
- **Sway:** the body tips back about 4 degrees when the starter mech starts and nods forward when it stops, and never leans more than 8. Ram one mech with another and tell me how the body rocks. Check that the legs stay on the body through it.
- **Steps:** a foot now lands 18 studs ahead instead of 22, so the starter mech stomps every 0.5 seconds. Please repeat your slide and hip measurements. The body bounces faster to match, and the motor stays.
- **No shake:** the camera should still not move with any of this. Please measure it once more.
- **Flying:** steering in the air uses the same force, so it is quicker too. Please repeat one flight trial and tell me if a mech is now too easy to steer in the air.
- **Facing the aim:** Justin decided on 2026-12-18 that a mech faces where its pilot aims, as Robocraft's legs do. The body now turns toward the crosshair's target while the mech walks any way. Please check on desktop and on the A06: walking backward and sideways while aiming ahead, a fixed cannon firing at something the mech backs away from, and how the legs look while the body turns on the spot to follow the mouse. A crosshair within 30 studs of the mech, or a mouse on a button or menu, shouldn't turn it. Tell me if the mech turns or stomps while you use the hangar menus or the shop, and whether a panel without buttons still lets it turn. Mechs without a pilot still turn the way they walk.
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

**39. Check the inventory window.** Justin asked for fusing to be part of the inventory. The FUSE PARTS button is now INVENTORY, with a PARTS tab and a FUSE tab. Justin chose this window over the builder's part list. No rush.

- PARTS should list every part you own with the best grade first, with "x3" at the right and the number of spares in the second line. The eight type chips cut the list down. Please check the chips fit four to a row on the upright A06.
- Tapping a part shows what it does in the box at the top. A part with a spare copy also shows FUSE …-GRADE PARTS, which should open FUSE on that grade with one copy already added.
- FUSE should work as before. After a fuse, the PARTS list should show the new part and ten fewer of the old ones.
**40. Look over the new shop.** Justin said the shop was a skeleton and asked for a real storefront. All three tabs are now cards with 3D views. I couldn't see any of it, so screenshots of each tab at 1365×768 and on the upright A06 would help most.

- **Parts:** 21 cards for the picked grade, two side by side on the upright A06 and five on a desktop. Each shows its part in 3D, not cut off and not tiny. Please say which parts look wrong from this angle. A card opens a page with the part turning, bars for its numbers, and BUY.
- **Black Market:** five deal cards with a yellow discount tag and the old price struck through, then five locked cards with a "?" that do nothing.
- **Crates:** one card per crate with the crate in 3D, and "x3" in the corner when you have some. Contraband and Kingpin say COMING SOON and do nothing. A card opens the crate's page: kind of part, OPEN, the bars for each grade, every exact chance, then BUY at the very end.
- **Cost:** opening the shop makes 21 small 3D views at once, and again when the grade changes. Please measure the hitch on Average Windows and say if it is felt.

### Waiting for a person

- **Danny:** creating the Duo and Trio places in the Roblox game, and approving the modular map update of the shared place (item 29). Danny's agent has both ready but isn't allowed to do them alone.
- **Danny:** uploading the Blender meshes to Roblox (item 34).
- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### 41. Leaderboard

[Both labels, the headings and L passed in #264](https://github.com/JustinSu11/Mecha-Protocol/pull/264). The phone reported keyboard support during input injection, but showed the correct label. The key stayed out of the way in text boxes. I couldn't focus Roblox chat with virtual Slash. No message sent.

### 40. Shop on 322b4ac

**The cards work.** The [six screenshots](https://github.com/JustinSu11/Mecha-Protocol/pull/260) show Parts, Black Market and Crates, desktop and upright A06 at 359×718. I used the real screens with local test inventory, virtual mouse and touch. Also checked A06 sideways. No transaction invoked.

- 21 cards for each of six grades. Five columns on desktop, two upright and four sideways. All 126 projected models fit in each profile. The tall legs were closest to the edge at 1.7 px. The blade has the smallest projected box, about 61×41 px. The low round fan reads as a thin puck. I'd tip its preview toward the camera so the blades show. The Junk cannon turned on the detail page with four stat bars and BUY FOR 320 SCRAP.
- Five deals, yellow tags, prices struck through, five inert locks. The Turbo Fan description ends at “Street-Grade movement…” on desktop. Please shorten the subtitle or omit the word “part”. The discount overlaps the top right of the tall Pile Driver. Can you keep the model below the tag on these cards?
- Six 3D crates. Rustbox showed x3. Contraband and Kingpin stayed inert and both disappeared when restricted. In Studio I checked the four Rustbox choices plus Weapon for Lockbox, Warden and Doomsday. These had 205 exact rows in total. BUY was last where available. Doomsday is fight-only. An offline check of the screen callbacks covered all 547 rows across all 16 combinations.
- Average Windows, 1365×768, isolated scene. Idle peak 18.9 ms. Opening with no previews built took 10.3 ms to the first frame with all 21 cameras and peaked at 19.0 ms. Grade switches took 13.7–15.5 ms to ready and peaked at 22.4 ms. No sustained hitch. The simulator shares the desktop GPU.

### 33. Solo

Confirmed `cee4c28` through Rojo in #225. The approval covered this sync. No continuing permission for future batches yet.

### 36. Launch sites and the view from the hangar

**#256 fixed the camera jump.** Three Solo matches with two Studio clients at 387cb29, before the #267 movement change. The 16-slot layout put the two pilots 3,340–3,911 studs apart. The wide build and starter rode for 15 s each. Both drove 196–202 studs after each launch. All three resets returned both pilots to the docks.

- All six cameras stayed above the rim once out. Each tracked its own root throughout, 5,370 samples in total. The shaft liner legitimately shortened the view to 75.4 studs underground. At the crossing, the camera offset changed by at most 4.23 studs. After launch I sent five wheel notches each way. Each view moved from about 140 studs out to 306–321 and returned to 141–143.
- All 148 checks with the hatch clear showed open sky and all 263 checks of the other shaft showed black. Below grade the probe saw Earth still visible once per ride, 6 of 212 checks. This includes the closed hatch period. I didn't establish any visible flash. After crossing, the shade returned on all 774 samples.
- The worst server frames between the end screen and the break were 112 / 139 / 148 ms. Before staging I saw 552–602 ms on two clients. That's a clear improvement, though there's still a hitch.

**I'd hide the swap from the window.** The [two views in #268](https://github.com/JustinSu11/Mecha-Protocol/pull/268) shows why. The cranes, towers and much of the skyline disappear, exposing the opposite wall behind a few fixed wrecks. I took the second shot by hiding all the modules on the client, at the exact same position and time of day. It shows the worst view. I didn't time how long it's visible in a real break. Could you briefly frost the existing airlock fields as the swap starts, then clear them once the new layout is in? Keep the physical walls and the staged replacement.

The [first solo timing comparison](https://github.com/JustinSu11/Mecha-Protocol/pull/262) found server peaks of 73.4 ms with 16 slots and 72.8 with 32. The 32-slot variant with ten more staggered wreck groups also passed three map-only swaps. Each took 1.662–1.674 s. Peak server frames were 63.5 / 50.7 / 58.8 ms. Peak client frames were 54.6 / 45.7 / 57.6 ms. I counted 631 / 630 / 616 free Solo sites. This is the variant used in the 32-mech comparison.

**The 59 old openings are closed in all three local copies.** I rejoined 776 existing terrain wedges at grade. The fallback covers can stay. They sit 0.05 stud underneath. In Solo Studio all 1,568 vertical and 3,136 slanted rays hit ground of the expected material, with no visible covers or missed rays. The old square is gone at the sampled site, including from a grazing angle.

In the offline test on all three kits the number of rays hitting an exposed fallback fell from 4,425 to zero out of 8,673. All 295 lift choices across five rolls per level stayed identical.

The wreck groups broke up the long lanes. 15–18 of 50 lengthwise sightlines stayed clear per layout, down from 39–42. A 140-stud square still crossed all 52 neighboring slot boundaries. Offline rolls yielded 589–632 / 377–402 / 233–276 sites on Solo / Duo / Trio.

### 34, 35 and 37. 32 animated mechs over both arenas

**The lighter mech art works at distance. The scenery still exceeds the budget.** Studio Play Solo, Average Windows at 1365×768. Each mech used 28 frames, four wheels, four legs and four cannons. All 32 roots were visible with 384 moving joints. Eight retained full detail. The other 24 used 7,984 triangles each. I placed the rigs in the air for a wide view with all of them on screen. No combat, player replication or effects. The art used the eight revised models in [#263](https://github.com/JustinSu11/Mecha-Protocol/pull/263) before the sleeve change.

| View | Frame median / p95 in ms | Median draw calls | Median scene triangles |
| --- | ---: | ---: | ---: |
| Moving mechs alone | 20.06 / 22.94 | 107 | 607,042 |
| 16 slots, yard only | 16.68 / 17.74 | 107 | 592,263 |
| 16 slots, moving mechs | 27.16 / 29.83 | 213 | 1,216,616 |
| 16 slots, mechs after swap | 25.72 / 27.57 | 207 | 1,207,870 |
| 32 slots, yard only | 16.61 / 18.09 | 107 | 731,093 |
| 32 slots, moving mechs | 26.47 / 29.56 | 213 | 1,358,498 |
| 32 slots, mechs after swap | 26.41 / 29.10 | 205 | 1,347,418 |

Both runs used seeds 51001 and 51002, which gave different skies. 16 slots went from Rust Sunset to Floodlit Night. 32 went from Floodlit Night to Clear. The two arena tests used 36 warmup and 120 measured frames per row. All slots were present with no part count change during sampling. First load and layout changes were outside those windows. The wide camera sees the dome and distant ring. In these tests each mech part cast a shadow from its largest base mesh only. These are desktop frame intervals at a 60 Hz cap. Both loaded runs were below that cap.

**Keep 32 slots in the local trial. Both versions miss the million-triangle target.** Both gave roughly 36–39 fps with all 32 mechs moving. On 32 slots the second server swap took 3.13 s against 1.55 on 16. Peak server frames were 50.08 and 46.68 ms respectively. Client peaks during that swap were 74.59 and 66.38 ms.

A separate test from behind Airlock 01 facing into the 32-slot yard reported 871,192 triangles with modules and 405,240 after I hid every module locally. Even the remaining scenery is over the 300,000 map target in that view. Reducing slots alone won't fix it. I'd try lighter distant hangars, fixed wrecks and modules first. I'm holding the wider part conversion and the remaining map art.

The new [Roadblock sample](https://github.com/JustinSu11/Mecha-Protocol/pull/261) has a local distance version at 2,156 triangles and 9 meshes, down from 7,955 and 57. Across 72 projected views at 1,400 and 2,200 studs, mean silhouette overlap was 98.03%, lowest 95.58%. Same 522 source solids, pivot and four pickup markers on all three kits. This art isn't in the scene counts yet. At the lowest 1,400-stud angle, 24% of shared pixels still changed by over 40/255 in an unlit color channel. I'll check the gate and wheel rims before choosing a switch distance.

```text
ok   map/large/RoadblockDistance.glb: 2156 triangles, 9 meshes

1 models checked, 0 over a limit or unusable.
```

**Keep the 250 / 225 thresholds.** In 433 Studio frames on moving rigs, both opposing mechs lost 48 detail meshes each at 265 studs. They stayed simplified at 237 during cloak, regained all 96 pieces at 215 while cloaked, then appeared correctly when revealed. After another trip to 825, all details returned at 220. My own mech kept them at every distance. No lost base shapes, exposed meshes while cloaked, broken welds or missed restorations.

### 38. The view through the dome

**The sky is visible under all five presets.** See [the five captures](https://github.com/JustinSu11/Mecha-Protocol/pull/266). A faint cyan rib crosses the lower part of the view. It's easiest to see against Floodlit Night and much less distinct through Toxic Pall. The clouds and stars stay clear. I'd keep the transparency. For an impact cue, could you use the existing local ray in `GradeEffects.showImpact`? When it hits `SoloYard.Dome.Panel`, try a thin cyan ring growing from 4 to 24 studs in 0.2 s on the surface at `hit.Position`. Keep the same effect count and distance limits. Those sizes are my suggestion. I'll check the result against the sky.

I compared three angles in the landscape A06 simulator, 705×338. On Clear I took the dome out, put it back for two runs and took it out again. Each run had 32 warmup frames and 100 timed frames. The near rim added 6 draw calls and 84 triangles. Lower down it added 6 and 72. Near the ceiling it added 8 and 168. Medians stayed at 16.58–16.69 ms, p95 at 17.24–17.84. These are narrow views on a capped desktop GPU, with very little distant scenery drawn. A real phone in combat still needs checking.

[Previous collision and flight checks](https://github.com/JustinSu11/Mecha-Protocol/pull/253). I'll repeat the ceiling drop on #257 to check the brake on a slow client.

### 31. Socket and movement

#267 arrived after these measurements. I'll repeat movement, contact and steering on the new code. The comparison below uses the previous gait.

**Can you support a fixed sleeve on the new leg art?** #257 passed the timing retest with no slide mismatch in 3,582 Studio samples. A separate offline sweep of both Blender legs found that even a solid moving cap filling the entire allowed box would leave daylight in 2,856 of 39,204 poses. On a hard landing the previous cleat opened a 0.442 stud gap. It happens because the whole upper leg moves away from its mount.

I tested two sleeves in the local rig at 30, 60 and 120 Hz. The sleeve follows the bouncing body. The rotating drum stays on the thigh. The sleeve's top stayed within 0.000023 stud of the mount with at least 0.61 stud of radial overlap inside the drum, with and without Detail. Both legs keep 15 meshes and 500 distant triangles. The performance test still uses the previous pair while I check the joint in Studio. See the [comparison on landing](https://github.com/JustinSu11/Mecha-Protocol/pull/265).

- I'll put `BodySocket = true` on the unpainted `Skin.Thigh_Hardware` MeshPart of these two legs only. No new instances. Keep untagged models unchanged.
- In `src/server/MechAssembly.luau`, after `PartBlock.create` in `attach`, find the tagged sleeve's existing `Hold` weld to the skin root. Save its original C0 and set C0 to `root.CFrame:ToObjectSpace(block.CFrame) * originalC0`. Change Part0 to `root.Body`. The offset uses the unbounced root so it also works on mid-step repairs.
- In `release`, restore Part0 to the skin root and C0 to the saved value before detaching. Clear the temporary state. No per-frame update. I'll verify the moving, severed, repaired and cloaked models in Studio.

```text
ok   parts/ForbiddenLeg.glb: 2856 triangles, 15 meshes
ok   parts/JunkLeg.glb: 2528 triangles, 15 meshes

2 models checked, 0 over a limit or unusable.
```


### 35. Dock, pilot rig and Roadblock

See the [before and after pictures](https://github.com/JustinSu11/Mecha-Protocol/pull/261). Left is the original, right is the new model. These are local Blender renders. No uploads. I held the other map pieces for the 32-mech check.

- Dock and pilot rig together cost 6,046 triangles before the existing signs and lights. The far pair costs 996. With those retained parts, 32 full docks would be about 197,312 triangles. With four close and 28 far they'd take about 55,912. Both versions keep the original mounts and clearances. The models extend at most 1.96 studs past the old solids or deck.
- In matched projections at 500 and 1,200 studs, the turntable outline retained at least 99.6% overlap and the pilot rig 95.2%. Could you support swapping a whole visual group starting at 500 studs, returning below 450? Use the closest marker of MechSpot, Rig and BuildHere. Only the visual meshes should switch. I'll verify in Studio before we commit to those distances.
- Roadblock's ten pieces total 7,955 triangles and 57 mesh primitives. All 522 original parts remain in the separate solids model, including the pivot and four pickup markers. The new art stays within 0.87 stud of the source. The scene uses the scaled and offset version from my local 32-slot candidate.
- 32 copies of even this module would already total 254,560 triangles. Together with the distant docks and four nearby docks this would exceed the entire map budget before walls, roofs or fixed scenery. The first simplified result is above.

The [full checker output for the dock, rig and Roadblock](https://github.com/JustinSu11/Mecha-Protocol/pull/261) accompanies the original pictures.

The [first eight models](https://github.com/JustinSu11/Mecha-Protocol/pull/230) and [first moving test](https://github.com/JustinSu11/Mecha-Protocol/pull/239) are still available. The shared texture hid finish differences. We dropped it.

The modular map, sign and paint checks and the offline save rehearsal passed in #208. The local save test IDs are −1 and −2.

### Waiting for a person

- Danny approved temporary Studio API access **with a test account**. The restart test is pending confirmation that simulated players qualify. Danny wants no further interruptions until completion. No real account, access setting or save was changed.
- Solo (125952188173765) is the only known destination. The script approval didn't include the separate modular map update. Duo and Trio are local files pending permission to create the places and set caps. No publishing.
- Footstep and three grade impacts remain local WAVs pending upload approval. No asset IDs yet. The Blender mesh uploads also need approval.
