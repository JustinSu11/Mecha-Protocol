# Glacier Steps: critique

Judged from the 11 screenshots, at normal size first, then enlarged crops. Side-by-side sheets are in `work/pair*.jpg`. Flicker can't be judged from stills.

## Grades (8 = could stand beside the references)

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 5 | Flat snow with hard-edged white blotches, no tracks or footprints, almost no relief or plants, flat teal water. |
| 2 | Rocks and cliffs | 6 | Ledges, strata and snow caps give real shapes, but one mid-blue mottled surface repeats everywhere and the pale stacks look like piled pillows. |
| 3 | Buildings and small things | 5 | The town is lively, but the other outposts are tiny thin strips of the same cabins and the car stacks turn into noise. |
| 4 | Wrecks and landmarks | 6 | The wave is a clear landmark but a smooth glassy lump; the dead mech is a pile of striped boxes. |
| 5 | Color and light | 6 | Bright and cheerful, but snow, rock and sky sit in one pale cyan-white, and shaded lifts go nearly black. |
| 6 | Lifts, steel walls and stadium | 7 | The lift deck is crisp and the stands are colorful, but the crowd is confetti noise and the wall under it is a plain band. |
| 7 | Readability in play | 6 | Colored signs and beams show where to go; cover and drivable ground are hard to tell apart, white on white. |
| 8 | Composition from the air | 6 | Round bowl, central wave and ridges read well, but places are specks in white and the surroundings are a grey void. |

## Findings, worst first

A = arrangement, color or light. M = needs a new mesh or picture. Numbers are suggested targets.

1. **Car stacks are visual noise (M).** `lift0` (0,290,350,450), `lift24` (90,290,535,465).
   Player sees: hundreds of 1 to 2 px stripes, like stacked coins or a broken texture; no car is recognizable.
   References: cx-06, wf-07 and cx-05 show piles with a few large, clear silhouettes and dark gaps.
   Change: at distance, swap to a pile mesh with cars at least 2x the visible layer height (about 8 studs per layer), 8 to 12 readable car shapes per face, 2 or 3 body colors per stack, tilted 5 to 25 degrees, snow on top.

2. **Snow floor is empty and blotchy (A, plus M for track decals).** `lift8` (0,420,480,700), `lift28` (0,470,420,760), `lift24` (920,380,1600,620).
   Player sees: large flat areas, sharp-edged pure-white patches on blue-grey, a few grass tufts and pebbles, no mech has ever walked here.
   References: rc06 and wot-06 have soft drifts and shading; wf-04 has ruts, banks and clumps of plants that lead the eye.
   Change: soften patch edges over 15 to 30 studs and cut patch contrast by about half; add footprint trails (prints 25 to 35 studs long) and ruts between places, at least 3 trails in each lift view; add drifts 5 to 20 studs high and rock or wreck clusters every 300 to 500 studs.

3. **Outposts read as dropped toys (A).** `lift0` (30,450,700,640) and (1060,440,1270,490), `lift16` (450,420,960,500), `lift4` (610,400,870,430), `lift8` (520,420,780,455).
   Player sees: a thin necklace of small cabins and boxes, the same one seen several times, on bare snow with no base.
   References: cx-05, rc04 and mwc-05 group buildings tightly, with one taller anchor, a pad and debris.
   Change: gather each group into a footprint about half as long and twice as deep, add a ground pad and drifts against walls, one anchor up to 50 studs, mixed rotations, crushed pieces and footprints through it; no two identical layouts in one view.

4. **The frozen wave is a smooth lump (M).** `landmark` (610,0,1045,515), `lift4` (780,165,930,335).
   Player sees: a glossy blue egg with soft stripes and white sparkle; from the lifts a featureless white blob. The curl of a wave is weak.
   References: wot-02, wot-07 and rc01 landmarks have a sharp outline and clear light and shadow planes.
   Change: a lip that overhangs by at least 25% of the height with a dark hollow under it, 3 to 5 large ridges, broken ice blocks of 30 to 80 studs at the foot, roughness up so the hot spots go, shaded side about 35% darker than the lit side.

5. **Dead mech wreck is a box collage (M).** `landmark` (0,390,300,890), `lift0` (650,270,780,400).
   Player sees: house windows on its body, upside-down "K-32 YARD 09", stripes on many faces, plain grey flat panels (`lift0` (712,355,755,390)); it does not read at once as a fallen robot.
   References: mw5-05 and ac6-08 show limbs, joints, frames and torn openings.
   Change: a readable head, one arm and one hand; remove window textures; stripes on at most 10% of the surface; texture the grey panels; bury the base 10 to 20 studs with a drift.

6. **Shaded lifts turn black (A).** `lift12` (150,590,1450,900), `lift16` (150,590,1450,900).
   Player sees: their own mech and the deck vanish into navy-black next to bright snow. Median brightness of one deck patch is 25 of 255 in `lift12`, 107 in `lift0`.
   References: rc06 and wf-04 keep the player's machine readable in shade.
   Change: more ambient or bounce light (snow reflects a lot) so that patch reaches 65 to 80, or move these lifts out of the cliff shadow.

7. **Cliffs are one repeated blue wall (A for color, M for variants).** `lift28` (0,230,1600,540), `lift12` (0,80,420,620).
   Player sees: the same block shapes and blurry mottling across the whole screen; top, middle and foot look alike.
   References: wot-02, wot-10 and cx-09 vary large shapes, color bands, fallen rubble and plants.
   Change: 3 distinct cliff modules with random scale 0.7 to 1.4, 2 or 3 horizontal ice bands 15 to 20% lighter or darker, sharper texture at twice the tiling density, rubble along 50% of the foot, a few icicle falls.

8. **Water is a flat teal cut-out (A, M for an edge).** `lift0` (0,390,540,550), `air` (0,620,720,900).
   Player sees: one flat teal (about 77,163,197) with a fine repeating pattern and hard jagged edges, like paint on the snow.
   References: cx-06 and mb-04 have reflections and a shoreline.
   Change: a 10 to 25 stud shelf of pale thin ice along every shore, color darkening by about 30% toward the middle, some reflectance, floes in three sizes.

9. **Cover blends into ground and sky (A).** `place` (90,130,760,380), `lift8` (480,200,900,390).
   Player sees: pale rock stacks against white snow and pale sky; where the cover's foot is, or how deep it is, is unclear.
   References: rc03 separates ice walls from snow by a strong color and value step.
   Change: rock bases and shaded faces 25 to 35% darker than the snow, a dark contact strip 5 to 10 studs high, a deeper sky blue at the zenith (about 20% darker).

10. **Town wrecks look like unpainted clay (M).** `place` (990,440,1155,555) and (840,330,1010,395).
    Player sees: one all-tan robot hulk and one all grey-teal block, flat among colorful detailed houses, as if textures were missing.
    References: cx-07 and mw5-05 break wrecks up with paint, rust, soot and bare metal.
    Change: at least 3 materials on each, dark joints and interiors, scorch marks, snow on upper faces.

11. **Crowd is confetti (M).** `lift16` (220,250,1320,375), `lift0` (0,190,300,300).
    Player sees: fine speckle that will likely shimmer in motion, in long identical stripes, over a plain orange wall.
    References: ac6-10 and wrf-00 build large structures from big repeated bays with depth and lights.
    Change: crowd picture with blobs 2 to 3x larger and about 30% less contrast; a vertical break (tower, stair or gate) every 10 to 15 degrees of the ring; panels, ribs and lamps on the lower wall.

12. **Outside the stadium is a grey void (A).** `air` (0,0,1600,260). Only the air view, which no player has, shows this much of it.
    Player sees: ice pillars standing in flat grey with no ground under them, then a hard blue band.
    References: rc00 and wot-07 close the horizon with land.
    Change: a ring of snow ground and ridges under and between the pillars out to the haze, and blend grey into sky over a wide gradient.

## What has to change for an 8

- **1 Ground:** findings 2 and 8. No screen area larger than about a quarter of the lower half without a track, drift, rock group or color change.
- **2 Rocks:** findings 7 and 9, and give the pale stacks sharp broken edges in place of rounded pillows.
- **3 Buildings:** findings 1, 3 and 10.
- **4 Wrecks and landmarks:** findings 4 and 5.
- **5 Color and light:** findings 6 and 9. Three clear values: dark cover bases, mid ice, bright snow, under a sky that differs from the ice.
- **6 Lifts and stadium:** finding 11.
- **7 Readability:** findings 9 and 6. Also keep place signs from stacking on each other and on landmarks (`lift8` (555,65,730,215), `lift24` (380,80,1080,220)): at least 10 px gap, and shrink far ones to the icon. Tracks from finding 2 should show the routes.
- **8 Air composition:** findings 2, 3 and 12. Each place needs a ground patch in its own tone, about twice its present visible size, with paths linking it to the middle.
