# Critique: Glacier Steps

Judged from the 11 pictures in `pictures/` (1600x900) against `refs/` and `robocraft/`. Pixel boxes are x1,y1,x2,y2. A = arrangement, color or light. M = new mesh or picture. The numbers are targets I propose, not measured limits.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 5 | Large stretches of near-flat white with small pale chips and no tracks. Ice patches look like decals. The trees are good, but they are the only plant. |
| 2 | Rocks and cliffs | 5 | Strong silhouettes from afar, but up close the same square column blocks repeat, and painted horizontal bands run straight across them. |
| 3 | Buildings and small things | 6 | The town reads well and is charming. Outside it, the camps are thin lines of tiny huts with no ground under them, and the car stacks are noise. |
| 4 | Wrecks and landmarks | 5 | The wave has a great outline but a flat, smooth, striped inside. The wrecks are plain tan blocks. |
| 5 | Color and light | 5 | Sky, snow and ice are all pale cyan-white and merge. The shaded side turns navy and swallows the mech. |
| 6 | Lifts, steel walls, stadium | 7 | The pad and the stadium are the best work here. The crowd is flat speckle and the pad goes black in shadow. |
| 7 | Readability in play | 6 | Signs and beams say where places are. White on white hides slopes, ledges and cover, and many signs crowd together. |
| 8 | Composition from the air | 5 | Lanes and a center exist, but it reads as one even spread of blue lumps, with floating-looking rocks outside the bowl. |

## Findings, worst first

1. **[A/M] Painted bands across the cliffs.** `lift28` 0,250,1600,450 (worst 560,330,1100,420 and 1380,420,1580,560). Also `lift12` 960,180,1600,330. The player sees a ruler-straight navy stripe and paler stripes running over separate blocks, with a toothed edge. It looks like a texture error. References (`rc00`, `wot-02`): strata follow each rock's shape, breaks and tilt, with soft edges. Change: cut band contrast to at most 10% brightness (now about 30%), wobble the band height by 15 to 30 studs, and break it at block edges.
2. **[M] The wave is smooth and flat inside.** `landmark` 610,0,1035,520. A flat navy bowl with evenly spaced thin pale lines and hard-stepped color zones, under a low-poly white lip. It looks like a cartoon prop beside textured rock. `rc06` and `wot-06`: snow and ice with grain, shade gradients and broken edges. Change: add an ice picture with cracks and streaks (one tile about 100 studs), a smooth gradient from the dark root to a lighter, greener thin lip in place of the 3 hard zones, vary the line spacing and width by 2x to 3x, add 20 to 40 ice blocks and spray shapes of 20 to 80 studs along lip and foot.
3. **[A/M] Things in the wave's mouth hang in the air.** `landmark` 700,470,840,525. A tan, untextured, flat-bottomed cap and a blue-grey block with daylight or wave visible under them. They read as floating placeholders. Change: remove them, or sink them at least 10 studs into the snow and give the cap the textured wreck or rock material.
4. **[A] Snow is one white sheet.** `lift4` 830,330,1600,600; `lift0` 750,400,1150,570; `place` 0,620,700,900. A slope has no visible steepness, only soft blue blotches, and the near ground in `place` is uniform grain (mean brightness 216 of 255). `wot-06`, `cx-05`: drifts, ruts, exposed rock, grass tufts and clear sun and shade sides. Change: lower flat snow to about 200 to 210, tint slopes steeper than 20 degrees 10 to 15% bluer and darker, show bare blue ice or rock on about 15 to 20% of the open ground in patches of 100 to 400 studs, and add dead grass or shrubs 8 to 20 studs high in clusters of 10 to 30 at rock feet.
5. **[A/M] No tracks of mechs.** `place` 280,380,1180,640; `lift0` to `lift28` open ground. Snow that should show every step is untouched, and the pale blue puddle shapes (`place` 0,620,420,900) look like decals, not footprints or ice. `arena-scale.md` rule 5 asks for footprints through the streets; `rc00` and `wot-07` show worn paths. Change: lay footprint trails (prints about 20x30 studs, stride 60 to 80) between places and through the town, with flattened houses inside them, and give the ice patches a sharper, glossy dark-blue material.
6. **[A] Shade turns everything navy and black.** `lift12` 0,200,1600,900; `lift16` 350,560,1250,900. The mech and pad nearly vanish (mean brightness 42 to 55, against 101 on the sunlit pad in `lift0`). `rc01`, `rc06`: dark, but the machines and the floor stay clear. Change: raise ambient fill so shaded surfaces are 1.5x to 1.8x brighter, and make it less saturated blue.
7. **[A] Sky, snow and far ice merge.** `lift4` 600,80,1100,400; `place` 250,120,1400,380. The sky is a light cyan of about the same value as the rock, so ridge lines fade. `wot-02`, `wot-07`, `r8` have a deeper blue top, cloud shapes and a warm sun against cool shade. Change: deepen the zenith by about 25% (it can stay bright), add larger white clouds, warm the sunlight slightly and keep shade cool.
8. **[M] Wrecks are tan toy blocks.** `landmark` 0,600,400,880; `lift0` 690,325,800,400; `lift20` 815,315,930,410. Flat beige panels, the same model posed several times, no scorch, snow or torn metal. `mw5-09`, `ac6-08`: dense parts, dark joints, damage. Change: darker worn metal in 3 tones, black burn patches on 20 to 30%, snow caps on top faces, exposed frame, cables and torn plates, and at least 2 more wreck shapes, sunk in craters with debris.
9. **[M] Car stacks read as gravel towers.** `lift0` 0,290,570,435; `lift24` 180,265,545,465. Columns of brown-grey speckle; no car is recognisable at play distance. `wf-07`, `wot` scrap reads by large shapes and color. Change: fewer, larger crushed cars per stack (12.9 studs long, as the size table says), 4 to 5 clear paint colors as whole blocks, snow on every few layers, and leaning or spilled cars at the foot.
10. **[A] Camps look like dropped litter.** `lift0` 0,460,710,640 and 1060,430,1260,490; `lift16` 450,400,930,500; `lift24` 540,450,810,515. Thin rows of tiny huts, pipes and poles on bare snow. `cx-05`: a compact yard with tanks, walls and ground around it. Change: pull each camp into a tight group, at least 3 rows deep, with 2 to 3 taller masts or tanks up to the size limit, a darkened trampled ground patch and fences. No object needs to get bigger.
11. **[M] Rock is one block kit.** `lift12` 620,100,1600,640; `landmark` 750,130,1600,770; `lift28` 0,250,1600,560. Rows of near-equal upright blocks, like stacked masonry. `wot-02`, `rc00`: big faces, deep cracks, overhangs, scree. Change: add 3 or 4 shapes (a broad slab face 150 to 300 studs wide, a deep crevice, an overhang with icicles, a sloped scree foot), and vary block size by 3x.
12. **[A] Air view: even lumps and rocks in a void.** `air` 0,0,1600,900, outside rocks 180,30,1600,240. Inside, similar blue outcrops and grey lift squares spread evenly, and the wave is small and pale. Outside the stadium, rocks and small clumps sit on a flat grey plane with no base and look like they float. `r8` shows continuous hills to the horizon. Change: hide the feet of the outer rocks with a snow plain or mountain ring and remove the small detached clumps (about 215,140,250,160); clear a plain ring 500 to 800 studs wide around the wave and put a darker ice floor in it.

## What has to change for an 8

- **Ground (5):** findings 4 and 5. Value and material patches, slope tint, a second kind of plant, footprint trails, ice that looks like ice. Also check the flat dark fallen-tree shape at `lift24` 240,490,295,515: give it volume or remove it.
- **Rocks and cliffs (5):** findings 1 and 11.
- **Buildings and small things (6):** findings 9 and 10, plus trampled ground and streets under each group, and more broken houses in the town.
- **Wrecks and landmarks (5):** findings 2, 3 and 8.
- **Color and light (5):** findings 6 and 7, and finding 4's lower snow value.
- **Lifts, walls, stadium (7):** brighten the pad in shade (finding 6), and break up the crowd speckle (`lift0` 0,190,620,300) with clear tiers: 2 or 3 dark walkway bands, steel supports and a few light towers with depth.
- **Readability (6):** findings 4, 6 and 7. Also show far signs as icons only and shrink or fade those that overlap (`lift24` 310,60,1070,215; `lift8` 960,90,1195,310).
- **Air composition (5):** finding 12, and make the lanes read by darker or bluer floors against white high ground.

No white or missing textures and no flicker can be seen in these stills. Flicker cannot be judged from stills.
