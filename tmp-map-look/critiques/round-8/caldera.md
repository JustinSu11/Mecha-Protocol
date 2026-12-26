# The Caldera: critique

Judged from the 11 pictures. Boxes are pixels in the 1600x900 pictures (left, top, right, bottom). Stills cannot show flicker, so that is not judged. I saw no white or missing textures.
A = arrangement, color or light. M = needs a new mesh or picture. Colors are medians measured in the screenshots. Sizes in studs and counts are my proposals.

## Grades

| # | Point | Grade | One reason |
|---|---|---|---|
| 1 | Ground | 4 | One smooth violet-gray sheet with a few pebbles and straw tufts, blotchy stains and no tracks. |
| 2 | Rocks and cliffs | 5 | Big, strong silhouettes, but visibly stacked identical blocks with the same tan stripe painted across them. |
| 3 | Buildings and small things | 5 | The refinery and power sheds read well, but the car stacks are pixel noise and the villages are toys set out in lines. |
| 4 | Wrecks and landmarks | 5 | The lava needle works, while the dead giant's hands and foot are plain boxes. |
| 5 | Color and light | 5 | Bright and clear, but ground and rock are one gray-violet, shaded sides go nearly black-blue and lava lights nothing. |
| 6 | Lifts, steel walls, stadium | 7 | The lift and the crowded stands are good; the wall under them is a flat repeated red panel. |
| 7 | Readability in play | 6 | The signs say where to go, but the places themselves and the cover do not stand out from the terrain. |
| 8 | Composition from the air | 5 | A clear center and ring, but rock of one texture is scattered evenly and the places are pale specks. |

## Findings, worst first

1. **Ground is one flat surface** (M for the texture, A for the color). `lift24` (0,390,1600,600), `lift20` (0,400,1100,620).
   - Seen: smooth violet-gray, median about (119,110,122), with almost no grain at mid distance. Pebbles are specks, and the plants are straw dots and black twig sticks.
   - References: `refs/cx-09`, `refs/wot-07`, `refs/wf-00` show ruts, loose stones of several sizes, cracks, and two or three soil colors that blend.
   - Change: three materials, each in patches 150 to 600 studs wide with 30 to 60 studs of blend: neutral ash about (125,118,110), black cinder about (65,60,60) and rust scoria about (120,80,62). Add cooled-lava cracks in the texture. Add stone clusters of 5, 12 and 25 studs, about one cluster per 200x200 studs. Keep blue no more than 3 above red (now up to 16 above).

2. **No sign that mechs were ever here** (A, plus one footprint picture, M). `lift28` (380,380,1000,580), `lift8` (0,400,1100,560), `lift0` (300,380,1300,560).
   - Seen: no footprints, tread tracks, skid marks or paths. The open floor gives no scale and no direction.
   - References: `refs/wf-04` and `refs/wot-10` have worn tracks that lead the eye to the next place. `arena-scale.md` rule 5 asks for footprints.
   - Change: footprint trails with prints about 20x26 studs and a 45 stud stride, and darker worn lanes 80 to 120 studs wide from each lift toward the middle and between places. At least one must show in every lift view.

3. **The same tan stripe on the rocks** (M, the rock picture). `lift8` (1000,150,1600,480), `place` (1070,300,1600,900), `landmark` (0,0,600,620), `lift28` (500,40,1500,430).
   - Seen: hard, ruler-straight tan bands about one block high, about (163,146,144) against gray (125,115,115), repeated on every piece. It looks like wrapping tape.
   - References: `refs/cx-09` and `refs/sl-11` have strata of uneven thickness with soft, broken edges and streaks running down.
   - Change: vary band thickness from 0.3x to 2x, break each band over at least a third of its length, halve the contrast, and add vertical dark streaks. Use black basalt without tan bands on about half the rock.

4. **Cliffs are piles of equal blocks** (M). `lift28` (540,40,1600,450), `lift8` (370,40,900,330), `place` (430,20,1100,360), `lift16` (240,150,660,330).
   - Seen: rounded bricks of one size in rows, then smooth folded triangles where they meet the ground. It reads as stacked rubble and repeats from cliff to cliff.
   - References: `refs/wot-07` and `refs/wrf-05` have large unbroken faces, a few deep cracks, ledges and a slope of fallen scree at the foot.
   - Change: two or three cliff meshes with single faces 150 to 300 studs high, block sizes mixed at least 1:4, and a scree skirt 30 to 60 studs high that covers the seam to the ground.

5. **The dead giant is made of boxes** (M). `lift8` (425,265,555,385), `lift4` (395,225,625,420) and (760,245,940,495).
   - Seen: a hand of flat green-gray slabs with block fingers, and a foot with three rounded cubes for toes. Each stands on its own like a statue on a collar.
   - References: `refs/mw5-05` and `refs/ac6-08` show layered armor plates with gaps, pistons, cables, torn edges, rust and scorch.
   - Change: remodel hand, foot and arm with overlapping plates, exposed joints and hoses as thick as 4 to 8 studs, at least one torn end, and soot. Sink each 20 to 30 percent into the ground with a heap of earth and debris around it.

6. **Car stacks read as noise** (M). `lift16` (910,280,1600,490), `lift24` (1270,280,1600,470).
   - Seen: tall columns of tiny light-and-dark flakes that shimmer into gray static. No car can be made out. They look like stacked coins or gravel.
   - References: the wrecks in `refs/wf-07` and `refs/wf-05` read by hood, windows and wheels, each in its own flat paint.
   - Change: a stack mesh with cars at the table size (12.9 studs long), 5 to 8 high, each turned 5 to 25 degrees, with dark window holes and wheels, in 4 or 5 solid paint colors. Make heaps broad and leaning instead of straight pillars.

7. **Villages are toys set out in rows** (A). `lift28` (930,420,1600,620), `lift4` (250,440,680,530).
   - Seen: houses, tanks and containers in a thin line on bare ground, with no streets, yards or foundations.
   - References: `refs/cx-02` and `refs/sl-11` cluster buildings around a street with paving, fences and clutter.
   - Change: each group gets a paved or packed-dirt patch, two rows facing a street about 30 studs wide, poles and walls, and one mech-wide footprint trail through it with flattened and leaning houses.

8. **Lava and the needle do not glow** (A). `lift0` (740,0,940,390), `landmark` (640,130,980,760), `lift12` (220,0,600,440).
   - Seen: flat orange stripes and puddles with no light on the rock or ground beyond a few studs. The needle is the same gray as the walls behind it, so from `lift0` the middle merges with the cliffs.
   - References: the lava edge in `refs/wrf-03` blooms and tints the rock around it.
   - Change: a hot yellow core (255,210,90) fading to red, a dark crust over 30 to 40 percent of each pool, orange light reaching 80 to 150 studs, smoke rising 300 studs or more from the pool at the needle, and needle rock about 25 percent darker than the walls.

9. **From the air the places disappear** (A). `air` (0,180,1600,880).
   - Seen: rock clumps of one look spread evenly, and flat gray floor with blue-violet blots. Tank farm, power plant, trains and containers are pale specks, and only the colored beams show where they are.
   - References: `robocraft/r8` has large shapes, roads between them, and each objective readable by its own structure.
   - Change: give each place a ground pad 600 studs or wider in its own tone with a line in its color at least 20 studs wide, and draw the worn lanes of finding 2 between places. Thin the small loose rocks by about half.

10. **Shaded sides turn into dark slabs** (A). `lift16` (0,60,330,900) and (100,590,1350,900), `lift28` (0,80,540,900).
    - Seen: the near cliff and half of the lift go almost black-blue, median (17,24,40) on the deck by the mech, and the mech loses its outline.
    - References: `refs/wot-02` keeps detail in shade with warm bounced light.
    - Change: raise the shade so its darkest broad areas sit near (45,45,52), and make the fill warmer and less blue.

11. **Outside the stadium is a gray void with floating rocks** (A). `air` (0,0,1600,210). No player has this view.
    - Seen: rock towers and flat slabs hang in blank gray-blue with no ground under them, and above that a hard-edged blue band.
    - Change: a ground plane or haze-filled terrain out to the horizon under every tower, remove the small detached slabs, and blend the gray into the sky.

12. **The wall under the stands is bare** (M). `lift24` (0,260,640,390), `lift20` (0,270,260,370).
    - Seen: the same flat red-orange panel again and again, with only arrows and numbers.
    - References: `refs/wrf-00` has ribs, frames, lamps, stains and damage on its steel walls.
    - Change: ribs that stick out 4 to 8 studs every 60 to 80 studs, a kick plate with dents and scorch at the bottom, rust streaks, and lamps.

## What makes each point an 8

1. **Ground:** findings 1 and 2, plus dry bushes 10 to 20 studs across in groups, and the violet blots with jagged edges (`lift0` (0,300,330,430)) either blended over 30 studs or removed.
2. **Rocks:** findings 3 and 4.
3. **Buildings:** findings 6 and 7.
4. **Wrecks and landmarks:** finding 5, and the needle of finding 8 with smoke and light.
5. **Color and light:** neutral ash instead of violet (finding 1), glowing lava (8), lighter and warmer shade (10), and light distance haze so far cliffs sit paler than near ones.
6. **Lifts, walls, stadium:** finding 12.
7. **Readability:** cover rock at least 25 percent darker or lighter than the ground next to it, lanes from each lift (finding 2), and each place carrying its color on a large surface that shows at 2,000 studs.
8. **From the air:** findings 9 and 11.
