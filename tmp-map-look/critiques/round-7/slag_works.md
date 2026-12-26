# Slag Works: critique

All boxes are x0,y0-x1,y1 in the 1600 x 900 pictures. A = arrangement, color or light. M = needs a new mesh or picture.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 4 | Near the pads there are tufts, pebbles and stains, but most of it is one blue-grey sheet, the shores are camouflage blobs, and I see no tracks. |
| 2 | Rocks and cliffs | 5 | Big, chunky shapes that work as cover, but they repeat as stacked "pillows", carry mustard smears and near-white blocks, and facet on the slopes. |
| 3 | Buildings and small things | 6 | The town reads well as a tiny town. The containers are pastel toys, the build site is mostly white cubes and the car stacks are speckle. |
| 4 | Wrecks and landmarks | 4 | The middle is a grey rock with flat green paint on it, and the dead-mech wreck is a brown heap of boxes. |
| 5 | Color and light | 4 | Grey ground, grey-green rock and a washed sky sit close together, and the acid is a flat pale lime that neither glows nor lights anything. |
| 6 | Lifts, steel walls and the stadium | 7 | The lift pads are the best-made thing here and the stands are lively; the stands are a thin, noisy band from most lifts and the wall below is plain. |
| 7 | Readability in play | 6 | Signs, beams and the geyser orient you at once, but cover and floor share a value in the distance and the car stacks and build site are hard to name. |
| 8 | Composition from the air | 5 | The acid cross and the colored places give a plan, but the rest is evenly scattered rock on grey, and outside the wall is an empty grey plain. |

## Findings, worst first

1. **Acid is a flat sheet of pale lime** (A, needs a new picture for flow and bubbles). `landmark` 170,725-1600,900; `place` 0,730-720,900; `lift28` 1180,480-1600,750.
   - Player sees: a painted floor with two flat greens and a hard edge. Near the camera it is almost featureless (mean RGB 176,218,132; brightness spread 1 to 4 of 255). The mech in `landmark` 270,740-420,835 stands in it with no splash, ring or wetting. A thin dotted seam runs across `place` about 100,900-235,820.
   - References: water in `refs/cx-06` reflects, ripples and has a soft wet shore; the lava edge in `refs/wrf-03` glows and lights the ground beside it.
   - Change: darker, saturated body (about RGB 80,190,30) with a brighter 20 to 40 stud rim; moving swirls and bubbles with a brightness spread of at least 20; emissive or a green light that reaches 40 to 80 studs onto shore and rock; foam ring around legs; close the seam.

2. **The centerpiece's acid streams look like green marker** (M). `landmark` 640,200-960,560; `lift28` 655,110-830,365.
   - Player sees: solid neon stripes (RGB about 50,230,20) with sharp edges and no shading, flow or source, on a plain grey lump. It is the thing every lift looks at.
   - References: `refs/ac6-10` and `refs/rage-11` landmarks have structure you can read, layered light and a clear focal detail; `robocraft/r8` puts a glowing beam and dome on its objective.
   - Change: streams that start in cups or cracks, sit 3 to 6 studs inside grooves, have a yellow core and dark edges, scroll downward and end in pools with splash mist. Give the tower at least 3 overhangs or broken lips so it is not a smooth knob.

3. **Shores are camouflage** (A). `place` 0,590-720,900.
   - Player sees: hard-edged tan and dark-grey blotches, 20 to 100 pixels across, ending at a ruler-like acid edge. It reads as a broken texture.
   - References: `refs/wf-04` and `refs/wot-07` blend dirt to rock in soft gradients with pebbles over the joint.
   - Change: one ordered band from the acid outward (dark wet 15 studs, yellow crust 20 to 30 studs, then ground), blended over 8 to 12 studs, with stones and crust pieces on the line. No islands of the dark tone outside the band.

4. **Open ground is a bare grey sheet** (A for color and placement, M for track decals). `lift8` 0,370-1600,600; `lift4` 330,400-1300,560; purple patches in `lift0` 480,470-780,520 and `lift8` 720,300-880,440.
   - Player sees: grey snow or ash with almost no change in value (mean about 143,151,160), flat lavender spots that look like decals, and dead trees set in rows (`lift12` 505,510-710,565). No footprints or drag marks show that mechs were here.
   - References: `refs/wf-04` and `refs/cx-02` have ruts, grass fields and clumps that lead the eye; `robocraft/rc08` has dirt paths between zones.
   - Change: 2 more ground tones at least 25 brightness levels apart in patches 200 to 600 studs wide; dark track lanes 30 to 50 studs wide from each lift to the places; footprint trails; remove the lavender or make it wet slag with a shine; break tree rows into groups of 3 to 7 with uneven spacing.

5. **Cliffs carry mustard smears and white blocks** (A, texture). `lift24` 0,150-700,650; `lift4` 0,140-460,720; `landmark` 90,580-1500,740.
   - Player sees: yellow-olive paint that runs across corners regardless of shape, and pale rectangular blocks with hard edges that look unfinished (`lift24` 100,230-460,520). The flat tops being pale is fine; these are side faces.
   - References: `refs/wot-07` and `refs/wot-10` use strata, crevice shadow and growth only on ledges.
   - Change: growth only on faces within about 30 degrees of level, with a ragged edge; cut side-face white blocks to the rock's mid value, within 15 brightness levels; add horizontal strata lines every 25 to 40 studs.

6. **The same rock stack repeats** (M). `lift20` 420,250-800,420 and 1090,330-1180,410; `lift12` 1140,210-1600,450; `place` 830,300-1130,670.
   - Player sees: identical columns of rounded pillows, so one area looks like the next.
   - References: `refs/wot-10` and `robocraft/rc00` vary cliffs with slabs, fans of scree and different heights.
   - Change: at least 3 more outlines (a leaning slab, a mesa with one sheer face, a scree fan); no identical pair in one view; vary height and width by 30 percent or more.

7. **The light is flat and pale** (A). All lifts, most in `lift20` and `lift8`.
   - Player sees: sky, ground and rock at similar softness, little depth between near and far, few long shadows. Bright is fine, flat is not.
   - References: `refs/cx-09`, `refs/wot-00` and `robocraft/r8` have warm sun, cool deep shadow and saturated color.
   - Change: lower the sun to 30 to 40 degrees; warm it; lit-to-shadow brightness ratio about 2.5 to 1; saturation up 15 percent; haze that starts after 3,000 studs so far rock steps back from near rock.

8. **The dead-mech wreck does not read as a giant robot** (M). `lift0` 690,340-810,425.
   - Player sees: a small rusty pile of boxes and drums, smaller on screen than your own mech.
   - References: `refs/mw5-05` and `refs/rage-03` show heads, hands, legs and cables you name at once.
   - Change: one long silhouette with head with eye sockets, an arm with a hand and a leg, at least 250 studs long, dark inside with exposed pipes, two paint colors besides rust.

9. **Car stacks are speckle** (M). `lift16` 480,295-1010,430.
   - Player sees: columns of grey-brown noise; you cannot tell they are cars, and the columns are alike.
   - References: scrap and cars in `refs/wf-00` and `refs/wf-03` read by their large colored bodies.
   - Change: cars 2 to 3 times more distinct in value, 4 to 5 body colors, a black gap between layers, leaning and fallen stacks, and a press or crane to break the row.

10. **Build site and containers look like toy blocks** (A and M). `lift12` 830,420-1090,540; `lift20` 735,330-1070,450; quarry-like slab wall `lift24` 1390,420-1600,530.
    - Player sees: white and mint cubes with no detail, pastel containers with flat faces, and a smooth grey wall with 2 ruled lines.
    - References: `refs/cx-05` and `refs/wrf-06` have ribbed containers, rust, scaffolds and dark openings.
    - Change: replace bare cubes with rebar frames, slab stacks and pipe piles; container ribs, dark door ends and rust on 30 percent; container colors 20 percent darker; break the slab wall with seams, stains and rubble.

11. **Outside the stadium is empty grey** (A). `air` 0,30-1600,200.
    - Player sees (only from high up): a flat disc with a hard horizon and rock towers dropped on it.
    - References: `robocraft/r8` and `refs/mwc-07` run terrain to the horizon.
    - Change: fade the plain into sky haze, add low hills or stands' outer structure, and ground the towers with talus.

12. **A thin dark slab stands alone in the acid** (A). `lift28` 1170,455-1275,505.
    - Player sees: a black post with a thin pale strip on top, like a stretched or misplaced piece.
    - References: every rock edge in `refs/wot-07` has mass under it.
    - Change: remove it, or make the post at least as thick as a third of its height and join the strip to the bank with rock.

## What has to change for an 8

- **Ground (4):** findings 3 and 4, plus 1's shore rim. Three readable ground tones, tracks and footprints in every lift view, no camouflage, no decal-like spots, plants in uneven groups.
- **Rocks (5):** findings 5, 6 and 12. No white side blocks, growth only on ledges, 3 more outlines, no visible faceting on the slopes by the centerpiece.
- **Buildings (6):** findings 9 and 10. Every small thing named at lift distance; no bare cube.
- **Wrecks and landmarks (4):** findings 2 and 8. The centerpiece has modelled channels, flowing acid and broken structure; the dead mech reads as a body.
- **Color and light (4):** findings 1 and 7. Glowing, moving acid; warm sun and cool shadow; a clear near, middle and far.
- **Lifts and stadium (7):** make the stadium wall under the stands (`lift8` 0,270-340,355) less plain with pipes, ribs, damage and lamps at most every 200 studs, and calm the crowd noise into larger color blocks with a taller rim so it still reads across the arena.
- **Readability (6):** floor and cover at least 30 brightness levels apart at mid distance; signs never cover their own landmark (`lift24` 720,250-890,295 sits in front of the middle); car stacks and build site recognisable at a glance.
- **Air (5):** finding 11; dark lanes linking the places; rock grouped into a few ridges with open fields between, not an even scatter.
