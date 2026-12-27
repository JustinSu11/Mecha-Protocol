# Old Fairground: critique

Boxes are x0,y0,x1,y1 in pixels of the 1600x900 pictures. A = arrangement, color or light. M = new mesh or picture. All numbers under "change" are proposed targets.

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | **4** | Grainy mauve sand with hard-edged lilac and tan patches, very few plants, tracks barely readable; the meadow is missing. |
| 2 | Rocks and cliffs | **5** | Good silhouettes and height, but the texture smears and repeats, the shadow side turns olive, and low rocks look dropped on the ground. |
| 3 | Buildings and small things | **5** | Tents, sheds and containers are readable, but small, clone-like and set down with no ground work around them. |
| 4 | Wrecks and landmarks | **5** | The giant tree is a strong silhouette in a plain finish; the fist and the car stacks read as unfinished. |
| 5 | Color and light | **4** | Ground, rock and haze share one pale middle value; mauve plus olive looks muddy, not bright like a casino. |
| 6 | Lifts, steel walls, stadium | **7** | Lift decks are close to reference quality and the stands are colorful; the wall foot and the world beyond the rim are weak. |
| 7 | Readability in play | **6** | Rock cover and the tree read at once, but from the lift the places and the routes mostly do not; only the markers show them. |
| 8 | Composition from the air | **5** | A clear center and rim, then evenly sprinkled rocks and identical pads with no routes or regions. |

## Findings, worst first

**1. The meadow is bare, tinted sand** (M + A). lift0 0,420,1600,750; lift12 0,400,1600,700; lift24 0,330,1000,750; landmark 0,650,1600,900.
Player sees: a mauve noise carpet (about #aa869a to #b69b96) with sharp-edged blotches and a few small tufts. No grass anywhere.
References: wf-04, cx-08 and rc07 layer grass clumps, stones, ruts and worn earth; the ground has three or more readable materials.
Change: add a lavender grass or flower cover (tufts 3–8 studs high, decorative only) over 50–60% of the meadow, in drifts 100–400 studs wide with thinner edges; blend patch borders over 20–40 studs; dirt tracks 40–60 studs wide between lift, places and tree; mech footprints 3x darker in contrast than the faint ovals at lift0 340,520,450,560.

**2. No value or color structure** (A). All lift pictures, landmark.
Player sees: pale tan rock, pale mauve ground and pale cyan sky blending; median brightness (rows 40–95% of the frame) is 137–154 of 255 in the five views measured. Shadowed rock goes olive (#92866a), which fights the mauve.
References: rc07 and sl-11 keep near-white highlights against dark darks and saturated greens or oranges (their spread 5th–95th percentile is 230 levels; these pictures' is 133–155).
Change: ground 20–25% darker and more saturated toward true lavender-violet (e.g. #8f6fb8 in the grass areas, tan paths left light); shadow-side rock warm brown-violet (e.g. #8a6d6a), not olive; raise sun-to-ambient contrast so shadow faces are about 40% darker than lit faces; deepen the sky top toward #4aa8e0.

**3. Rock surfaces smear and repeat** (M). lift0 90,0,560,390; lift28 1075,0,1600,380; lift4 800,60,1500,560; landmark 1060,260,1600,720.
Player sees: a soft mottled photo stretched over lumpy blocks; lift28's right cliff is a flat slab of identical bricks.
References: wot-02, wot-07 and rc00 show crisp strata, cracks and a distinct top material at the same screen size.
Change: texture repeat every 60–100 studs with a second detail layer at 10–20 studs; 3–4 horizontal strata bands 8–20 studs thick differing 15% in value; break lift28's face with 2–3 ledges 30–60 studs deep.

**4. Low rocks look like dropped decals** (A + M). lift8 215,420,690,620; lift24 1015,310,1600,740.
Player sees: a half-sunk crumpled patch of olive and cream with a hard outline on smooth sand.
References: wot-07 and rc00 ring every rock foot with scree, grass and a dirt blend.
Change: at each rock foot a 20–40 stud skirt of rubble (rocks 3–12 studs) and grass; ground color blended up the lowest 8 studs; remove or raise the lone low patches so each is either cover (50+ studs) or gravel.

**5. Water is a flat painted slab** (A + M). lift20 790,360,1580,590; lift12 395,365,675,395.
Player sees: a matte teal polygon with a straight diagonal two-tone seam and a hard edge.
References: cx-06 and cx-04 show reflections, ripples, a wet dark shore and plants at the edge.
Change: remove the second-shade seam; add reflectance and a ripple picture; a wet bank 15–30 studs wide, a shallow lighter rim, and reeds or stones on 40% of the shore.

**6. The plants are spiky cones** (M). place 180,620,700,900 and 850,420,1330,650; lift20 1430,590,1600,690.
Player sees: clumps of flat violet triangles, like crystals or spikes, all alike, carpeting the harbor.
References: cx-07, cx-08 and wot-03 use thin bent blades and flower heads with two or three tones.
Change: new tuft meshes or cards, 3 variants, curved blades, dark base to light tip, sizes varying 0.6–1.4x, tinted 30% toward the ground color.

**7. The car stacks and the fist read as broken assets** (M). lift8 1080,318,1360,465; lift16 1085,255,1260,385; lift20 1240,305,1350,355.
Player sees: a block of multicolored static where crushed cars should be; a hand made of plain grey boxes.
References: ac6-08, mw5-05 and wrf-06 give large machines panel gaps, pistons, rust and a few big color blocks.
Change: car stacks from car shapes with 2–4 stud gaps and an uneven top, one dominant color per car; fist with knuckle joints, pistons, cables, rust streaks and paint stripes, with 3 values instead of one grey.

**8. The old fair is nearly invisible** (A). landmark 555,575,970,615; lift0 815,385,1115,450; missing in most lift views.
Player sees: dot-sized tents and two tiny wheels under the tree; the arena reads as a desert quarry.
References: sl-11 and rc07 state the theme with dense, large, repeated shapes.
Change (within the size rules): 3x more fair groups, each 300–500 studs across, with tents to 50 studs, wheels to 50, masts with pennants and light strings to 80; a ring of groups around the tree, with most pieces over 30 studs high; crushed tents and footprints between.

**9. The harbor has no water and no ground of its own** (A). place 320,380,1270,660.
Player sees: ships and boats standing upright on dry pale ground among violet spikes, with faint tile patches under the containers.
References: sl-11 gives a place a paved floor with clear edges, stacked props and awnings.
Change: a basin of water or cracked dark mud under the ships, hulls sunk 15–30% and listing 8–25 degrees; solid quay paving darker than the meadow; no plants on the quay.

**10. The air view is uniform scatter** (A). air 0,180,1600,900; thin wavy ridge at 200,640,1560,790.
Player sees: similar rocks spaced like sprinkles, identical square pads, terraced stripes on slopes, one thin string of pale rock across the front, and places smaller than the rocks.
References: rc00, r8 and wrf-04 show connected ridges, valleys and lanes.
Change: merge rocks into 4–6 ridges of 1,500–3,000 studs with 400–600 stud passes; a path network from the rim to the places to the tree; each place's ground 1.5x wider with a distinct floor; turn the thin string into a ridge 100+ studs wide or remove it.

**11. Beyond the stadium is a void with pale pillars** (A). air 0,0,1600,190.
Player sees: grey-lavender emptiness and washed-out mushroom-shaped columns.
References: wot-00 and wot-07 close the horizon with layered mountains fading gradually.
Change: two overlapping rings of broad mesas (width at least 2x height) with ground under them, haze increasing with distance.

**12. Places are not identified by anything but markers** (A). lift12 560,0,1240,320; lift8 0,80,800,240.
Player sees: a cluster of floating icons and beams, several pointing behind rocks, and no visible destination.
References: rc01 and r8 make the objective itself a large shape in view.
Change: give each place a mast of 80 studs with a ring or banner in its color at 30+ studs wide, and keep at least 3 of them visible over cover from each lift.

## What each point needs for an 8

1. **Ground:** findings 1 and 4: grass cover 50–60%, soft borders, readable tracks and footprints, rubble skirts.
2. **Rocks:** findings 3 and 4: crisp two-scale texture with strata, no olive shadow, grounded feet, 3+ clearly different rock shapes per view.
3. **Buildings and small things:** findings 8 and 9: a floor under each group, clutter between objects, at least 3 color or shape variants of sheds and tents (the sheds at place 40,500,540,710 and 965,725,1335,900 are one copy), leaning and flattened ones, more and denser fair groups.
4. **Wrecks and landmarks:** finding 7, plus bark texture and smaller, layered leaf clusters on the tree (landmark 615,235,1048,600), which is now flat maroon ribbons with spike leaves.
5. **Color and light:** finding 2: brightness spread of 190+ levels, violet meadow against warm rock and light paths, no olive.
6. **Lifts, walls, stadium:** finding 11, and at the wall foot (lift24 0,240,380,370) add dirt build-up, scrapes and debris, with larger steel panel relief so the wall reads at distance.
7. **Readability:** findings 1 (paths), 2 (cover darker than ground) and 12.
8. **Air:** finding 10.
