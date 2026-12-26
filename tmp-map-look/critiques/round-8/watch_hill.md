# Watch Hill: critique

Pixel boxes are x1,y1-x2,y2 in the 1600x900 pictures. A = arrangement, color or light. M = new mesh or picture. I found no missing, white or clearly hovering objects. Flicker can't be judged from stills.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 4 | Smooth, almost grainless lawn in two or three greens, stepped slopes, flowers as flat discs, hardly any tracks. |
| 2 | Rocks and cliffs | 5 | Strong silhouettes, but mottled smeared faces, dark blotches, painted-looking white bands and some plain blocks. |
| 3 | Buildings and small things | 4 | Toy clusters of a few identical houses on bare grass, and a build site that reads as a greybox. |
| 4 | Wrecks and landmarks | 6 | The one-eyed giant is unmistakable and good. The fallen robots are clean, one-colored and undisturbed. |
| 5 | Color and light | 5 | Cheerful and clear, but pale rock and lime grass wash together with weak shade and little depth. |
| 6 | Lifts, steel walls and stadium | 7 | The lift deck, masts, screens and crowd are the best work. The wall and stands repeat, and the ground meets them bare. |
| 7 | Readability in play | 6 | Signs and colored beams tell you where to go. The places under them are tiny and pale, and signs stack over each other and over the giant. |
| 8 | Composition from the air | 5 | A clear center and ring, but a huge empty green dome and evenly sprinkled rocks and pads. |

## Findings, worst first

1. **M+A. The ground is flat paint.** lift16 0,420-520,620; lift28 0,400-560,800; landmark 0,440-1600,640.
   - Seen: wide lime and pale green areas with soft-edged patches, no soil, pebbles or grain, and path blotches that lead nowhere.
   - References (wot-07, wf-04, r8, cx-07): broken soil, gravel, rock debris, grass clumps with shade, and clear tracks.
   - Change: add a grass picture with visible grain every 8-16 studs. Darken and dull the grass from about RGB 146,186,109 to about 112,138,74. Make 25-30% of the open ground soil, gravel or chalk scree, mostly at cliff feet. Run tracks 40-60 studs wide with hard ruts and mech footprints between the places. Put grass tufts and stones in clumps, about 1 group per 100x100 studs.

2. **M. The slopes are stairs.** air 150,250-850,650; landmark 0,400-900,600; lift8 250,200-1400,420.
   - Seen: regular contour stripes and terraces over the whole central hill, like an unsmoothed voxel map.
   - References (r8, wot-10): smooth rolls, broken only by rock ledges.
   - Change: smooth the terrain so that no regular step shows (under 1 stud of ripple), and keep real breaks only as rock ledges 20-40 studs high.

3. **A. The middle is empty.** air 250,230-1080,800; landmark 0,460-1100,760.
   - Seen: a bare green dome about half the arena's visible width, with a few thin rock strips and no cover.
   - References (mwc-01, mwc-07, r8): gullies, roads, tree belts and ruins break up open ground.
   - Change: add 10-14 cover groups of 60-120 studs high on the slopes, 3-4 gullies or tracks running up to the giant, and tree groves of 15-30 trees. Leave no open stretch over about 1,000 studs.

4. **A. The towns are loose toys.** lift20 775,450-950,505; lift8 250,470-640,545; lift0 960,445-1110,475; lift24 895,420-1190,480.
   - Seen: 5-10 small houses alone on grass, with no street, yard or damage. The lift20 group sits on a darker green disc with a visible round edge.
   - References (sl-11, cx-01): connected streets, walls, poles, clutter and rubble.
   - Change: 25-40 buildings per town along 2 streets, with paving or soil under them, cars, lamps and fences, about a third crushed, and mech footprints running through. Break up the round edge of the green disc.

5. **A. Dark blotches on the cliffs.** lift12 1180,470-1490,620.
   - Seen: two or three jagged, flat olive-black patches that look like stains or holes in the texture.
   - References (cx-09, wot-02): dark areas follow real cracks and overhangs.
   - Change: remove the patches or lighten them to within 20% of the rock's brightness. Use dark only inside a modeled recess. Look for the same on lift24 40,350-200,560.

6. **M. The cliff surface is weak.** lift0 950,0-1600,500; lift24 920,0-1600,340; lift4 0,40-500,440.
   - Seen: a grey speckle that smears on the faces, the same block repeated in rows, and ruler-straight white bands.
   - References (cx-09, wot-07): layered strata with deep vertical cracks, ledges, scree at the foot and color that varies across a face.
   - Change: a chalk picture with strata and cracks at one texel size on every face. Use 3-4 cliff modules with random turn and scale (0.8-1.3). Make the bands broken and uneven, with 30% gaps. Add scree 10-30 studs high along the feet.

7. **M. The build site looks unfinished.** place 555,455-1070,670.
   - Seen: one grey-green slab frame in a single color, reading as placeholder blocks.
   - References (wrf-06, cx-02): steel, concrete with rebar, rust, containers and colored machines.
   - Change: split it into 3-4 broken buildings no higher than 50 studs, with at least 4 materials (concrete, rusty steel, yellow plant, sheeting), tilted slabs and rubble. Replace the magenta boxes at 1085,530-1150,570 with a painted line or barriers.

8. **A. The light is flat and washed.** lift16, lift0 660,150-1600,520, and air.
   - Seen: sunlit chalk, grass and sky are all near the same high brightness, and far things are as crisp and pale as near ones.
   - References (r8, wot-07): darker ground under a bright sky, clear shadow sides, and bluer distance.
   - Change: keep the bright sky. Lower sunlit rock from about 196 to 170 of 255 and warm it, make shade sides 35-45% darker than lit sides, and add light blue haze starting near 3,000 studs, at about 25% by 10,000.

9. **M+A. The flowers are confetti.** place 370,640-1550,900; landmark 0,620-1600,900.
   - Seen: flat red, yellow and white discs, evenly dotted, also thick on the bare dirt of the build site.
   - References (wot-03, cx-07): tufts of grass with a few small blooms.
   - Change: remove all flowers from dirt places. Cut their number by about 60% and their size by 30%, and set them inside grass tufts.

10. **M+A. Odd pieces.** lift8 905,400-1015,490; landmark 785,645-850,745.
    - Seen: a plain dark box standing in the ledge, and a bright green smear running down a cliff like spilled paint.
    - References (wot-02): irregular crowns, and moss only on flat tops.
    - Change: swap the box for a rock with a broken top in the same color as its neighbors. Limit green to faces within 35 degrees of flat.

11. **A. Signs pile up.** lift20 655,140-925,200; lift12 775,100-965,330; lift16 745,100-1115,355.
    - Seen: signs and beams stack in one column and cover the giant, the best landmark for finding your way.
    - References (mwc-00, wrf-05): small markers, with the view kept clear.
    - Change: beyond about 3,000 studs show only the 40x40 icon, keep 10 px between signs, and keep them off the giant's outline.

12. **M+A. The wrecks look placed, not fallen.** lift0 705,340-880,465; lift4 690,320-865,450.
    - Seen: a clean tan robot sitting on a flat lawn with a tidy debris pad.
    - References (mm-02, cx-03): rust, scorch, torn plates, a furrow in the ground.
    - Change: two or three paint colors with rust and soot on at least 30%, sink it 10-15%, add a scorched soil ring and a drag furrow 150-300 studs long, and scatter parts over 3 times the body's width.

## What each point needs for an 8

1. **Ground (4):** findings 1, 2 and 9, plus soil and scree transitions at every cliff and wall.
2. **Rocks (5):** findings 5, 6 and 10.
3. **Buildings and small things (4):** findings 4 and 7. Every place needs ground of its own, streets or yards, and at least 4 kinds of small things in groups.
4. **Wrecks and landmarks (6):** finding 12. Add 2 more large wrecks near the hill, and give the giant's foot debris, roots and a broken path, so it sits in the hill.
5. **Color and light (5):** finding 8 and the grass color in finding 1.
6. **Lifts, walls, stadium (7):** break the wall every 500-800 studs with a gate, buttress or damage. Put soil, rubble and tire stacks along its foot. Vary the crowd blocks more. Give the flat green land outside the stadium (air 0,0-1600,200) haze or terrain.
7. **Readability (6):** finding 11, places built 2-3 times as large and dense with their color on 2-3 big things each, and tracks that lead from each lift to the nearest places.
8. **Air (5):** finding 3, place patches clearly larger than the lift pads, roads joining places to the center, and rocks gathered into a few ridges with open lanes between them.
