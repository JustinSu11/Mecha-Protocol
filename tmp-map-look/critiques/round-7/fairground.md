# Old Fairground: critique

Boxes are `x1,y1,x2,y2` in the 1600x900 pictures. A = arrangement, color or light. M = new mesh or picture. Color values and sizes are proposed targets, not tested.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 4 | A pale two-tone wash with almost the same brightness in both tones, stripes on the slopes, stamped blots, and flowers that turn into loose pyramids. |
| 2 | Rocks and cliffs | 6 | Good broken shapes up close, but one gray-green grain on all of them, cream caps that look like snow, and bases that meet the ground in a hard line. |
| 3 | Buildings and small things | 6 | The harbor is clear and charming. The fair, which names the arena, reads as confetti. |
| 4 | Wrecks and landmarks | 6 | The giant tree is a strong silhouette with a plain plastic surface, and the wrecks are clean boxes. |
| 5 | Color and light | 5 | Ground, cream rock and sky are all pale, so the middle distance washes out and nothing feels sunlit. |
| 6 | Lifts, steel walls, stadium | 7 | The lift deck and the stadium hold up. The apron plates round the lift and the busy crowd wall do not. |
| 7 | Readability in play | 7 | Signs, masts and rock cover read at once. The routes on the ground do not. |
| 8 | Composition from the air | 5 | Evenly scattered rock lumps on one lavender sheet, with no visible roads or districts. |

## Findings, worst first

**1. Ground has no value contrast (A).** `lift12` 0,330,1600,620; also `lift0`, `lift24`, `landmark`.
- A player sees pink-beige and lavender fog. Meadow (about #bea5bf) and path (about #bfa9b9) differ almost only in a slight hue, so no track or meadow edge reads.
- References (`robocraft/r8`, `wot-07`, `wf-04`): dark turf against light dirt road, with ruts and gravel.
- Change: keep the lavender, but take the meadow down to about #8c72a0 and make the paths warm tan, about #c8aa86. Aim for a brightness gap of 50 or more (of 255). Give paths a continuous 80 to 120 stud width with two darker ruts.

**2. Flowers break into floating pyramids (M).** `place` 390,800,530,900; `lift4` 1500,520,1600,640; `lift20` 1495,605,1560,665.
- A player sees dark violet paper triangles, without stems, lying beside proper flower tufts. It looks like a missing mesh.
- References (`cx-08`, `wot-03`): every tuft keeps blades and a base at any near distance.
- Change: use the stemmed tuft everywhere within at least 800 studs. Make any far version a clump with a base that touches the ground, in the tuft's color. No bare four-sided points.

**3. The lake is a flat sheet with a hard seam (A, plus M for a shore).** `lift20` 780,365,1600,610; `lift0` 1430,515,1600,680.
- A player sees one gray-blue polygon, a straight diagonal line between two tones across the water, and a clean cut edge.
- References (`cx-06`, `cx-04`): reflections, ripples, wet dark banks, reeds and stones.
- Change: remove the overlapping or second water layer that makes the seam. Add a 30 to 60 stud dark wet bank, clumps of stones and reeds on about a third of the shore, and reflectance and waves so the sky shows in the water.

**4. Slopes are striped and blotched (A).** `lift16` 300,290,900,450; `air` 0,620,480,900; `lift24` 0,330,700,500.
- A player sees regular contour stripes like a stair-stepped voxel hill, and large sharp-edged dark violet patches.
- References (`wot-10`, `mwc-00`): slopes broken by rock, scree and tufts, with soft material changes.
- Change: smooth the terrain so steps under 8 studs vanish. Feather patch edges over 30 to 50 studs. Cover each large bare slope with 3 to 5 groups of stones and tufts, 20 to 60 studs across.

**5. The fair does not read (A).** `landmark` 540,570,1000,620; `lift0` 650,400,800,450; `lift28` 0,390,200,450.
- A player sees tiny pale tents and wheels spread on pale ground, lost under the tree. The sizes are fine, the grouping is not.
- References (`sl-11`, `wf-00`): tight streets, saturated awnings, dark ground between, clutter that joins the pieces.
- Change: pull the pieces into 2 or 3 tight streets with gaps of 15 studs or less. Lay a dark trodden-earth patch (about #6e5648) under them. Raise red and teal saturation. Triple the stalls, fences, carts and strings of lights, and add crushed footprints through them.

**6. All rock looks like one material (A, plus M for scree).** `lift28` 180,130,1150,520; `lift4` 800,60,1500,600.
- A player sees gray-green speckled stone with cream caps that read as old snow, and a sharp line where rock meets ground.
- References (`wot-07`, `cx-09`): warm and cool strata bands, dark cracks, a skirt of fallen stone.
- Change: move shaded faces from olive gray (about #757b70) to warm gray-brown (about #7d6c66). Add 2 or 3 horizontal strata bands 8 to 20 studs thick. Keep the bleached tops, but warmer (about #d8c7a4). Put scree, 5 to 25 studs, along 60% of each base.

**7. The giant tree looks like molded plastic (M).** `landmark` 630,250,1035,600; `lift4` 1200,0,1600,460.
- A player sees smooth flat brown ribbons, straight stick branches that cross each other, and leaves like paper shards.
- References (`rage-05`, `wot-08`): bark grain, knots, dense layered crowns.
- Change: add a bark texture with dark grooves 4 to 10 studs apart, moss or violet growth on the roots, forked and tapered branch ends, and about twice the leaf clumps with a darker underside layer.

**8. Wrecks are clean boxes (M).** `lift16` 1085,255,1260,390; `lift24` 690,325,795,415.
- A player sees a gray block fist and a small heap of crates. Neither says "dead giant" or "crushed machine".
- References (`mm-03`, `wf-07`, `ac6-08`): torn plates, bent frames, cables, rust and soot.
- Change: add torn edges, exposed pistons and hanging cables, rust and scorch over about 40% of the surface, a 40 to 80 stud gouge behind each wreck, and debris round the base.

**9. The air view has no structure (A).** `air` 0,100,1600,900.
- A viewer sees same-sized rock lumps spread evenly, places as tiny specks, lift pads as gray squares with white patches, and one thin pale ridge snaking across the near half like a drawn line.
- References (`mwc-07`, `mwc-01`): large masses and clear open ground, joined by roads that lead the eye.
- Change: merge rocks into 4 or 5 large ranges and clear the space between. Draw dark or tan roads, 120 studs or wider, from each place to the tree. Widen each place's ground patch to about twice its size in its own tone. Break the thin ridge into 3 or 4 pieces of varied width, 60 studs or more.

**10. Small trees are identical lollipops in loose rows (A, plus M for one variant).** `lift16` 460,470,1135,550; `lift4` 550,465,765,555.
- A player sees copies of one little tree, evenly spaced, with thin trunks and no shade.
- References (`wot-02`, `cx-03`): groves of mixed height with bushes and grass at the feet.
- Change: vary scale from 0.7 to 1.6, cluster 5 to 9 with overlapping crowns, add 2 bush shapes, and a darker ground patch under each grove.

**11. Lift apron plates look like loose tiles (A).** `lift0` 80,570,480,900; `lift12` 130,570,480,900.
- A player sees flat gray rectangles with ragged, offset edges lying on the sand round the deck, and flat dark violet blots beside them (`lift0` 90,530,350,690).
- References (`wrf-00`, `ac6-10`): a solid raised edge with depth, and tracks with a pressed rim and shadow.
- Change: give the apron 2 to 4 studs of thickness or bury its outer edge under drifted sand. Make the blots real foot shapes, spaced as a walking trail, or remove them.

**12. The whole picture is bleached (A).** `lift0`, `lift12`, `lift8`.
- A player sees a high-key pastel frame where far rock, ground and sky merge. The average brightness of the playfield band is about 0.66 to 0.69, against about 0.27 to 0.34 in `wot-07`, `wot-10` and `r8`.
- References (`r8`, `wot-09`): bright sky, but deep shadows and saturated mid-tones.
- Change: keep the bright sky. Aim for a playfield average of about 0.50 to 0.55: lower exposure by about 0.2 to 0.3, lower the ambient fill so shadows are clearly darker, and use a lower, warmer sun.

## What each point under 8 needs for an 8

1. **Ground (4):** findings 1, 2, 3, 4, 10 and 11. Above all, a real dark-meadow and light-path contrast, and no stripes or pyramid flowers.
2. **Rocks (6):** finding 6: warm strata, warmer caps, scree on the bases.
3. **Buildings (6):** finding 5. Also add roof vents, doors, rust and yard clutter to the harbor sheds (`place` 40,500,540,710) so they are not plain blue boxes.
4. **Wrecks and landmarks (6):** findings 7 and 8.
5. **Color and light (5):** findings 12 and 1. Also change the ANTENNAS color from pale lavender (`lift24` 1250,62,1452,112), which is the ground's own color, to a strong one no other place uses.
6. **Lifts and stadium (7):** finding 11, and calm the crowd noise: fewer, larger color blocks per section and a darker shadow band under each tier (`lift24` 0,150,420,370).
7. **Readability (7):** the roads from finding 9, visible from the lifts, so a pilot sees which way leads where without reading signs.
8. **Air (5):** finding 9.
