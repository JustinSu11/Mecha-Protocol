# Dry Dock: critique

Judged from 11 still pictures (1600x900). Pixel boxes are x1,y1,x2,y2. Flicker and movement can't be judged from stills. I saw no missing meshes, black areas or checkerboard.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 5 | One fine pink grain with hard-edged darker stains; the salt is only a pale wash; I see no tracks. |
| 2 | Rocks and cliffs | 6 | Strong outlines and two good arches, but one maroon everywhere, shadow sides turn into flat dark masses, and some faces are bare facets. |
| 3 | Buildings and small things | 5 | The quarry and rail yard read well. Car stacks are speckle noise, coral looks like pale paper cactus, and most of the floor has nothing built on it. |
| 4 | Wrecks and landmarks | 6 | The central arch is a clear landmark. The wrecks are clean, pale, toy-like shapes set on the sand. |
| 5 | Color and light | 5 | Ground, rock and debris share one pink hue against a flat cyan sky, with little depth in the distance. |
| 6 | Lifts, steel walls, stadium | 7 | Lift decks, numbers, wall arrows, towers and boards are clean and rich. The crowd is confetti noise and the deck edge is ragged. |
| 7 | Readability in play | 7 | Signs and beams say where to go at once and the big rocks say where cover is. Lanes and low cover get lost in pink on pink. |
| 8 | Composition from the air | 6 | A clear bowl, centre arch and ring paths, but places are tiny grey specks in a uniform pink field. |

## Findings, worst first

1. **One hue for everything (A).** `lift20` 0,200,1600,600; `air` 100,150,1500,880. The player sees a pink wash with maroon lumps. Measured: ground H 340, S 30, V 80; rock H 336-346, S 40-51, V 30-73. References (`refs/cx-09`, `refs/sl-11`, `refs/wot-00`) keep ground, rock, plants and sky apart and fade far rock toward the sky color. Change: keep the sand pink but lighter and calmer (S 30 to about 22); turn rock to terracotta/rust (H about 12-18, S about 45); add haze so rock beyond about 3,000 studs is 25-35% lighter and bluer-pale.

2. **The white salt doesn't read (M).** `lift20` 0,380,1600,620; `landmark` 0,560,800,900. "Pink sand with white salt" shows as faint pale smears, with no crust or edge. `refs/wf-04` and `refs/wot-07` show clearly different surfaces side by side. Change: a salt surface with cracked polygons about 30-60 studs across and a broken raised rim, V 92+, S under 8, on about 20-25% of the floor, in basins and along channels.

3. **Ground stains with stepped borders and no tracks (M for the track and edge pictures, A to place them).** `lift20` 0,470,1600,560; `lift28` 1200,380,1600,800; `lift8` 150,360,650,620. Flat darker pink blotches look like a paint error. `refs/robocraft/r8` and `refs/wf-04` have dirt tracks that lead somewhere. Change: blend patch edges over 20-40 studs, give the darker sand its own ripple or pebble relief, and add mech footprints (about 30 studs long) and drag trenches in trails between places.

4. **Near cliffs turn into flat dark masses (A, plus M for the soft patches).** `lift28` 0,60,780,700; `lift12` 1280,0,1600,800. A third of the view is one maroon (5th-percentile brightness 26/255). At `lift28` 100,300,480,600 soft lighter blobs look like a smeared second texture. `refs/cx-09` keeps cracks and ledges readable in shade. Change: raise shade ambient so those areas sit at about 55-65/255, add 2-3 strata colors 15-20% apart, and replace the blob blend with a sharp strata or crack picture.

5. **Car stacks are noise (M).** `landmark` 790,540,920,625; `lift24` 780,315,880,385. They look like gravel or a glitched bush, not cars, although this place is named for them. `refs/wf-00` and `wf-05` have cars with a readable body and color. Change: bigger flat color areas per car (body one saturated color, dark windows, four wheels), visible gaps between layers, 4-5 colors per stack instead of fine speckle.

6. **Wrecks are clean toys on top of the sand (M for wear, A for drifts).** `lift4` 450,270,830,390; `lift16` 660,330,880,440 and 1010,240,1170,430; `lift0` 1250,120,1600,420. Flat pale grey, lavender and tan blocks, barely damaged. `refs/mm-02` and `refs/cx-02` have rust, soot and sand piled against hulls. Change: rust and scorch over 30-40% of each surface, value 20% lower, broken edges and hanging cables, sand drifted 15-30 studs up the windward side, and a gouge behind each.

7. **Coral looks like paper cactus (M, color A).** `place` 880,690,1470,900; `lift0` 380,390,720,540 and 930,400,1230,550; `lift16` 900,390,1080,450. Smooth mint sticks with a sharp maroon color break at the base, and near-white discs studded with identical cones. They are the brightest things by the lift. Change: one color gradient per plant in coral orange, rose or bone, brightness about 20% lower, forked rounded tips, pitted surface, discs tilted and broken with uneven bumps.

8. **Loose stones and litter are evenly sprinkled or lined up (A).** `landmark` 300,680,720,900; `lift24` 1190,430,1600,600; `lift8` 1285,500,1600,560. Identical dark wedges sit on the surface; the litter at `lift8` is a spaced row of slabs. `refs/wot-07` piles rubble at rock feet. Change: cluster 70% of stones within 40 studs of a rock or wreck, mix 3 sizes (1x, 2x, 4x), sink them 30-40%, and break the litter row into two or three overlapping heaps.

9. **Banded, faceted rock at the landmark (M).** `landmark` 490,240,1060,640 and 0,330,300,540; `lift8` 0,330,200,420. The arch has evenly spaced horizontal stripes like printed bands, and nearby rocks show plain triangles. `refs/sl-11` has irregular ledges with depth. Change: vary band height by 2-3x, cut ledges 5-15 studs into the outline, and break large flat triangles with cracks.

10. **Open floor with nothing between cover and places (A).** `lift20` 250,390,1350,560; `lift16` 0,400,1000,560. The middle of the view is bare sand with a few grass tufts. `refs/robocraft/r8` fills it with ledges, paths and landmarks. Change: add 3-4 low groups per lift view (broken ship ribs, hull plates, coral reef, salt ridge) 10-50 studs high, about 300-600 studs apart.

11. **Outside the stadium is a blank mauve plane (A).** `air` 0,0,1600,200. Rock towers stand on an untextured flat color up to a hard band of blue. Only the air view shows this much of it. Change: give it the same sand and salt texture, low dunes and haze that fades into the sky color.

12. **Ragged deck surround and noisy crowd (A).** `lift20` 400,570,640,640; `lift0` 60,620,500,900; `lift8` 0,90,680,330. Thin grey plates with stepped edges lie around the lift like loose tiles, and the stands sparkle as single pixels. Change: a continuous skirt or curb 3-5 studs high with sand banked on it; group the crowd into blocks of one team color with fewer, larger dots and darker aisles.

## What it takes to reach 8

- **Ground (5):** findings 2, 3 and 8: salt crust with a real edge on 20-25% of the floor, soft-edged sand zones with their own relief, visible footprint trails, stones sunk and clustered.
- **Rocks (6):** rock hue 12-18 apart from the sand, shaded faces at 55-65/255, irregular strata, no smeared patches or bare triangles (findings 1, 4, 9).
- **Buildings and small things (5):** car stacks that read as cars at the lift distance, coral remade, 3-4 low groups in the empty middle of each lift view (5, 7, 10).
- **Wrecks and landmarks (6):** rust and scorch on 30-40%, 15-30 stud sand drifts, gouges and broken edges (6); less regular arch bands (9).
- **Color and light (5):** three separate families (pink sand, terracotta rock, white salt), distance haze of 25-35%, readable shade (1, 2, 4).
- **Lifts, walls, stadium (7):** a solid curb around each lift and a calmer crowd in color blocks (12).
- **Readability (7):** rock clearly darker and of another hue than sand, salt or track lanes that lead toward the places (1-3).
- **Air (6):** each place gets a ground patch of its own material about 2x its present footprint, salt and tracks draw lanes from the arch to the places, and the outside plain is textured and hazed (2, 3, 11).
