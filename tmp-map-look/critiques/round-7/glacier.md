# Glacier Steps: critique

All pixel boxes are x1,y1,x2,y2 in the 1600 x 900 pictures. L is mean brightness, 0 to 255. (A) = arrangement, color or light. (M) = needs a new mesh or picture. Numbers to change are targets to try, not engine settings I have seen.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 5 | Large white sheets with soft grey-blue blotches, flat decal "puddles", static-like gravel, teal lakes with cut-out edges, no tracks |
| 2 | Rocks and cliffs | 6 | Good big shapes and ledges, but repeated blocks, soft smeared texture and one blue from near to far |
| 3 | Buildings and small things | 5 | The town works; the camps elsewhere look like dropped toys, and surfaces are plain flat color |
| 4 | Wrecks and landmarks | 5 | The wave has a strong outline but looks like molded plastic; dead mechs are plain tan boxes; car stacks are grain |
| 5 | Color and light | 5 | Cyan sky, cyan rock, blue-white snow; snow is almost white while some lift pads are almost black |
| 6 | Lifts, steel walls, stadium | 7 | The lift pad is the best made thing here and the stands look full; the wall below them is flat orange panels |
| 7 | Readability in play | 6 | Signs and beams say where to go; without them ice looks like ice everywhere, and cover does not separate from background |
| 8 | Composition from the air | 5 | Clear ring and a center, but a blue-white speckle where no place stands out and the paths are hard to follow |

## Findings, worst first

1. **Empty white snow** (A for tone and placement, M for a better snow texture). lift4 880,230,1600,600; lift24 850,430,1600,620; lift8 0,440,700,640.
   Player sees: a white sheet (L 214 to 225, spread only 17 to 23) with blurry grey-blue stains. No scale, no slope, no path.
   References: wot-06 and rc06 keep snow mid-bright with drifts, shadowed hollows, dry grass, twigs, tracks.
   Change: snow down to L 185 to 200. Replace the blotches with drift ridges along the slope. Put trodden paths and mech footprints (about 30 to 40 studs long) from each lift to each place. Add a rock, rubble or grass group every 250 to 400 studs.

2. **Lift starts in black shadow** (A). lift16 0,520,1600,900; lift12 0,500,1600,900.
   Player sees: the first view of the match has their own mech and pad nearly black (L 36 and 44, against about 105 on lift0 and lift8) under a glaring sky. Snow and rock in front turn navy.
   References: rc00 shade is dark but the mech and pad stay readable.
   Change: raise the shade so the pad is at L 70 or more on these two (more outdoor ambient, or move or lower the cliff behind them, or two pad lamps).

3. **Everything is the same blue** (A). lift28 0,0,1600,560; lift12 0,0,1600,620; air.
   Player sees: sky, cliffs, far mountains, lakes and shadows merge. Near and far cliffs have the same strength.
   References: wot-07 and wot-02 have warm-grey rock against blue sky; rc06 has dark rock against pale snow.
   Change: move cliff rock toward grey-slate (saturation down about 35 percent, value down about 15 percent), keep saturated blue for ice and the wave. Fade far rock toward pale sky. Warm the sunlight slightly and keep shadows blue.

4. **The frozen wave looks like a plastic shell** (M). landmark 610,10,1035,525.
   Player sees: smooth toy surface, evenly spaced painted white stripes, smooth cone icicles, and a jagged stair-step edge where light blue meets dark blue. It is much smoother than the rock beside it.
   References: the walls in rc03 are simple but faceted with depth; the large forms in wot and ac6 have broken surface at several sizes.
   Change: new surface with ice facets and cracks, uneven stripe spacing and width (3 sizes), foam chunks and broken icicles of 3 lengths along the lip, snow and fallen ice heaped at the foot, and a soft gradient instead of the stepped color edge.

5. **One cliff reads as a stacked block wall** (A for placement, M for 2 or 3 more cliff pieces). lift28 0,190,1600,560.
   Player sees: from the lift, rows of near-equal square blocks fill the whole width. No gap or ramp shows, so no way forward.
   References: rc00 and wot-02 cliffs have tall vertical splits, different heights and scree at the foot.
   Change: rotate and scale neighbor pieces by different amounts (0.7 to 1.5), break the top line with at least two height jumps of 40 studs or more, add one visible cut or ramp at least 150 studs wide, and heap rubble along the foot.

6. **Camps look like scattered toys** (A). lift0 410,450,710,540; lift16 720,420,1000,510; lift8 30,380,110,440 and 600,450,790,500; lift24 620,410,800,500.
   Player sees: bright orange, yellow and red bits, thin rails and poles lying loose on white. It reads as confetti, not as something a mech crushed.
   References: sl-11 and cx-02 group small things around streets, walls and heaps.
   Change: pack each camp to about half its spread, give it a dark trodden ground patch and one yard fence or road, flatten some items inside footprints, and mute all but one accent color by about 30 percent.

7. **Dead mechs are plain boxes** (M). landmark 0,600,345,850; lift20 815,315,925,410; lift4 0,400,300,500.
   Player sees: smooth tan slabs with a few dark slots. No torn metal, machinery, soot or snow. From a lift it is a pile of cartons.
   References: ac6-08 and mw5-05 show layered plates, exposed frames, cables, scorch.
   Change: add open joints with frames and hoses, torn plate edges, darker grimy paint with 3 tones, scorch at the breaks, snow on top faces and a gouge in the snow behind it.

8. **Car stacks are grain** (M). lift24 190,265,545,465; lift0 140,290,570,430.
   Player sees: brown-grey columns of hundreds of thin slices that shimmer into noise. No single car can be picked out, and the flat towers look copied.
   References: wf-07 and wf-08 keep separate cars with their own paint and dents.
   Change: a heap piece with fewer, fatter crushed cars (each about 13 x 5 studs), 4 to 5 clear paint colors, gaps between them, snow caps, and leaning, uneven heights.

9. **Flat ice "puddles" and static gravel** (M). place 440,620,620,790 and 350,815,620,900; place 0,600,1600,900.
   Player sees: two rounded figure-eight shapes with rings lying on the snow like stickers, and a fine grey speckle like TV static around them.
   References: wot-07 ground has stones, ruts and soil at more than one size.
   Change: remove the two shapes or remake them as sunken cracked ice with a snow rim. Make the gravel grain about 3 times larger at half the contrast.

10. **Lakes are flat teal cut-outs** (A for shore dressing, M for the water picture). lift0 0,380,380,540; lift8 600,355,900,420; lift24 640,360,1000,430.
    Player sees: one flat teal with a fine dot pattern, hard edge to the snow, no reflection.
    References: cx-06 water reflects and has a wet, broken shore.
    Change: deeper blue in the middle and paler at the edge, some sky reflection, a 15 to 30 stud rim of snow lips and broken floes all round.

11. **Near rock is smeared** (M). lift20 0,450,340,800; lift12 0,170,420,700.
    Player sees: the cliff next to the lift is a soft, mottled blur on big flat facets.
    References: wot-02 and wot-07 keep sharp cracks and strata close up.
    Change: a sharper rock texture or a detail layer tiled every 30 to 50 studs, with horizontal strata, and snow resting on the ledges.

12. **From the air the places disappear** (A). air 100,330,1600,890.
    Player sees: blue-white speckle. Power plant, tank farm, build site and trains can hardly be found under their signs. Grey square pads and hard-edged darker snow polygons stand out more than the places.
    References: mwc-07 shows roads and built areas as clear shapes against terrain.
    Change: give each place a darker ground plate at least 900 studs across with its color line wide enough to see from here, join the places with trodden roads, and remove the polygon tone patches.

## What each point needs for an 8

1. **Ground:** findings 1, 9 and 10. Also break up the pine clumps: 3 tree shapes, sizes 0.6 to 1.4, fallen and snapped ones, because the same bright tree now repeats in tight patches (lift16 200,350,660,540).
2. **Rocks and cliffs:** findings 3, 5 and 11.
3. **Buildings and small things:** finding 6. Add dirt, window detail and snow to the town's roofs and walls, and several houses stamped flat inside footprints (place 400,390,1200,640).
4. **Wrecks and landmarks:** findings 4, 7 and 8.
5. **Color and light:** findings 2 and 3, and snow at L 185 to 200 so that effects and light-colored mechs still stand out.
6. **Lifts, steel walls, stadium:** break the orange wall (lift8 0,280,320,350; lift24 1200,290,1600,360) with ribs, bolts, dents, scrape marks and snow at its foot, and darken it about 15 percent.
7. **Readability:** findings 3, 5 and 6. Cover should be clearly darker than the ground, and each place should show its color on the ground from a lift.
8. **Air:** finding 12, plus wider routes of trodden snow between the cliff bands.
