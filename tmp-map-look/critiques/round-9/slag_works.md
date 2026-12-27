# Slag Works: critique

Judged from the 11 pictures in `pictures/` (1600 x 900; boxes are x0,y0 - x1,y1), against `refs/` and `robocraft/`. Mechs and the editor pointer are not judged. Stud values below are proposals; pictures cannot measure studs exactly.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | **4** | Large fields of neutral grey noise (about 1-2% saturation), hard-edged blotches, no tracks or roads that read, sparse tufts and tiny trees. |
| 2 | Rocks and cliffs | **5** | Good big silhouettes, but repeated stacked-block modules, painted-on yellow rectangles and a second, smooth clay style on the geyser. |
| 3 | Buildings and small things | **5** | The town reads well as a village; car stacks and container heaps turn into coloured noise, and the other groups are tiny sets on bare ground. |
| 4 | Wrecks and landmarks | **4** | The geyser is a strong idea but its acid looks like green tape; the dead mech does not read as a robot and sits in a hole. |
| 5 | Color and light | **5** | Grey, olive and one clipping neon green; flat light, muddy shade, no depth haze. |
| 6 | Lifts, steel walls, stadium | **6** | Lift deck and stands are good; the steel wall is a blank slab and the crowd is a flat dot pattern. |
| 7 | Readability in play | **6** | Signs tell where to go at once; the signs do the work that the ground and the shapes do not. |
| 8 | Composition from the air | **5** | Clear centre and canals, then an even speckle of rock with the places lost in it, on a blank outer plane. |

## Findings, worst first

### 1. Acid is a flat neon sheet with a solid polygon rim (A for the colour and rim, M for a surface picture)
- **Where:** `place` 0,730 - 720,900; `landmark` 215,725 - 1545,900; `air` 595,240 - 1190,830.
- **Player sees:** at their feet in `place`, a band of one flat yellow-green with no shading, straight-edged and jagged, like a missing texture. In `landmark` and `air` the acid is a flat carpet with a faint tile pattern. Its saturation is 70-85% at 77% brightness, next to ground of 1%.
- **References:** water and hazards have a dark depth, a soft wet shore, reflections and a light source colour that falls on the banks (`cx-06`, `bl3-03`, `wrf-05`).
- **Change:** remove the solid rim, or make it 4-6 studs of foam broken into patches at 40-60% opacity. Deep colour at about 40-45% brightness in the middle, bright only in the outer 10-20 studs and in 10-15% of the surface as veins and bubbles. Add a 15-25 stud band of dark wet stain on the bank, and slow movement.

### 2. Ground is one grey noise with camouflage blotches (A for blotches and tint, M for textures and decals)
- **Where:** `place` 0,590 - 720,850 (blotches); `lift4` 640,390 - 900,520 (dark squarish patches); `lift0` 0,350 - 720,700 and `lift8` 0,370 - 900,580 (empty grey).
- **Player sees:** tan and charcoal shapes with crisp pixel-step edges, not soil. Elsewhere hundreds of studs of the same grey. No footprint trail, rut or road leads anywhere that can be read at normal size.
- **References:** `wf-04`, `wot-07` and `rc04` have worn tracks, gravel, grass edges and soft transitions, with something to look at in every part of the frame.
- **Change:** blend every material edge over 8-16 studs. Give the ground three values at least 15% apart (dark slag, mid ash, warm rust-brown dust) in patches of 150-400 studs, and 8-15% saturation in place of 1-2%. Add ruts 20-30 studs wide between the places, mech footprints 25-30 studs long in chains, and scrap and cracked-crust decals so that no 200 x 200 stud square is bare.

### 3. Rock carries flat yellow rectangles (A)
- **Where:** `lift20` 0,130 - 260,450; `lift24` 0,240 - 340,620 and 1130,310 - 1420,370; `lift4` 80,250 - 320,330.
- **Player sees:** pale yellow and cream blocks that stop and start at the edge of each stone, like sticky tape or a wrong texture. Green-olive bands circle the stacks the same way.
- **References:** strata run unbroken through the whole cliff, with soft, uneven edges (`wot-00`, `wrf-03`, `rage-05`).
- **Change:** drive strata from world height, not per stone, so a band crosses neighbouring stones at the same level. Cut the contrast with the grey to about a third, blur the edges over 4-8 studs, and keep strong yellow sulphur only within about 150 studs of the acid and on ledges.

### 4. The geyser's acid is stuck-on ribbon and green boxes (M)
- **Where:** `landmark` 610,200 - 985,560; `lift28` 610,110 - 830,360; `lift12` 750,190 - 830,335.
- **Player sees:** the thing in the middle has stripes of unlit green with black sides, constant width, ending in square blocks on the terraces. The spires are smooth lumps like modelling clay, unlike the faceted rock around them.
- **References:** flows widen, pool, splash and light the rock beside them (`wrf-03`, `rage-01`).
- **Change:** new flow meshes that lie in carved gullies, widening from about 6 studs at the vent to 25-35 at the foot, with rounded falls, a scrolling texture, a pool on each terrace, splash mist at each drop and a green glow on rock within 30 studs. Rebuild the spires with the same broken-rock facets as the cliffs, plus crusted vent rims.

### 5. The dead mech does not read as a dead mech (M)
- **Where:** `lift0` 650,310 - 855,455.
- **Player sees:** an orange and grey heap with rows of small windows, like a toppled building or factory, cut off by a smooth-edged pit. No head, hand, leg or torso to recognize, although a robot is the story of this yard.
- **References:** a giant machine reads from its outline before its detail (`mw5-05`, `ac6-08`).
- **Change:** at least three recognizable pieces outside the ground: a head with dead eyes (about 40 studs), a hand with fingers (50-60 studs) and a bent knee or shoulder, spread over 250-350 studs. Remove window rows from robot surfaces. Replace the smooth pit edge with a raised rim of thrown-up earth and debris and a drag furrow.

### 6. Light is flat, shade is muddy, distance does not fade (A)
- **Where:** `lift16` 0,0 - 440,520; `landmark` 0,460 - 1340,760 (shaded rock about 28% brightness, dull green); `lift12` 0,230 - 1600,420 (far stands as crisp as near rocks).
- **Player sees:** lit faces and ground wash into one pale grey-green, shaded faces go dark olive, and a cliff far off has the same contrast as one close by. Bright, but not festive: the cheer is all in signs and stands.
- **References:** warm key against cool shadow and clear near-to-far layers, also in bright scenes (`wot-00`, `wot-08`, `r8`, `sl-11`).
- **Change:** keep the bright sky. Warm the sun (about 255,236,205), make ambient a cool blue-grey that keeps shaded rock at 38-45% brightness, lower the sun to 30-40 degrees so shapes throw visible shadows, and add haze that reaches about 30-40% blend toward sky colour at 6,000 studs and 50% at the stadium.

### 7. Car stacks and container heaps turn into noise (M, partly A)
- **Where:** `lift16` 480,295 - 1015,430; `lift20` 740,335 - 1040,430.
- **Player sees:** grainy towers like coloured static, which will shimmer in motion, and a pile of confetti sticks. Single cars or containers can barely be picked out.
- **References:** piles are built from readable objects with dark gaps and a few big shapes (`cx-05`, `wf-00`).
- **Change:** a simpler far version of each stack with 5-8 car layers per tower as distinct slabs, one base colour per car from 3-4 muted rust hues, dark gaps between layers, and 2-3 crushed large shapes per tower. In the heaps, align 60-70% of containers in stacks and rows and let only the rest lie askew.

### 8. Small-thing groups are tiny sets on bare ground (A)
- **Where:** `lift0` 290,390 - 540,495; `lift12` 905,420 - 1055,525; `air` 470,640 - 660,760 (refinery ground is a plain grid).
- **Player sees:** a handful of huts, tanks or chimneys on the open plain, with no yard, fence, road or litter. They look like dropped toys, not a place a mech has walked through.
- **References:** `mw5-00` and `bl3-04` surround structures with paving, pipes, fences and clutter so they belong to the ground.
- **Change:** give each group a ground patch 1.5-2 times its footprint (paving, stain, gravel), a road that leaves it, 3-4 times as many small props, and crushed pieces along one footprint trail through it.

### 9. Trees and tufts are a few copies sprinkled evenly (A for placing, M for variants)
- **Where:** `lift4` 460,450 - 660,560; `lift8` 840,320 - 1180,510; `lift16` 460,400 - 680,500.
- **Player sees:** the same small black stick tree in loose rows, and bright yellow tufts dotted about. They look planted on top of the slope.
- **References:** plants clump thickly at rock feet and hollows, with mixed sizes and dead wood on the ground (`wf-04`, `cx-02`).
- **Change:** 4-5 tree shapes (standing, snapped, fallen, stump) at 0.6-1.8 scale, clumps of 8-20 with 200-400 studs between clumps, a charred ground stain under each clump, tufts in dense mats along rock bases and at half the present saturation.

### 10. The steel wall is a blank slab (M)
- **Where:** `lift24` 1385,415 - 1600,530.
- **Player sees:** a dark blue-grey box with two thin seam lines, like an unfinished block, next to a finished lift deck.
- **References:** metal structures show ribs, frames, bolts and wear (`wrf-00`, `wrf-06`).
- **Change:** buttress ribs every 30-40 studs standing 3-5 studs out, a heavy top cap, bolted plate seams, a hazard stripe at the foot, and rust streaks and dents at mech height.

### 11. From the air the places disappear into an even speckle (A)
- **Where:** `air` 0,180 - 1600,900; blank outer plane `air` 0,40 - 260,330.
- **Player sees:** same-sized rock blobs all over, brown or grey smudges where the places are (only the sign says which), flat lift squares that stand out more than the places, and a plain grey-blue sheet outside the stadium with a ruler-straight edge to the sky. No player has this view, so it ranks low.
- **References:** `mb-03` and `mwc-07` show roads, districts and terrain that runs on to the horizon.
- **Change:** give each place a ground patch about 800-1,200 studs wide in a dark or warm tone with its colour line readable, join places and centre with roads 40-60 studs wide, clear rock back 200 studs around each place, and texture the outer plane with dunes or scrap and haze it into the sky.

### 12. Stadium crowd is a flat dot pattern (M)
- **Where:** `lift0` 0,160 - 500,310; `lift8` 0,120 - 360,300.
- **Player sees:** colourful stands, but up close each block is a repeated speckle in ruled rows, and the lower wall is a flat red strip with stuck-on ladders.
- **References:** big structures keep depth: tiers, overhangs, deep doorways (`ac6-10`, `wrf-00`).
- **Change:** step the tiers 8-12 studs each with a shaded gap, add aisles and a roof that casts shadow over the top third, vary crowd blocks, and recess the gates 10-15 studs.

## What each point needs for an 8

1. **Ground (4):** findings 2 and 9, plus soft dirt and rubble collars where rock, wrecks and buildings meet the ground.
2. **Rocks (5):** finding 3; at least 3 more cliff or pillar shapes so that the same pancake stack never appears twice in one view (mirroring, 0.7-1.4 scale and free rotation help); fallen boulders in three sizes at cliff feet; spires rebuilt in the cliff style (finding 4).
3. **Buildings and small things (5):** findings 7 and 8. In the town, add roof wear, soot and muted walls (about 20% less saturation in pastels), streets that show at normal size, and a few flattened and leaning houses along a footprint trail.
4. **Wrecks and landmarks (4):** findings 4 and 5, plus 2-3 mid-sized wrecks (crushed, 80-200 studs long) visible from every lift.
5. **Color and light (5):** findings 1 and 6, and one warm second ground and rock hue (rust or ochre) so that the arena is not only grey, olive and green.
6. **Lifts, walls, stadium (6):** findings 10 and 12.
7. **Readability (6):** make cover differ in value from the ground by at least 20%; give each place a landform or tall shape in its own colour that shows below the sign; merge or fade signs that stack up (`lift12` 1200,0 - 1590,215 and `lift16` 230,80 - 680,230); keep a sight line from every lift to at least one place (none shows clearly in `lift8` or `lift4` beyond a few small props).
8. **Air (5):** finding 11.
