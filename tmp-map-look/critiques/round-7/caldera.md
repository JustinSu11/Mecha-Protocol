# The Caldera: critique

Pixel boxes are x1,y1,x2,y2 in the 1600x900 pictures. A = arrangement, color or light. M = new mesh or picture.
Judged from still pictures, so flicker could not be checked. The numbers to change are proposals, judged by eye.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 5 | One mauve-gray grain almost everywhere, few plants, no tracks seen, lava and soil patches with cut-out edges |
| 2 | Rocks and cliffs | 6 | Big, strong silhouettes and good cover, but one gray rock with the same blocks and pale bars all over, soft up close |
| 3 | Buildings and small things | 5 | From a lift they are bright confetti on bare ground, and the car stacks turn into noise |
| 4 | Wrecks and landmarks | 6 | The lava needle is very good; the giant hands and fist are clean boxes that look set down, not wrecked |
| 5 | Color and light | 5 | Gray ground, gray rock and cyan sky, with near-black violet shadow shapes and flat neon lava |
| 6 | Lifts, steel walls and the stadium | 7 | Rich lift pad and a lively stadium; the wall is flat orange panels and the crowd is speckle |
| 7 | Readability in play | 6 | Signs and beams work well; the places themselves are mostly hidden, and several starts face an empty flat |
| 8 | Composition from the air | 5 | Clear center and ring of lifts, but the rest is gray rubble of one value where routes and places get lost |

## Findings, worst first

1. **Lava pools look like stickers** (M). `lift4` 950,495,1100,560; `lift8` 1230,465,1590,530; `air` 715,365,890,470; `landmark` 610,755,810,775.
   A player sees flat orange with a hard-edged yellow polygon or oval inside, ragged brown blots around it, and at the needle's foot a straight orange bar.
   References (`wrf-03`): lava lies in a channel with a rock lip, has a crust with bright cracks and lights the rock beside it.
   Change: sink each pool 6-10 studs under a rock rim of 8-15 studs; a lava picture with dark crust on about 40% of it and no flat center shape; glow that reaches 40-60 studs onto the ground.

2. **The ground is one gray carpet** (M for the pictures, A for where they go). `lift20` 0,400,1600,620; `lift24` 0,350,1600,600; `lift8` 0,370,1600,570.
   The same fine mauve grain runs from wall to wall. Grass tufts and dead twigs are a few pixels high. I see no footprints or tracks.
   References (`wot-07`, `r8`): paths, gravel, slabs and growth change every few dozen meters, and ruts lead the eye.
   Change: at least 3 ground types that differ by 20% or more in brightness (black cooled lava with ropes and cracks, pale ash, rusty scrap soil), in patches of 200-600 studs with soft 20-40 stud borders; mech footprint trails 30-50 studs wide from each lift to the nearest places; 3 times as many rock clusters, 5-20 studs high.

3. **Shadows and soil patches are near-black cut-outs** (A). `lift0` 0,300,320,420; `lift28` 440,470,850,580; `lift16` 0,440,330,900; `lift4` 195,370,400,480.
   A player sees violet-black jagged blots that read as holes, oil or a missing picture. In `lift16` the whole pad falls almost black around the mech.
   References (`wot-07`): shadow keeps the ground texture and is neutral.
   Change: lift shadow brightness to about 45-55% of the lit ground (raise the outdoor ambient), take the violet out, and feather the edges of the dark ground patches by 10-20 studs.

4. **All rock is the same rock** (M). `lift8` 370,40,1600,480; `lift28` 0,0,1600,480; `air` 0,150,1600,900.
   Every cliff has the same gray, the same stacked blocks and short pale bars that repeat like painted stripes. The brief's dark lava rock and gray ash do not separate.
   References (`wot-07`, `rc00`): long strata or flutes, a darker foot, a different cap, scree where cliff meets ground.
   Change: a second rock family (black basalt columns, 80-150 studs) on about 30% of the cliffs; continuous ash caps only on flat tops and no pale bars on vertical faces; scree skirts 20-40 studs high along cliff feet.

5. **The rock beside some lifts is a soft, dark slab** (M). `lift28` 0,120,550,800; `lift16` 0,60,400,750; `lift12` 0,330,420,800.
   A third of the screen is a smeared gray picture on a smooth wedge or round lumps.
   References (`ac6`, `wot-03`): near rock has cracks, chips and sharp ledges.
   Change: a finer second detail picture repeating every 8-12 studs, chipped edges and loose stones on rocks within 400 studs of a lift, and light on those faces at 40% or more of the sunlit ones.

6. **The dead giants look like toy blocks put on stands** (M). `lift4` 395,225,625,440; `lift8` 425,265,555,375 and 765,310,850,385.
   Flat clean teal boxes with square fingers, upright on a collar or hazard-striped base. They do not look torn off or half buried.
   References (`mw5-05`, `cx-03`): layered plates, cables, rust, broken ends, soot and smoke.
   Change: tilt 15-35 degrees and bury 15-25%; torn stumps with hanging cables; 3 or more plate layers per face; rust and soot over about 30%; a ring of rubble and a crater rim.

7. **Little towns are scattered confetti** (A). `lift4` 255,455,660,530; `lift28` 940,420,1580,620; `place` 730,380,1090,520.
   Tiny bright houses, cars and containers lie loose in single file on gray soil, with no street under them.
   References (`sl-11`, `mw5-00`): dense blocks on a paved plot with roads and walls.
   Change: give each group a dark street or yard picture reaching 40 studs past it, pack the buildings with gaps under 15 studs in 2-3 rows, lower the saturation of small houses and containers by about 25%, and add footprints with flattened houses through them.

8. **Car stacks read as stacks of chips** (M). `lift16` 910,285,1600,490; `lift24` 1270,280,1600,470.
   Speckled pillars with no visible car; they shimmer as noise and look taller than cover needs to.
   References (`wf-05`, the car heap behind it): you can tell each car by roof, window and wheel.
   Change: a near stack mesh with car shapes that read (dark windows, wheels, 4-5 clear paint colors in larger blocks), gaps of shadow between layers, tilted and uneven columns, and a heap foot.

9. **The volcano has no air of its own** (A). `landmark`, `lift0`, `lift12`.
   The needle glows, but there is no smoke, ash, embers or heat color around it; rock and ground near lava stay cold gray. The sky stays bright, as the owner wants.
   References (`wrf-03`, `mw5-02`): dust layers and warm light give depth.
   Change: a pale ash plume from the needle 800 studs or more high, embers at each pool, a warm ground glow out to 300 studs from the needle, and light warm haze that fades far cliffs by about 25%.

10. **The air view is gray rubble with flat rugs** (A). `air` 100,150,1500,900; place patches 1040,470,1170,560 and 1180,690,1370,800.
    Ridges, ground and shadows share one value, so routes do not show. Two places are pale round blots and the lifts are identical pale squares.
    References (`rc00`, `mwc-07`): roads and ground color draw the routes, landmarks stand out by shape.
    Change: routes 120-200 studs wide in a clearly paler ash from the lifts through the places to the center; ground 25% lighter or darker than the rock; break each place patch with 100-stud soft edges, streets and a 80-stud mast or chimney group.

11. **Starts that show nothing to do** (A). `lift20` 0,380,1100,620; `lift24` 0,350,1600,600; `lift0` 0,350,1600,580.
    Hundreds of studs of bare flat with no cover, and the next place is hidden behind rock or too small to see.
    References (`r8`): the goal and the way to it are visible from the start.
    Change: from each lift put 2-3 cover pieces 80-150 studs high at 400-900 studs, and a path or gap that shows part of one place with its colored ring.

12. **The stadium wall is flat** (M). `lift24` 0,260,640,390; `lift8` 0,290,380,355.
    One orange panel repeats, and the crowd is uniform speckle.
    References (`rc02`, `wrf-00`): steel with depth, ribs and lamps.
    Change: a buttress 10 studs deep every 200 studs, a shaded ledge and lamps at the top of the wall, scratches and dents, and the crowd in larger color blocks with dark aisles.

## What has to change for an 8

- **Ground (5):** findings 1, 2 and 3.
- **Rocks and cliffs (6):** findings 4 and 5.
- **Buildings and small things (5):** findings 7 and 8, and `place` 100,370,600,700: replace the clean square floor slabs with broken, dirty ones with irregular edges.
- **Wrecks and landmarks (6):** finding 6, and smoke, embers and a real rock rim at the needle (findings 1 and 9).
- **Color and light (5):** findings 3 and 9, plus the ground brightness steps of finding 2.
- **Lifts, walls, stadium (7):** finding 12, and keep the pad lit when it stands in shade (`lift16` 140,570,1400,900).
- **Readability (6):** findings 11 and 2 (trails), with places that show above the small clutter.
- **From the air (5):** finding 10, and findings 2 and 4 for contrast between ground, two rocks and routes.
