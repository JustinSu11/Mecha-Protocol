# The Crevasse: critique

Judged from the 11 pictures, at 1600 x 900. Pixel boxes are x1,y1,x2,y2. "A" means arrangement, color or light. "M" means a new mesh or picture. Color values were sampled from the screenshots. The target values are my proposals.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 4 | One soft teal sheet, sparse small plants, blurred blotches, and towns that look flooded. |
| 2 | Rocks and cliffs | 6 | Strong big shapes and skyline, but one purple, repeated blocks, and green stripes painted down the faces. |
| 3 | Buildings and small things | 5 | The models are clean and at a believable scale. Towns sit on water-like patches with nothing to show that mechs walked through. |
| 4 | Wrecks and landmarks | 5 | The crystal cluster is a real landmark but looks like flat plastic. The dead robots read as heaps of houses and boxes. |
| 5 | Color and light | 4 | Teal ground, violet rock, violet crystals and cyan sky are all mid cool tones, with deep navy shadow walls and no warm relief. |
| 6 | Lifts, steel walls and the stadium | 7 | The lift deck and the stadium front hold up. The crowd turns to colored noise. I found no steel wall apart from the deck rim, so that is not judged. |
| 7 | Readability in play | 5 | Place colors are clear, but up to ten signs float over rock and do not show a route. Several starts have no visible cover. |
| 8 | Composition from the air | 6 | Ring, central crystals and ridges read well. The places are tiny pale spots, and the floor between them is one color. |

## Findings, worst first

**1. Towns look flooded** (A). `lift0` 0,420,600,640; `lift12` 420,400,820,540; `lift20` 720,400,1150,480; `lift8` 940,390,1070,450.
- A player sees houses, poles and trucks standing in a flat blue-teal puddle with a soft edge. It reads as a flood. There is no street, yard or footprint.
- References: `refs/sl-11` and `refs/wf-04` stand things on dirt with tracks, a clear road edge and grass against walls.
- Change: recolor the patch to dry warm dirt, about RGB 145,128,108, at least 30 degrees of hue away from the grass teal. Give it a ragged edge. Add one road strip, 40 to 60 studs wide, through each group, and at least 6 mech footprints with a flattened house in one or two of them.

**2. The ground is one blurred teal sheet** (A for color and scatter, M for a ground picture). `lift4` 0,360,1600,640; `lift28` 250,330,1250,640; `lift20` 0,340,1600,640.
- A player sees about RGB 120,155,147 almost everywhere, soft cloudy blotches, pebbles that look like dots, and no sense of distance.
- References: `refs/wf-04`, `refs/wot-02` and `robocraft/r8` have 3 or 4 clearly different materials (grass, bare earth, gravel, rock) with crisp borders, and tracks that lead the eye.
- Change: cover 25 to 35% of the open floor in warm bare earth and 10% in dark gravel at cliff feet. Make brightness between neighboring materials differ by 15 to 20%. Raise grass clump density about 3 times, in groups, with heights of 8 to 20 studs. Run continuous tracks, 30 studs wide, from each lift to the nearest places.

**3. The palette is cold and monochrome** (A). All `lift*`, worst `lift12` 900,0,1600,560 and `lift4` 0,0,800,460.
- A player sees shadow cliffs as heavy navy (about RGB 40,45,95) filling a third to a half of the screen, and teal, violet and cyan with nothing warm except the signs and wrecks.
- References: `robocraft/r8` and `rc00`, `refs/wot-02`: neutral or warm rock, green or tan ground, and a warm sun against cool shade.
- Change: lift shadow-face brightness from about 35-40% to 48-55%, and cut their saturation from 55% to about 35%. Warm the sun to about RGB 255,236,205. Keep violet cliffs, but make lit ledges a warm pink-tan and let the sunlit and shaded faces differ in hue, not only in darkness.

**4. Dead robots read as junk houses** (M, plus A). `lift28` 740,300,1000,490; `lift24` 660,270,870,470; `lift16` 1040,260,1450,550.
- A player sees a yellow or orange stack with rows of building windows and many small color patches. No head, arm or hand can be picked out.
- References: `refs/mw5-05` and `refs/rage-03`: a few big armor plates, one dark joint color and a readable limb shape.
- Change: remove window-like detail from the giants. Use one body color on at least 70% of the surface. Make the head, one arm and one hand separate and recognizable, each at least 100 studs. Add a dark scorched ground ring and a skid trench.

**5. Green stripes and flat teal caps on the cliffs** (A for color, M if it is baked into the rock). `lift12` 940,100,1100,520; `lift12` 1340,200,1420,420; `lift4` 930,200,960,400.
- A player sees ribbons of green running straight down vertical walls. They look like dripping paint.
- References: `refs/wot-02` and `robocraft/rc00`: vegetation sits on ledges and breaks up into tufts.
- Change: put no green on surfaces steeper than 40 degrees. Break the ledge caps into patches that cover at most 60% of a ledge, with a few tufts hanging no more than 10 studs over the edge.

**6. Crystals are flat plastic** (M). `landmark` 740,20,1600,900; `lift16` 730,330,960,500; `lift0` 410,390,600,470.
- A player sees even flat facets, white seam lines at regular heights, no inner depth and no glow. The centerpiece looks unfinished next to the textured rock.
- References: `robocraft/rc03` and `rc05`: a bright core, a darker edge, and light thrown on what is near.
- Change: add a picture with inner streaks and a dark-to-light gradient (base about 40% darker than the tip), remove the ring seams, give the central cluster a soft glow and a light on the ground within about 300 studs, and chip the tips unevenly.

**7. No cover or route in several starts** (A). `lift4` 0,0,1350,560; `lift8` 0,330,1600,640.
- At `lift4` a wall fills most of the view and the floor before it is bare. At `lift8` half the screen is empty floor.
- References: `robocraft/r8` and `rc03`: cover pieces in the middle distance and a clear lane.
- Change: in each of these views, place 2 or 3 cover groups (rock 100 to 160 studs high, or crushed-car hills) 500 to 1200 studs ahead, leaving lanes at least 300 studs wide. At `lift4`, open a gap in the wall at least 500 studs wide, or turn the lift to face along it.

**8. Signs pile up over the rock** (A). `lift4` 0,50,1200,320; `lift16` 290,0,1500,300; `lift24` 260,80,1360,250.
- A player sees 8 to 10 squares and labels scattered at different heights over cliffs. Which way to drive is not clear.
- References: `robocraft/r8` shows one tall beam and one dome for the objective.
- Change: show full names for at most 2 places near the screen center. Put the others on one common height line as small icons at 50% opacity, especially those hidden behind rock.

**9. Car stacks shimmer as noise** (M). `lift24` 560,210,940,265.
- A player sees a speckled beige mesh that looks like TV static. No car or stack can be made out.
- References: `refs/wf-00`: stacks read as blocks of a few solid colors.
- Change: give the distant version larger shapes, one color per car (4 to 5 colors), dark gaps of at least 6 studs between stacks, and a distinct silhouette.

**10. Regular dark ovals on the slope** (A). `lift16` 0,340,500,420.
- A player sees two rows of identical dark blots that look like a stain or a broken shadow.
- References: `refs/wot-05`: tracks have a rim, a direction and depth.
- Change: use a foot-shaped print with a light raised rim, vary rotation and spacing by 15 to 25%, and halve the darkness.

**11. Stadium crowd is colored noise, and rock floats outside** (A). `lift8` 1240,200,1600,330; `air` 180,150,260,190 and 335,110,385,135.
- The stands sparkle into confetti. In the air view, slabs of rock hang in the sky with nothing under them. No player has the air view.
- Change: group crowd colors into solid blocks of at least 8 seats and lower contrast by about 30%. Remove the floating slabs or extend them to the ground.

**12. Places are lost from the air** (A). `air` 340,400,720,880 and 900,560,1100,750.
- The places are small pale tan spots with faint grid lines. Without the signs they cannot be told apart.
- References: `refs/mwc-07`: buildings and roads make hard, contrasting shapes.
- Change: enlarge each place's ground to about 1.5 times its size, add its own color as a band at least 25 studs wide, and join the places with roads.

## What it takes to reach 8

1. **Ground (4):** findings 1, 2 and 10, with 3 or more materials with crisp borders, continuous tracks and roads, and about 3 times the plants in groups.
2. **Rocks (6):** no green steeper than 40 degrees (finding 5), lighter and less saturated shadow faces (3), 2 or 3 more rock shapes so that the same column does not repeat side by side, and visible strata bands about 60 to 100 studs apart.
3. **Buildings (5):** dry ground, roads and footprints under every group (1), flat and leaning houses in every town, and readable car stacks (9).
4. **Wrecks and landmarks (5):** readable giant anatomy without windows (4) and textured, lit crystals (6).
5. **Color and light (4):** finding 3. Also have at least 25% of the floor warm, and a warm sun with cool but open shade.
6. **Stadium (7):** calmer crowd blocks (11). If steel walls are meant to stand around the lifts, they need to be visible in the lift view.
7. **Readability (5):** findings 7 and 8, plus warm lanes on the ground that lead from every lift to the places.
8. **Air (6):** finding 12, warm roads that break up the teal floor, and no floating slabs.
