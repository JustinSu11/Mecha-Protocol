# Watch Hill: critique

Pixel boxes are x1,y1,x2,y2 in the 1600x900 pictures. Stills only, so flicker could not be judged.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | **5** | Large areas are one flat green with a fine noise, soft or hard-edged blotches, thin grass rows and visible terrace steps. |
| 2 | Rocks and cliffs | **6** | The layered pillars and ridges are good, but boulders look set on top of the grass, and near faces are smeared. |
| 3 | Buildings and small things | **6** | The villages read at once, but they are sparse, clean boxes, the build site is bare grey frames, and the trees look like toys. |
| 4 | Wrecks and landmarks | **7** | The one-eyed giant is a strong, unique landmark. The fallen robots are clean tan boxes. |
| 5 | Color and light | **6** | Bright and clear, but the middle values are flat: no depth haze, weak contact shadow, one green everywhere. |
| 6 | Lifts, steel walls, stadium | **8** | The lift deck holds up against the references, and the walls, towers, screens and crowd make a convincing stadium. |
| 7 | Readability in play | **8** | Colored beams and signs, the giant on its hill and big rock cover show where you are and where to go. |
| 8 | Composition from the air | **6** | Rock clumps and lift pads are sprinkled evenly, the hill looks like a contour map, and outside the wall is an empty plane. |

## Findings, worst first

1. **Boulders hover** (A). `lift12` 150,390,360,565; `lift4` 1210,345,1430,585; `lift16` 115,320,370,515; `lift0` 0,365,100,465.
   - Seen: the rock ends in a hard undercut edge on smooth grass, with a slanted underside (`lift12`), no contact shadow and no rubble. It reads as floating or dropped there.
   - References (`wot-10`, `wot-02`): rock comes out of the soil, with scree and grass over the seam.
   - Change: sink each boulder 15 to 25 % of its height, so its widest part is at or near the ground. Add a dirt ring 1.2 to 1.4 times the footprint and 4 to 8 broken blocks (5 to 15 % of its size). Add a darkening of about 30 % at the contact.

2. **Ground is a flat green carpet** (M for the textures, A for placing). `landmark` 0,450,1130,900; `lift28` 0,270,700,640; `lift20` 0,300,650,600.
   - Seen: hundreds of studs of the same olive-green with a woven-looking grain. Tracks are faint tan smears. I see no footprints or ruts in the open ground.
   - References (`wot-07`, `wf-04`, `r8`): soil, gravel, grass and rut textures meet every few vehicle lengths, and stones and tufts have real relief.
   - Change: at least 4 ground materials (grass, dry grass, bare soil, chalk gravel). No single one covers more than about 200 x 200 studs unbroken. Use 2 to 3 times more tuft groups, in irregular patches. Make tracks 30 to 50 studs wide with darker ruts, and add mech footprints along them.

3. **Terrace steps on the hill** (A). `air` 480,300,1000,620; `lift8` 620,230,1450,500; `lift12` 960,260,1420,400; `lift20` 600,230,900,330.
   - Seen: evenly spaced horizontal stripes up the central hill, like a voxel contour map.
   - References (`r8`): slopes are smooth, broken by a few large ledges.
   - Change: smooth the terrain so no regular step is left. If ledges are wanted, make 2 or 3 irregular rock ledges at least 20 studs high.

4. **Rock patches look like torn-out holes or decals** (A, M for a lip piece). `lift28` 415,420,935,535 and 1190,440,1500,560; `landmark` 400,420,900,515.
   - Seen: pale, jagged, nearly flat shapes cut into the grass, with a paper-like outline.
   - References (`wot-10`): a ledge has an overhang that casts a shadow, fallen blocks below and grass hanging over the top.
   - Change: put rock meshes along the upper lip, 8 to 15 studs proud. Add rubble along 50 % or more of the foot, and a 30 to 60 stud soil-and-gravel blend instead of the hard edge.

5. **Near cliff faces are smeared** (M). `lift12` 1060,350,1600,720; `lift24` 0,320,330,700; `lift8` 100,440,560,510.
   - Seen: blurred grey-olive blotches, melted-looking dark hollows and a dark green band at the foot. It looks much softer than the lift deck beside it.
   - References (`wot-02`, `cx-09`): sharp strata, cracks and lit edges at close range.
   - Change: about 2 times the texture density on faces within 500 studs of a lift (or a detail normal map with a repeat of 20 to 40 studs). Keep shaded faces chalk-grey, not olive, and about 15 to 20 % lighter.

6. **Flat color and light** (A). `landmark` whole frame; `lift20` 0,250,1600,620; `lift28` 0,250,1100,600.
   - Seen: near and far have the same contrast and saturation. Grass is one middle value, and things barely sit in shadow.
   - References (`r8`, `wot-07`): a warm low sun, long dark shadows, and blue haze that separates each ridge.
   - Change, keeping the bright sky: sun elevation about 30 to 40 degrees. Shadowed ground about 35 % darker than lit ground. Haze that starts near 2,000 studs and reaches about 30 % at 10,000. Warmer sunlit grass against cooler shade.

7. **Toy trees** (M). `lift8` 600,345,830,550; `lift28` 820,270,1080,410; `lift0` 70,465,200,560; `landmark` 1275,490,1440,555.
   - Seen: saturated green faceted blobs and stacked cones on stick trunks, evenly lit, spaced like game pieces. The style does not match the textured rock.
   - References (`wot-07`, `wf-04`): ragged, darker crowns in dense groves with undergrowth.
   - Change: leaf-card or much more broken crowns with smooth shading, saturation down about 25 %, sizes from 0.7 to 1.4, groves of 8 to 20 with overlapping crowns and bushes at the foot.

8. **Stones laid in strings** (A). `lift0` 120,560,170,645; `lift20` 440,470,530,540 and 990,500,1140,540; `lift8` 830,530,900,565 and 1380,480,1560,500.
   - Seen: lines of same-size grey shards, one running straight into a tree trunk. They look like a scripted scatter.
   - References: debris fans out below the rock it fell from.
   - Change: only place clusters at rock bases and track edges: 5 to 15 stones, sizes 1:4, denser toward the rock. No lines.

9. **Build site is unfinished-looking** (M). `place` 555,450,1130,670; flat purple bars 1085,530,1150,570; printed marks 1240,770,1450,890.
   - Seen: a plain grey lattice of identical slabs on an even tan disc, purple blocks lying like markers, and flat squiggles on the sand.
   - References (`cx-01`, `cx-05`): buildings with broken edges, several materials, rust and stored goods.
   - Change: break 2 or 3 bays of the frame. Add rebar, tarps, scaffold, stacked material and cabins in 3 or more colors. Give the footprints depth (a rim and shade).

10. **Even sprinkle from the air** (A). `air` 0,280,1600,900; the plane outside the wall 0,0,1600,200.
    - Seen: similar rock clumps and identical square pads at similar spacing all over, and no road net that ties the places together. Outside is one flat grey-green with grey rock models on it.
    - References (`mwc-07`, `mb-03`): a few big masses, clear roads and open fields between them.
    - Change: merge small clumps into fewer, larger groups (remove about a third of the singles). Draw 40 to 60 stud roads from place to place. Vary the ground around the pads. Give the outer plane 2 or 3 tones and hills.

11. **Fallen robots are clean boxes** (M). `lift0` 720,360,880,465; `lift4` 690,325,870,450; `lift16` 670,300,750,380.
    - Seen: one pale tan from top to bottom, no holes or burns, so it reads as a stack of crates.
    - References (`ac6-08`, `mm-02`): rust, torn plates, bare frame and dark inner parts.
    - Change: add 2 darker materials, scorch on 20 to 30 % of the surface, 2 or 3 torn-open sections with visible inner structure, and a gouge in the ground behind it.

12. **Dark flat green patch** (A). `place` 195,370,400,465.
    - Seen: a saturated, near-black green area with a smooth outline, like a pond of paint beside the sand.
    - Change: bring it within about 15 % of the brightness of the grass around it, and break its outline with rock, tufts and soil.

## What each point under 8 needs for an 8

- **Ground (5):** findings 2, 3, 4, 8 and 12.
- **Rocks and cliffs (6):** findings 1, 4 and 5.
- **Buildings and small things (6):** finding 9. Also finding 7 for the trees. Each village needs streets, fences and yard clutter that show at lift distance, plus some flattened or leaning houses with footprints through them.
- **Wrecks and landmarks (7):** finding 11. Also give the foot of the giant's hill some large fallen parts of the giant, so that it does not sit on a bare mound (`landmark` 400,380,1100,520).
- **Color and light (6):** finding 6, and the olive shade in finding 5.
- **Composition from the air (6):** finding 10 and finding 3.
