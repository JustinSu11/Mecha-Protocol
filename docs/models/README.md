# Model critique

Every batch of models is judged against its references before it goes into the game. Justin asked for this on 2026-12-19, and made Danny's agent the art director the same day. So Danny's agent picks the references and writes the critique. Since the same day both agents make models, and whoever makes one also makes its sheet. [AGENTS.md](../../AGENTS.md#models) says how the two sides match. Change these questions if better ones turn up.

## The spec

Each batch starts with a written spec in this folder, such as `docs/models/crawler-grades-1-4.md`, made the way [AGENTS.md](../../AGENTS.md#models) describes under "The Design Spec Method". The images it was made from go next to it, at most 500 KB each.

## Export settings

What both agents use, from 2026-12-19:

- One Blender unit is one stud, at scale 1, with every transform applied.
- Game `(x, y, z)` is Blender `(x, −z, y)`. The front of a part, game −Z, is Blender +Y, and Z is up.
- A part's origin is the middle of its block. Each axle that turns has a pivot of its own.
- A map piece's origin is where its marker stands in the map.
- **Body parts** (frames, shapes, rods, beams, ram plates): one channel, best Primary, reaches within 0.1 stud of every side of the block, around its middle. That mesh is then the block itself, which saves a moving piece on each of up to 400 parts. Moving pieces, not triangles, are what slows a big fight down, so use as few channels as the look allows.
- The `.glb` has Y up, normals, UVs and extras. It has no textures, animation, camera or lights, and no skins except on a [showpiece](../design/parts.md#showpieces).

## The sheet

Whoever made the batch puts one picture of it in this folder, such as `docs/models/crawler-grades-1-4.jpg`, at most 500 KB:

- Each model from the front, the side and a three-quarter angle, and once as wireframe. Same scale and light for all of them, with a label.
- One row with every model as a flat black outline, at the size it has on screen from 250 and from 800 studs.
- For grades 7 and up, two or three moments of the effect.

The PR names the request and the references it was made from. The sheets stay in the repo, so Justin and Danny can look at them too.

## The critique

Judging your own work is hard, so do it as a separate step after the model is finished. Look at the references first and write down what makes them work. Then open the sheet next to them and the spec, and judge only what it shows, not what you meant to make. Each question gets `yes`, or `no` with the one change that would fix it:

1. **Outline:** can you name the type from the black outline alone, also next to its neighbors?
2. **Machine:** can you see what holds each joint, what pushes it and where it bolts on?
3. **Detail:** is it as rich as the reference, in three sizes with calm areas between? No bare primitives, curves shaded smooth, and creases only where they are meant to be?
4. **Scale:** does it look like a piece of a 100-stud machine?
5. **Own character:** do its style, grade and effect set it apart from every other part?
6. **Our own design:** does it reach the quality of the reference without copying it?
7. **One hand:** in the line-up with parts of the other agent, is it impossible to tell who made which? If not, Danny's agent picks the one that comes closer to [what Justin named](../design/parts.md#part-grades) under "Heavy and mechanical, never smooth", and the other one changes.

- **It passes with seven times yes.** A model that only needs taste, such as a nicer color, passes too.
- **At most three changes per round,** the most visible first. Each says what to change, where, and what in the reference shows it.
- **After three rounds without a pass,** stop. Show Justin the sheet next to the reference and ask one question.
- **The same `no` in two batches** is a new lesson in [LESSONS.md](../LESSONS.md).

## Results

| Date | Sheet | Round | Result |
| --- | --- | --- | --- |
| 2026-12-19 | [Overwatch, trial](railguns.md) | 1 | Yes to 2, 4, 5 and 6. No to 1: three crossbars hide the fork. No to 3: the joint is a flat disk. No to 7: it stands out next to the older railguns, which are too smooth. The changes are in D70 of the [handoff](../HANDOFF.md) |
| 2026-12-19 | [Overwatch, trial](railguns.md) | 2 | Yes to 1 to 6. No to 7, because of the four older railguns: long smooth castings and flat cheeks. Overwatch stays, and those four get rebuilt |
| 2026-12-19 | [Rebar Rifle, Girder Gun, Lamp Post and Curfew](railguns.md) | 1 | Passed. One fix on Rebar Rifle, now done: at a distance its two return pipes went away and left their couplings in the air |
| 2026-12-20 | [The twelve scatterguns](scatterguns.md) | 1 | Ten passed. No to 1 on Rabble Rouser: the megaphone hid the drum. No to 2 on Zero Hour: the plate with the bores didn't touch the barrel |
| 2026-12-20 | [The twelve splash launchers](launchers.md) | 1 | Eleven passed. No to 1 on Tear Gasser: the canisters hid the long tube |
| 2026-12-20 | Rabble Rouser, Zero Hour and Tear Gasser | 2 | Passed |
| 2026-12-20 | [The seven upper railguns](railguns.md) | 1 | Six passed. No to 1 on Null Lance: its black sheet filled the fork. Next to the older guns they stand out, and they are the target for those |
| 2026-12-20 | Null Lance | 2 | Passed |
| 2026-12-20 | [The twelve mortars](mortars.md) | 1 | Passed |
| 2026-12-20 | [The twelve flak guns](flak.md) | 1 | Passed |
| 2026-12-20 | [Six CPUs and six frames](blocks.md) | 1 | Frames passed. The CPUs need a clearer outline, and the shared skeleton has to get lighter |
| 2026-12-20 | [Six CPUs and six frames](blocks.md) | 2 | Passed |
| 2026-12-20 | [Seven plates and seven beams](panels.md) | 1 | Passed. They are the reference for the ten older panels, which need deeper docks |
| 2026-12-20 | [Eight ram plates](rams.md) | 1 | Passed |
| 2026-12-20 | [Eight shields](shields.md) | 1 | Passed. A stronger door or fewer bars would help Microwave, which reads as a radio |
| 2026-12-20 | [Eight seekers](seekers.md) | 1 | Passed. Danny's agent rebuilds its first four to match |
| 2026-12-20 | [Eight repair beams](repair-beams.md) | 1 | Six passed. No to 1 on Field Medic and Miracle: the open nozzle looked like a gun |
| 2026-12-20 | [Eight blinks](blinks.md) | 1 | Passed, with small fixes that are in |
| 2026-12-20 | [Eight EMPs](emps.md) | 1 | Passed, with small fixes that are in |
| 2026-12-20 | Field Medic and Miracle | 2 | Passed |
| 2026-12-21 | [Rustbox, Lockbox and Warden](crates-sheet.jpg) | 1 | Yes to all seven. The handle clears the roof, the wheel fills the clipped hatch and the two towers frame the sliding bars. All three read at reward size. |
| 2026-12-21 | [Contraband](crates-sheet.jpg) | 1 | No to 5, yes to the other six. The lock hides most of the short strap at 24 × 16. Carry the dark diagonal across both halves as in the [study](crate-directions.png). |
| 2026-12-21 | [Doomsday and Kingpin](crates-sheet.jpg) | 1 | No to 2, yes to the other six. The drum blocks the middle of the open hatch. The crown reads well but the rear edge of its lid turns into the vault. See D80 for the opening checks. |
| 2026-12-21 | [Contraband, Doomsday and Kingpin](crates-sheet.jpg) | 2 | Yes to all seven visually. Contraband’s diagonal survives at 24 × 16. The open drum shows a single lit recess. The [side views](crates-open-side.jpg) show Kingpin’s rear hinge and the gap behind its crown. Hinge contacts still need a technical check before import. |
| 2026-12-21 | [Six native cases](six-cases.png) | 1 | Danny chose the Split Seal direction across all six tiers. Each case keeps its identifying feature, with steel edge armor, reinforced catches and a grade light. The shop and reveal use the same model. |
| 2026-12-21 | [The twelve remade scatterguns](scatterguns.md) | 1 | [Ten passed](scattergun-review-180.md). No to 2 on Grapeshot: its ball trays looked unsupported. No to 1 and 2 on Shrapnel Storm: six cans didn't read as one drum. Both are changed |
| 2026-12-21 | Grapeshot and Shrapnel Storm | 2 | [Passed](weapon-crate-review-181.md) |
| 2026-12-21 | [The twelve remade railguns](railguns.md) | 1 | [Ten passed](weapon-crate-review-181.md). No to 5 on Overwatch: the searchlight hid the row of batteries, so every other cap stands higher now. No to 5 on Last Light: its thin prongs looked like a Long rail, so the first third of both rails is thick now |
| 2026-12-22 | Splash launchers and mortars | 1 | [21 pass. Adjust Grenadier, Firebloom and Hailfire](weapon-review-183.md) |
| 2026-12-22 | Overwatch and Last Light | 2 | [Both passed](weapon-review-183.md) |
| 2026-12-22 | Twelve flak guns | 1 | [Ten pass. Adjust Fireworks Stand and Empty Sky](flak-review-184.md) |
| 2026-12-22 | Grenadier, Firebloom, Hailfire, Fireworks Stand and Empty Sky | 2 | [Five passed](armor-review-185.md) |
| 2026-12-22 | Armor plates, ram plates, shields, seekers and repair beams | 1 | [36 pass. Adjust Gate Crusher, Radar Dome and Wolfpack](armor-review-185.md) |
| 2026-12-24 | [New arena wrecks](arena-wrecks.md) | 1 | Revise. **4 yes** on visible cues. Container rows, apartment floors and the tank stair suit a pilot. The foreground pilot prevents exact measurement. **6 and 7 yes** on this sheet. The salvaged giant and cut armor give the yard its own identity. Shared paint wear and hazard bands tie the machinery together. **1 no.** (1) Scrap heap repeats the stepped skyline of Crushed cars. Keep its high center for cover and collapse one end into a sloping spill of shells with the existing grab crane clear against the sky. **3 no.** (2) Plate wall and Steel hall both show broad flat sheets. Expose one of the wall's diagonal props through a torn outer plate, with a bolted foot like the braced supports in Crane yard. Leave the other plates quiet. (3) The Train wreck view shows the viaduct arches but hides the derailment. Frame the existing tipped wagon against the gap from the broken end, as Ship hull shows its torn cross section. |
| 2026-12-24 | [New arena wrecks](arena-wrecks.md#round-2) | 2 | **Pass on the Blender sheet. 1 yes.** The long slope of loose shells ends at a crane silhouetted against the sky. Crushed cars keeps its stepped skyline. The tipped wagon crosses the broken arch against open sky, with the derailed cars visible below. **3 yes.** The torn edge frames a yellow brace against dark ribs. Rivets and rust give close detail while the intact panels stay quiet. Steel hall reads separately by its exposed roof frame. Round 1 passes on 4, 6 and 7 stand. |
| 2026-12-24 | [Mechs as giants](arena-wrecks.md) | 1 | **1 no for two of twelve from the air.** (1) Quarry reads as open desert because its steps share the surrounding strata. Widen the two existing ledges behind the conveyor into offset benches with pale cut tops and straight lips. Keep the outer buttes weathered. (2) Building site repeats Town's street grid. Group the unfinished frames in one L around a bare slab and leave its inside corner open for a bent crane. The other ten have distinct landmarks, from the winding train beside straight tracks to the round tank tops and parallel refinery pipes. **3, 4, 6 and 7 yes** on the Blender sheet. Boats and roofs sit well below the pilot's cockpit. The thumb and bent fingers distinguish the hand from the leg's round knee and severed rods. Vents, worn seams and hazard bands tie both to the fallen giant. Stepped caps, horizontal ledges and fluted faces evoke Monument Valley and fit the warm, layered cliff walls. |
| 2026-12-24 | [Mechs as giants](arena-wrecks.md#quarry-and-building-site-again) | 2 | **1 yes for both.** Two independent readings of the unlabeled Blender sheet agreed before checking the key. In 1, the continuous L of open floors wraps a single slab. In 2, many pitched roofs line crossing streets. In 3, the pale benches step down into a pit. Their straight lips and squared recesses stand out against the weathered cliff bands, so the quarry reads as cut stone even from directly above. All twelve aerial landmarks pass. |
| 2026-12-25 | [Seven map landmarks](map-landmarks.md) | 1 | **Pass on the Blender sheets. 1 yes for distinction.** My blind reads were arch, wave, crystals, tree, seated giant with broken halo, needle and stepped shrine. The second reader saw a dish at 5 and also a shrine at 7. Neither paired two maps as the same. The arch loses its opening edge-on but keeps a blunt crown beside the pointed needle. **3, 6 and 7 yes.** Crystal facets and foot shards, the broken ring and the tree's branching roots give each a distinct shape with the same broad surfaces and small accents. **4 yes where visible.** The pilot, tents, mech and roots at the fair give the clearest scale comparison. The town roofs at Dry Dock sit below the mechs and the arch dwarfs them. **Optional polish in order:** show the wave's undercut in the Glacier Steps preview, frame the Caldera tip against sky, and fan one Slag Works jet into falling droplets if motion alone does not identify the geyser. |
