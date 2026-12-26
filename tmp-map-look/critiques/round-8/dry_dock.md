# Dry Dock: critique

Judged from the 11 screenshots only, beside `refs/` and `robocraft/` (side-by-sides are in `work/cmp_*.jpg`). 8 means "could stand beside the references without looking worse".

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 5 | One pink grain nearly everywhere, soft painted bands and white blobs, pale thin plants, almost no tracks. |
| 2 | Rocks and cliffs | 6 | Strong silhouettes and a good arch, but ruler-flat pale stripes, blotchy or smooth faces, and pinnacles of a different pink. |
| 3 | Buildings and small things | 5 | The tank farm works. Elsewhere there are toy houses on bare sand, pipes like crayons and junk heaps like TV static. |
| 4 | Wrecks and landmarks | 5 | The arch reads at once. The dead robots read as clean grey blocks set down on the sand. |
| 5 | Color and light | 5 | Pink ground, pink-brown rock and pink arch merge. Shade turns purple. There is no distance depth. |
| 6 | Lifts, steel walls, stadium | 7 | The lift deck is close to the references. The stands are confetti noise and the wall is one repeated panel. |
| 7 | Readability in play | 6 | Signs and beams show where to go. Cover and lanes are hard to separate from the ground, and some place colors are twins. |
| 8 | Composition from the air | 6 | There is a clear centre and ring. The rest is evenly scattered rock, blotches and stamp-like pads. |

## Findings, worst first

**1. The ground is one flat pink (A + M).** `lift20.jpg`, box 0,420,1600,580; also `lift0.jpg` 0,400,1600,720.
- Player sees: a uniform speckled pink carpet (mean RGB 208,148,164) with soft darker stripes that look like paint, not wheel ruts or riverbeds.
- References: `wot-00`, `wf-04` and `rage-00` change material every few mech lengths: cracked plates, gravel, ruts with raised edges.
- Change: add at least 3 materials besides sand (cracked salt crust with polygon cracks 15-40 studs across, gravel and shell bed, dark hard mud), each covering 10-20% of open ground. Drop sand saturation from 0.29 to about 0.22 and warm the hue from 344° to about 5-10°. Give tracks two ruts with lighter rims, 8-12 studs wide, on the routes between places. Cracks, gravel and ruts need new pictures (M); colour is A.

**2. Rock, arch and ground sit in one pink family (A).** `landmark.jpg` 490,240,1240,650; `lift24.jpg` 480,0,1220,430.
- Player sees: the arch and pinnacles are pink-violet (about 341°), unlike the brown-red shelves (about 0-6°). They look like pink plaster or tinted by haze, and they melt into the sand's hue.
- References: `wot-00`, `rage-00` and `cx-09` keep rock and ground apart in value and temperature, and the hero rock is the richest thing in view.
- Change: move the arch and pinnacles to the shelf hue (5-12°). Make lit rock about 30% darker than lit sand everywhere (luma about 115 against 160). Give the arch a dark underside and a salt-white foot so that it stands out.

**3. White salt looks like spilled paint (A + M).** `air.jpg` 130,330,1350,720; `landmark.jpg` 1110,720,1600,900; `lift12.jpg` 660,420,1100,540.
- Player sees: white cloud-shaped blobs with mushy edges, scattered evenly. They could be snow or missing texture.
- References: `rc06` shows white ground with form and shadow. `wot-05` breaks patch edges with stones and tracks.
- Change: gather salt into 3-5 large basins in the low ground instead of dozens of blobs. Give them a cracked-crust picture and a 3-6 stud broken rim (M). Lower white to about 85% value.

**4. Dead robots are clean grey blocks (M + A).** `lift16.jpg` 1005,240,1180,420 (the "K-32" box); `lift0.jpg` 1245,120,1600,420; `lift4.jpg` 655,275,820,395.
- Player sees: tidy flat-grey boxes, tipped over. The K-32 one reads as an air-conditioner unit, not a fallen giant. No scorch, no torn edges, and sand barely banks against them.
- References: `mw5-05`, `cx-02` and `rage-11` show wrecks with broken outlines, bare frames, cables, rust and black burns.
- Change: give each wreck at least one unmistakable body part (hand, head or leg with a joint) longer than 60 studs, and torn plates and open frame on at least 30% of its outline. Make 30-40% of the surface rust or soot. Bury 15-30% and heap a sand drift 10-20 studs high on one side.

**5. Small buildings are toys dropped on sand (A).** `lift28.jpg` 1025,395,1165,465; `lift12.jpg` 210,430,465,575.
- Player sees: a model church with houses about a tenth of the mech pad wide, with no street, yard, shadow or footprint. Seen through the rock window are identical turquoise sheds.
- The size rule is fine. The grouping is not. `wrf-06` and `mw5-00` set small things into streets, fences, lamps and paving that fill the space.
- Change: make each cluster cover at least 250 x 250 studs with a paved or dirt base, roads, 26-stud lamps, cars and 3+ building shapes. Add crushed houses and footprint trails through it. Do not leave a lone cluster under 150 studs wide.

**6. Junk heaps are TV static (M).** `landmark.jpg` 795,545,935,635; `lift24.jpg` 785,320,865,385 and 1195,320,1275,400; `air.jpg` 830,170,890,210.
- Player sees: grey-blue speckled columns that shimmer as noise. No car can be made out, and they look like a broken texture.
- References: `wf-07` and `cx-06` keep big readable shapes first and detail second.
- Change: build the stacks from whole crushed cars 13 studs long, 4-6 per tier, in 3-4 flat paint colours with 2-3 stud dark gaps and a few jutting wheels and doors. Use a distant version with large colour blocks, not per-piece speckle.

**7. Rock stripes and surfaces look painted on (M).** `lift12.jpg` 0,220,570,620; `lift28.jpg` 0,130,780,750; `place.jpg` 1000,0,1600,900.
- Player sees: pale stripes of constant height and hard edge running across every rock, dark maroon camouflage blotches on the near cliff, and at the tank farm a near-camera face that is a smooth pale lump.
- References: in `wot-02`, `wot-07` and `cx-09`, strata follow ledges, vary in thickness and carry cracks and fallen rubble.
- Change: vary stripe thickness 3-20 studs, break at least a third of each stripe, and put a ledge or notch 3-8 studs deep on its edge. Cut the blotch contrast by half. Add a second detail layer (cracks 2-8 studs) on faces within 300 studs of play.

**8. No depth, and shade goes purple (A).** `lift20.jpg` 0,600,330,900; `landmark.jpg` 670,430,1100,620; `lift16.jpg` 0,230,1600,420.
- Player sees: far rocks as contrasty and saturated as near ones, so the middle distance is a jumble. Near shadows are flat plum (101,63,90, hue 318°).
- References: `wot-00`, `rage-00` and `wrf-06` fade distant layers toward the sky and keep shadows cool-neutral with bounce light.
- Change: add haze starting about 1,500 studs that takes 35-45% of contrast away by 8,000 studs, tinted pale warm blue, not pink. Set ambient shade toward blue-grey (hue 230-260°, saturation under 0.2) and lift it about 15%.

**9. Cover and lanes do not stand out (A).** `lift16.jpg` 0,300,1600,540; `lift24.jpg` 0,330,1600,560.
- Player sees: dozens of similar mid-sized rocks and rubble at all distances. It is hard to tell which would hide a 100-stud mech and where the lane runs.
- References: `r8` and `rc00` show paths as a different ground colour, and walls as big dark masses with clear gaps.
- Change: merge or remove about a third of the 40-80 stud rock pieces. Make cover either clearly over 100 studs or under 20. Run a continuous track material 40+ studs wide from each lift toward the centre.

**10. Stamp-like pads and a patchy overview (A).** `air.jpg` 0,620,130,700, 480,700,570,770, 830,660,900,720, 1150,640,1240,700; `landmark.jpg` 800,655,1110,705.
- Player sees: from above, identical grey squares with pink holes, evenly spaced, which look like missing textures. Up close, pink patches cut into the deck with hard shapes.
- References: the bases in `rc00` and `rc01` are deliberate, ringed and sit in shaped ground.
- Change: replace the pink patches on the deck with thin sand drifts only along 1-2 edges, covering under 15%. Ring each pad with 30-60 studs of packed dirt, ruts and debris so that it belongs to the ground.

**11. Twin place colors (A).** `air.jpg` 25,0,1600,720; `lift28.jpg` 65,0,700,260; `lift4.jpg` 600,0,1520,300.
- Player sees: Town green against Dead Mech lime; Tank Farm crimson against Containers red; Build Site magenta against Car Stacks purple; Quarry pale grey against Antennas pale lavender. The last two nearly vanish into the sky.
- References: `r8` and `rc01` use few, far-apart signal colors.
- Change: keep hues at least 35° apart where possible, and where ten hues can't be, separate the pair by strong value (dark against light). Give Quarry and Antennas saturation of at least 0.6 or a dark plate.

**12. Stands are noise and the wall repeats (M + A).** `lift8.jpg` 0,60,680,380; `place.jpg` 90,230,1180,370.
- Player sees: one-pixel confetti for a crowd, and the same orange panel all the way round.
- References: `rc01` and `wrf-00` break large walls with deep structure and a few big lights.
- Change: group the crowd into colour blocks of 30-60 studs with aisles every 200. Cut small-scale contrast by about 40%. Break the wall every 400-600 studs with a gate, buttress or screen 40+ studs deep.

## What it takes to reach 8

1. **Ground:** findings 1 and 3. At least 4 materials visible in every lift view, ruts on the routes, salt in basins with cracked crust, plants in clumps with darker bases (the pale grass at `lift20.jpg` 160,480,560,560 reads as litter: darken it about 30% and triple the clump size).
2. **Rocks:** findings 2 and 7. One rock hue, broken strata with real ledges, no smooth near face, rubble skirts at cliff feet.
3. **Buildings:** findings 5 and 6, plus end caps, supports and joints on the pipe row at `place.jpg` 355,500,800,755 and less than half its color saturation.
4. **Wrecks:** finding 4 on every wreck. Each must read as "a dead robot" at 1,000 studs.
5. **Color and light:** findings 2 and 8. Sand, rock and arch must separate in a grey-scale copy of each lift view.
6. **Lifts and stadium:** finding 12. The lift deck itself needs no work apart from finding 10's ground join.
7. **Readability:** findings 9 and 11.
8. **Air:** gather rubble and rocks into a few ridges with 2-3 obvious routes to the arch, replace the salt blobs (3), settle the pads (10), and fade the flat pink plain and floating-looking rock stacks outside the wall (`air.jpg` 0,0,1600,180) into haze with dunes under them.
