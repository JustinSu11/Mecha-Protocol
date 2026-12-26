# Slag Works: critique

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 4 | A pale grey sheet with soft blotches and thin confetti debris. No tracks show in any picture, and there is nothing like the ruts, gravel and grass clumps of the references. |
| 2 | Rocks and cliffs | 5 | The stacked blocks and pillars have good outlines, but flat yellow patches with hard square edges and smooth faceted slopes break them. |
| 3 | Buildings and small things | 6 | The town is good. The power plant and refinery sets are tiny and sparse, and the car and container heaps turn into noise. |
| 4 | Wrecks and landmarks | 5 | The geyser has a strong silhouette but its acid is flat tape. The wrecks read as brown or blue boxes. |
| 5 | Color and light | 5 | The bright sky works, but ground, rock and sky are all pale, and the acid clips to pure yellow. |
| 6 | Lifts, steel walls, stadium | 7 | The strongest part. The lift deck and stands are clear and detailed. The wall is one orange sheet and the crowd is pixel noise. |
| 7 | Readability in play | 6 | Beams and signs say where to go. Some colors are close, signs crowd the middle, and cover merges with the background rock. |
| 8 | Composition from the air | 5 | The centre reads at once. The rest is evenly scattered green lumps on grey, and the places are hard to find under their own beams. |

## Findings, worst first

Boxes are x1,y1 to x2,y2 in the 1600x900 pictures. A = arrangement, color or light. M = new mesh or picture.

### 1. The ground is bare and has no history (M)
- **Where:** `lift0` 0,380 to 1600,640; `lift4` 650,330 to 1350,570; `lift12` 0,350 to 700,600.
- **Seen:** large smooth grey fields with soft darker blobs. No tracks, footprints, ruts or slag. It looks like old snow.
- **References:** `wf-04`, `wot-07`, `wot-10` show wheel tracks, stone fields, clumps of plants and a clear edge between path and verge.
- **Change:** add 2 or 3 ground pictures (cracked slag, gravel, scorched earth) with sharp edges between them. Run mech footprints and drag trails along every route from a lift to a place, at least 3 trails in each lift view. Put clusters of 5 to 15 stones or scrap (5 to 20 studs) every 200 to 300 studs, thickest at rock feet, instead of an even sprinkle.

### 2. Yellow paint patches on the rocks (A)
- **Where:** `lift20` 0,0 to 300,470; `lift24` 0,130 to 370,640; `lift28` 290,370 to 500,450; `landmark` 0,460 to 180,780.
- **Seen:** rectangles of flat yellow that start and stop at block edges, like tape or a texture error.
- **References:** `wot-07` and `cx-09` have strata that run unbroken round the whole cliff and vary softly in width and tone.
- **Change:** make each band one continuous height across neighbouring blocks, with a ragged edge of about 3 to 8 studs. Cut the yellow saturation by about 40% and use at most 2 bands on a cliff. Keep yellow dust only on up-facing ledges and at the foot.

### 3. Pale, low-contrast light (A)
- **Where:** `lift20`, `lift4`, `lift12`, the whole frame above the deck.
- **Seen:** grey ground, pale olive rock and pale sky sit at almost the same brightness. Distant rocks, heaps and stands merge.
- **References:** `wf-04`, `r8` and `wot-07` have a dark to light range, warm sun against cool shadow, and haze that separates near from far. `r8` is bright and still does this.
- **Change:** keep the sky. Darken the ground by 20 to 25% in value and warm it slightly. Deepen shadows so a shaded face is about 45 to 55% of its lit face. Add light haze that starts near 3,000 studs.

### 4. The acid clips to flat neon (A)
- **Where:** `place` 0,730 to 730,900; `landmark` 210,725 to 1550,900; `air` 590,330 to 1200,830.
- **Seen:** near the camera it is a solid pure yellow band with a glow that wipes out all detail. From above it is flat highlighter shapes, the loudest thing on the map and louder than any place color. A straight tone step shows in the lower canal near `air` 700,660 to 830,700.
- **References:** `rage-03`, `bl3-03` and `wrf-03` keep glowing liquid and lava darker in the body, with the light in veins and a dark bank.
- **Change:** lower emission and bloom by about half. Make the body a deeper green (about 60% of today's brightness) with bright cracks over at most a quarter of it. Add a dark crusted bank 10 to 25 studs wide on every shore.

### 5. Power plant and refinery are toy sets on empty ground (A, partly M)
- **Where:** `lift0` 300,385 to 545,495; `lift12` 900,420 to 1045,530; `air` 480,640 to 640,770.
- **Seen:** a handful of tiny huts, tanks and pipes spread on open ground. From the air the refinery is a brown patch with a tiled floor and hardly anything on it. Nobody would fight there for cover.
- **References:** `rage-03`, `wrf-06` and `mw5-00` pack tanks, pipe runs and halls into one dense mass.
- **Change:** 3 to 4 times as many pieces in the same footprint, linked by pipe bridges, walls and rubble, on a dark yard floor. Add 1 or 2 thin chimneys at the full 80 studs. Stay under the size rules.

### 6. Car stacks and container heaps read as static (A, partly M)
- **Where:** `lift16` 480,295 to 1015,432; `lift20` 735,340 to 1040,465.
- **Seen:** the car stacks are grey speckled columns, much alike. The containers are a pile of pastel matchsticks. Neither reads as cars or containers at a glance.
- **References:** `wf-05` (background), `wf-07` and `cx-06` keep single shapes readable with big dark gaps and a few strong colors.
- **Change:** 3 or 4 stack heights and widths that differ by at least 40%, some leaning or collapsed. Show whole crushed cars with dark gaps in the outer layer. Limit containers to 3 deeper colors, keep 60% in straight stacks, and darken the ground under both.

### 7. The geyser's acid is stripes stuck on rock (M)
- **Where:** `landmark` 615,195 to 980,560; `lift28` 615,110 to 830,360.
- **Seen:** uniform bright ribbons with hard edges, the same from top to bottom, on lumpy grey towers. The ledges look like stacked trays. It looks like a decal more than a flow.
- **References:** `wrf-03` and `wrf-05` have glowing veins that branch, sit in cracks and light the rock around them.
- **Change:** model grooves for the flows, vary their width from 3 to 25 studs, branch them, scroll the texture downward, add splash and steam where each hits a ledge and the pool, and tint nearby rock green.

### 8. The wrecks do not read as wrecks or dead giants (M)
- **Where:** `lift0` 665,325 to 830,455; `place` 1240,215 to 1400,290; `place` 685,340 to 800,395.
- **Seen:** a brown lump of boxes and drums, and a pale blue pile. No head, hand or leg to recognise, so no sense of a fallen robot.
- **References:** `mm-02` (the broken wing) reads from its outline alone.
- **Change:** give each one clear large part (a head with eye sockets, a hand with fingers, or a bent leg) of 80 to 150 studs, dark hollows, exposed frames, a scorch ring and a drag furrow.

### 9. Smooth faceted slopes next to blocky rock (A, partly M)
- **Where:** `landmark` 1290,540 to 1560,720; `lift28` 1330,200 to 1600,520; `air` 80,560 to 420,860.
- **Seen:** folded-paper triangles with smeared yellow-green, a different style from the block pillars beside them.
- **References:** `wot-10` and `wot-07` cover the slope-to-cliff joint with scree and boulders.
- **Change:** smooth the terrain triangles or cover each slope with rock meshes and scree. At least half of every visible mound edge should be broken by rock.

### 10. The burnt trees look copied and cut off (A, partly M)
- **Where:** `lift28` 60,540 to 200,720; `lift8` 850,320 to 1100,510; `lift4` 455,450 to 660,550.
- **Seen:** small brown-grey trees of one shape in loose rows. Some have pale caps at the base, and a fallen log lies in separate pieces (`lift28` 130,590 to 210,700). They look like twigs, not a burnt forest.
- **References:** `wf-04` has big dead trunks and dense mixed groups.
- **Change:** char them near-black, make 3 shapes with sizes from 0.6 to 1.6 times, group 8 to 20 with stumps, ash and a dark ground patch, and sink every base 1 to 2 studs.

### 11. Signs and beam colors crowd and repeat (A)
- **Where:** `lift20` 340,95 to 1500,230; `lift12` 170,0 to 1590,260; `lift24` 700,180 to 900,295.
- **Seen:** up to 10 signs and beams across the middle of the view, stacked over the geyser. Town green and dead mech lime are close, and dead mech lime is close to the acid.
- **References:** `r8` marks one objective with one beam and a dome.
- **Change:** fade beams and shrink far signs to icons at about 70% size, keep them from overlapping, and move dead mech to a color far from both town and acid, such as white or deep blue.

### 12. From the air the map is evenly speckled (A)
- **Where:** `air` 0,180 to 1600,900.
- **Seen:** rock lumps of similar size everywhere, the square lift pads as strong as the places, and no roads linking anything. Outside the wall is a flat grey disc with pillars standing on it.
- **References:** `mwc-07` reads through roads, one long ridge and dense blocks of buildings.
- **Change:** merge some small mounds into 4 to 6 long ridges, leave clear lanes, draw dark scrap roads from the lifts to each place, give each place a ground patch 1.5 times as wide, and break up the outer disc with color and terrain.

## What each point needs for an 8

1. **Ground:** finding 1, plus the darker value from finding 3 and the dark acid banks from finding 4.
2. **Rocks:** findings 2 and 9.
3. **Buildings:** findings 5 and 6. Hold the town at today's level and let footprints and flattened houses show in it.
4. **Wrecks and landmarks:** findings 7 and 8.
5. **Color and light:** findings 3 and 4, and the softer yellow of finding 2.
6. **Lifts, walls, stadium:** break the orange wall (`lift8` 0,285 to 335,355) with buttresses every 300 to 500 studs, 2 steel tones, scrapes, dents and a dirt and rubble foot 10 to 20 studs high. Give the crowd larger color blocks and dark aisles so it stops sparkling.
7. **Readability:** findings 3 and 11. Cover should be at least 25% darker than the ground it stands on.
8. **Air:** findings 4 and 12.
