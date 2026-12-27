# Old Fairground: critique

All pixel boxes are x0,y0,x1,y1 in the 1600x900 pictures. A = arrangement, color or light. M = needs a new mesh or picture.
Numbers to change are starting targets, judged by eye and a few color samples. They are not measured limits.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 3 | Hard-edged purple blotches on a flat mauve grain, faint tracks, and large bare stretches. |
| 2 | Rocks and cliffs | 4 | Good large shapes, but purple paint splats cover them and the same blocks repeat with blurred, banded faces. |
| 3 | Buildings and small things | 5 | Sheds and containers read well. The fair is a few dots, scrap stacks look like noise, and plants bury the harbor. |
| 4 | Wrecks and landmarks | 5 | The autumn tree is a clear landmark, but it looks smooth and plastic, and the wrecks are small grey or brown lumps. |
| 5 | Color and light | 4 | Mauve, violet, pale tan and pale blue all sit at similar values. Little shadow and no depth, and the violet fights the place colors. |
| 6 | Lifts, steel walls and the stadium | 7 | Clean lifts and a lively stadium. The crowd turns to speckle, the wall repeats as flat red plates, and the decks have no wear. |
| 7 | Readability in play | 6 | Signs and beams say where to go at once. Cover, slopes and ground are harder to tell apart, and some lifts face mostly empty hill. |
| 8 | Composition from the air | 5 | The tree is a strong center and the stadium frames it. Inside, blobs of similar size are spread evenly, with no routes or districts. |

## Findings, worst first

### 1. Purple splats on the ground and rocks (A)
- **Where:** `lift4` 780,300,1500,700; `lift0` 0,300,450,640; `lift8` 200,390,690,650; `lift28` 0,450,120,900 and 950,520,1150,580.
- **Player sees:** spilled paint. Saturated violet (about #362e84 and #545472 to #6e529a) with sharp jagged edges, on top of rock faces, down crevices and in pools on the sand. It is the first thing the eye lands on, and it looks like a missing or wrong texture.
- **References:** `wot-07`, `cx-09`: ground cover changes through soft, broken edges with tufts and pebbles over the seam, and rock stays rock-colored apart from dust at the foot.
- **Change:** no purple on any face steeper than about 30 degrees. Keep the dark violet within 10% of the mauve's value (now less than half as bright in spots). Blend each edge over 8 to 15 studs. Cut the violet area by about 60%.

### 2. Flat, empty ground (A, plus M for a second ground texture)
- **Where:** `lift12` 0,450,1600,640; `lift24` 0,350,700,700; `lift8` 0,150,450,450; `landmark` 0,620,1600,900.
- **Player sees:** one mauve grain over hundreds of studs. It reads as carpet or felt, not meadow. The "lavender meadows" are thin scattered dots. The tracks are a faint paler stripe, and no footprints are visible.
- **References:** `wf-04`, `cx-09`, `r8`: grass clumps, ruts with raised edges, stones in drifts, and two or three clearly different surfaces.
- **Change:** make meadow patches of low grass and lavender 80 to 300 studs across covering about 35% of open ground, against about 10% now by eye. Darken tracks 20 to 25% against the ground, 40 to 60 studs wide, with footprint decals about 20 studs long along them. Add pebble drifts at the foot of every rock.

### 3. The harbor is buried in giant crystals (A; M if the plant should read as lavender)
- **Where:** `place` 0,420,1500,900.
- **Player sees:** a field of blue-violet crystal spikes, the tallest well above a container, that hides containers, ships, quay and rails. It does not read as a harbor or as a plant. The same spikes stand in `lift20` 0,380,700,520.
- **References:** `mw5-00`: the ground of a fought-over place is open and the structures carry the shape. `wf-04`: plants are low and frame the route.
- **Change:** remove about 90% of the spikes inside the place's ground line. Scale the rest to 0.4 (6 to 8 studs high). Desaturate by about 30%. Ideally replace them with a soft-stemmed lavender clump.

### 4. Washed-out, same-value color and weak shadow (A)
- **Where:** `lift12` 0,200,1600,640; `lift8` 0,0,1600,500; `air` whole.
- **Player sees:** pastel haze. The sand (#ba9d97), the mauve (#b18ba0), the lit rock (#c8b394) and the sky are all light and soft, so hills merge into each other and into the ground.
- **References:** `wot-07`, `wf-04`, `rc07`: also bright daylight, but with dark shadow sides, a warm sun and cool distance.
- **Change:** the sky may stay bright. Lower the sun to 30 to 35 degrees so rocks and props throw long shadows. Set shaded faces to about 50% of the lit value. Make the ground 15 to 20% darker than the lit rock. Add distance haze from about 2,500 studs so far cliffs shift blue.

### 5. Rock faces are blurred, banded and copied (M)
- **Where:** `lift28` 1110,0,1600,390; `lift28` 180,135,1170,540; `lift16` 540,95,1090,360; `lift8` 850,0,1600,320.
- **Player sees:** stacked boxes with the same horizontal pale stripe, smeared grain up close, and the same block pieces side by side. The `lift28` right-hand tower looks like layered cardboard.
- **References:** `cx-09`, `wot-07`: vertical cracks, overhangs, fallen rubble at the base, and sharp strata of varying thickness.
- **Change:** add 2 or 3 new cliff meshes with vertical fissures and overhangs. Put a sharper detail texture on them, about 2x the present texel density. Rotate and scale neighbors by at least 25% so no two read alike. Add a rubble skirt 10 to 25 studs high.

### 6. The fair is nearly invisible (A, M for a few larger fair pieces)
- **Where:** `lift0` 640,400,800,455; `landmark` 530,570,970,620; `lift28` 0,390,200,450.
- **Player sees:** a few striped cones and two tiny wheels, a toy set in an empty plain. Nothing tells the player this arena is an old fair.
- **References:** `sl-11`, `mw5-00`: a settlement is dense, with a readable street, signs and awnings, even from far off.
- **Change:** within the size rules (50 studs, thin masts 80), build 2 or 3 tight fair clusters 500 to 800 studs across with 4 to 5 times the pieces: a 50-stud wheel, a coaster track, rows of 25-stud tents, 80-stud light masts with strings. Add trampled lanes and crushed stalls.

### 7. The tree looks like smooth plastic next to everything else (M)
- **Where:** `landmark` 610,250,1020,600; `lift4` 1190,0,1600,470.
- **Player sees:** bundled flat tan ribbons and hard orange triangles in a flat canopy. It is a low-poly toy against grainy, photo-textured rock.
- **References:** `rage-05`, `cx-03`: bark with texture and dark furrows, foliage with broken edges and inner shadow.
- **Change:** a bark texture with darker furrows (30 to 40% darker), 2 or 3 tiers of leaf cards with gaps, and a dark underside to the canopy. Add an old fair thing wrapped in the roots that reads from a lift.

### 8. Small tree groves look like stickers (A, M)
- **Where:** `lift16` 550,460,1010,545; `lift12` 830,395,940,460; `lift28` 0,550,265,660.
- **Player sees:** tight rows of red and yellow blob trees with thin black trunks, no visible contact shadow, on bare ground in the middle of the start view.
- **References:** `wf-04`: trees vary in height and spacing and have undergrowth and shadow at the foot.
- **Change:** vary scale from 0.6 to 1.4, spread each grove 2x wider, sink the trunks 1 to 2 studs, turn shadow casting on, and add grass and fallen leaves under them.

### 9. Wrecks do not read as dead giants (A, M)
- **Where:** `lift16` 1085,255,1260,440; `lift24` 690,330,800,420; `lift0` 825,345,950,430.
- **Player sees:** a stack of flat grey boxes (it takes a second to see a fist) and small brown or white lumps, each alone on clean ground.
- **References:** `mw5-05`, `cx-07`: large layered wreckage with exposed frames, scorch and debris around it.
- **Change:** make these 1.5 to 2.5x larger (dead giants may be bigger than a mech). Add panel breaks, rust and soot, a 100 to 200 stud scorch and debris ring, and bury each 15 to 25% into a raised rim of earth.

### 10. Scrap stacks look like noise (M)
- **Where:** `lift8` 1085,320,1310,445; `lift0` 405,310,490,345.
- **Player sees:** columns of fine speckle that shimmer in a still frame. They do not read as crushed cars.
- **References:** `wf-07`, `wf-08`: a crushed car keeps wheels, windows and one strong paint color.
- **Change:** build each stack from pieces 3 to 4x larger (car-sized, 13 studs), in 3 or 4 flat paint colors, with visible tires and dark gaps.

### 11. Water is a flat teal cut-out (A, M)
- **Where:** `lift20` 775,365,1600,600; `lift12` 400,365,680,395.
- **Player sees:** one even teal sheet with a speckle and a hard outline against violet. No shallows, shore or reflection.
- **References:** `cx-06`, `cx-04`: reflections, a wet dark bank, and foam or debris at the edge.
- **Change:** add a 20 to 40 stud shore band of wet sand and stones, a lighter shallow ring, more reflectance and less speckle, plus a few half-sunk fair pieces.

### 12. The inside of the arena has no plan from the air (A)
- **Where:** `air` 0,180,1600,900.
- **Player sees:** rocks, violet blobs, pads and ponds of similar size sprinkled evenly. Routes and districts hardly show, apart from the tree and one ridge arc.
- **References:** `mwc-01`, `wrf-04`: a few large masses, clear corridors between them and roads that join the places.
- **Change:** merge small rocks into 5 to 7 large ridges, draw 80 to 120 stud wide dirt roads from each place to the tree, and give each place's surroundings its own ground value.

## What each point needs for an 8

1. **Ground:** findings 1 and 2. Soft seams, no violet on steep faces, two or three distinct surfaces, about 35% planted, readable tracks and footprints, pebbles at rock feet, and the shore from 11.
2. **Rocks and cliffs:** remove the splats (1), add 2 or 3 new cliff meshes with fissures and overhangs, double the texture sharpness, add rubble skirts, and leave no two neighbors alike (5).
3. **Buildings and small things:** clear the harbor (3), make the fair 4 to 5 times denser with a wheel and a coaster (6), rebuild the scrap stacks (10) and plant the groves properly (8).
4. **Wrecks and landmarks:** texture and layer the tree (7). Make the wrecks larger, broken, scorched and bedded in (9), so that each can be named from a lift.
5. **Color and light:** finding 4. Shaded sides at about half the lit value, a lower warm sun, ground 15 to 20% darker than lit rock, blue distance haze, and much less violet.
6. **Lifts, walls and stadium:** calm the crowd into blocks of color with less per-pixel contrast, break the red wall every 300 to 500 studs with buttresses, gates and dents, and add scratches, oil and scorch to about 20% of each lift deck.
7. **Readability:** make cover darker and more contrasted than the ground (4), remove clutter that hides structures (3), draw roads to the places (12), and in `lift12`, `lift24` and `lift8` put a mid-sized piece of cover 300 to 800 studs ahead.
8. **Composition:** finding 12.
