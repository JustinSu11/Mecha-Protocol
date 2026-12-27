# The Caldera: critique

8 means "could stand beside the references without looking worse". Boxes are x0,y0,x1,y1 in the 1600x900 pictures. (A) = arrangement, color or light. (M) = needs a new mesh or picture.

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 5 | Flat rust, black and tan blotches with hard outlines, thin scatter, flat lava, no tracks I can find. |
| 2 | Rocks and cliffs | 5 | Good skyline and needle, but blocky stacked pieces repeat and pale stripes cross them like tape. |
| 3 | Buildings and small things | 6 | Houses, refinery, pylons and drums read well and at the right size, but stand or lie on bare ground like toys tipped out. |
| 4 | Wrecks and landmarks | 5 | The lava needle works. The dead mech's hand and foot are clean plain boxes, and the wrecks look placed, not fallen. |
| 5 | Color and light | 6 | Bright and legible, with good lava orange. But the rock is one warm gray, far and near have the same contrast, and near cliffs in shade turn into dead masses. |
| 6 | Lifts, steel walls and the stadium | 7 | The lift decks are the best thing here. The crowd is pixel confetti and the wall below it is one flat red band. |
| 7 | Readability in play | 7 | Signs and beams tell you where to go at once. Cover and passable ground are the same gray, and markers pile up. |
| 8 | Composition from the air | 5 | The lava center is strong. Everything else is even gray rubble, the places nearly vanish, and the outside is a gray void. |

## Findings, worst first

**1. Pale stripes across the cliffs.** (A)
- Where: lift28 560,20,1000,380; lift8 930,150,1600,450; landmark 0,0,500,560.
- Player sees: short, flat, pale rectangles in rows, like tape or missing texture, on nearly every large rock.
- References: wot-02, wot-07 and rage-05 have strata that run unbroken around a whole cliff, vary in thickness and are close in brightness to the rock.
- Change: cut the band's brightness difference from about 30-40% to 8-12%. Give neighboring pieces the same band height so a line runs at least 3 pieces wide. Keep at most 2 bands per cliff, 3-20 studs thick.

**2. Cliffs are one kit of blocks stacked up.** (M)
- Where: place 940,330,1600,900; landmark 0,0,500,600 and 140,600,470,750; lift12 1000,330,1600,800.
- Player sees: the same rounded brick in columns and layers, with a seam at every piece. The thin stack at landmark 250,420,470,750 looks like piled crates.
- References: wot-07 and wot-10 have large unbroken faces, with a few deep cracks and a talus slope at the foot.
- Change: add 3 large cliff-face meshes (200-500 studs wide) with no internal block seams, and 2 talus wedges (30-80 studs high). Cover at least 60% of each big wall with the faces. Never repeat one piece with the same rotation within 300 studs.

**3. Ground is camouflage blotches.** (M)
- Where: lift8 0,370,1600,640; lift0 0,340,500,620; lift24 0,360,1300,620; air 300,550,1300,700.
- Player sees: three or four flat colors with sharp, torn outlines. The rust reads as spilled paint. No grain or height in the middle distance.
- References: wf-04, wot-05 and wrf-03 blend soil types over wide soft edges, with cracked crust, ruts and stones of several sizes.
- Change: new ash, basalt-crust and cinder textures with visible cracks at a 20-60 stud scale. Blend edges over 20-40 studs. Cut rust to under 10% of the floor and lower its saturation by about 30%.

**4. Lava pools are flat orange stickers.** (M)
- Where: lift4 920,510,1140,555; lift8 1185,465,1600,540; lift24 1115,450,1270,485.
- Player sees: a smooth red shape with a hard-cornered yellow cross or rectangle in the middle, lying on the ground with no edge. It looks like a UI marker or a broken texture.
- References: wrf-03 has lava in a channel with a dark raised lip and light on the ground next to it.
- Change: new lava texture with cooled crust plates and thin yellow cracks, no central rectangle. Add a dark rim mesh 4-10 studs high, sink the surface 3-6 studs, and add an orange light with a 60-100 stud range.

**5. The dead giant is clean gray boxes.** (M)
- Where: lift4 395,225,635,430 and 765,245,930,500; lift8 430,265,550,390.
- Player sees: a hand made of plain cuboids in one mint gray, standing upright on a stub, and a foot with rounded-cube toes. It reads as a placeholder or a statue.
- References: ac6-08 and mw5-05 have layered plates, exposed pistons and cables, torn edges, rust and soot.
- Change: remodel hand and foot with 3 layers of plate, pistons and hoses at each knuckle, and at least 2 torn or missing plates each. Darken the paint by 20-30% with rust and soot on 30% of it. Bury 20-30% of each in ash with a debris skirt 1.5 times its footprint.

**6. Nothing shows that mechs walk here.** (M)
- Where: lift12 200,380,1200,640; lift0 300,380,1300,560; lift28 300,380,1000,560.
- Player sees: open ground with pebbles and twigs. No footprints, drag marks or blast craters at normal size. The owner's rule 5 asks for footprints.
- References: wf-00 and wf-04 are full of ruts. mm-03 has tracks leading the eye.
- Change: add footprint decals or dents (25-35 studs long, in walking pairs), at least 3 trails from the lift side toward the places, and 5-8 scorch craters (40-80 studs) in each lift view.

**7. The places disappear at a distance.** (M)
- Where: air 650,780,790,880 (tank farm), 1040,460,1260,650 (power plant), 1190,370,1290,420 (containers).
- Player sees: a gray patch with flat white smears where buildings should be, ringed by rocks. Only the sign says what is there. Only the air view shows this, so a pilot is affected only if it also happens far off on the ground.
- References: mwc-07 shows every building from above with a roof color and a shadow.
- Change: make sure the far version of each place keeps its volumes. Paint at least 30% of the roofs and tanks in the place's color. Put a ring line 15-20 studs wide around each place.

**8. Near cliffs fill the lift view with dark, smeared gray.** (A)
- Where: lift28 0,0,470,880; lift16 0,60,440,720.
- Player sees: a quarter of the screen is one dim wall with stretched, soft texture, and black shadow patches under it. It is the first thing shown in the match.
- References: wot-02 and cx-09 keep shaded rock full of cracks and bounce light.
- Change: move these cliffs 80-150 studs farther from the lift, or break the face with talus and ledges. Raise the ambient light on shaded faces by about 25%.

**9. Crowd is confetti and the stadium wall is flat.** (M)
- Where: lift24 0,30,640,380; lift8 0,170,380,360; lift16 1150,90,1600,330.
- Player sees: a grid of colored specks that competes with the fight, over a red band with thin stuck-on details.
- References: wf-03 and r8 keep the far edge calm, with big shapes and haze.
- Change: crowd texture in blocks of one hue at 40% less contrast. Add wall buttresses 20-30 studs deep every 300-400 studs, and haze that takes 15-20% off the stand's contrast.

**10. Car stacks and places are noise or tipped-out toys.** (A)
- Where: lift16 1050,285,1600,490; lift28 950,390,1600,640; lift4 285,430,735,545.
- Player sees: stacks that shimmer into multicolor static. Houses and drums lie on bare dirt with no street, fence or yard.
- References: sl-11 has paving, fences, props and plants that tie each building to the ground.
- Change: limit each car stack to 2-3 main colors and leave 1 in 6 cars dark. Give each cluster a paved or gravel footprint, a street 30-40 studs wide, and rubble around 100% of crushed buildings.

**11. Markers pile up and compete.** (A)
- Where: lift8 500,100,1550,280; lift4 490,40,1240,240; lift0 590,150,890,230.
- Player sees: up to ten bright squares and banners at mixed heights over the horizon, hiding rock shapes and enemies.
- References: wot-10 and mwc-00 keep markers small and give one of them priority.
- Change: draw far places as icons at 60% of today's size and 70% opacity. Show a full name only for the one nearest the crosshair. Fade the beams to 40% above the horizon.

**12. Outside the stadium is a gray void.** (A)
- Where: air 0,0,1600,230.
- Player sees: a flat gray plane under a curved blue edge, with rock towers and flat slabs standing on nothing. Only the air view shows this.
- References: mwc-07 and mb-03 carry terrain to the edge of the frame.
- Change: give the outside a dark ash ground with 2-3 ridges, haze it into the sky color, and remove the flat slabs.

## What each point needs for an 8

1. **Ground (5):** findings 3, 4 and 6. Also 3 to 4 times more clumped stones (3-15 studs) along rock feet, and dry plants in clumps of 5-10, not evenly spread.
2. **Rocks (5):** findings 1, 2 and 8.
3. **Buildings (6):** finding 10. Add streets, fences, lamps and crushed houses inside footprints, plus soot and rust so walls are not one clean color.
4. **Wrecks and landmarks (5):** finding 5. Do the same weathering and burying on the other wrecks (lift21 660,310,845,435; lift24 665,245,800,420), with a drag trench 200 studs or longer behind each. Keep the needle.
5. **Color and light (6):** split the rock into dark basalt (most of it) and pale sunlit tops only. Right now whole walls are pale (lift28, lift8), which loses the "dark lava rock" look. Add haze so rock 3,000 studs away has about 25% less contrast. Lift shade by 25% (finding 8). The bright sky stays.
6. **Lifts, walls, stadium (7):** finding 9. The lift decks need nothing.
7. **Readability (7):** finding 11. Make cover read as cover: keep drivable ground clearly lighter than rock feet, with a worn path 60-100 studs wide from each lift to the nearest place (lift0 already hints at one).
8. **Air (5):** findings 7 and 12. Add 3-4 clear corridors 250-400 studs wide from the center to the edge, and thin the small rock scatter by about 30% so the big masses stand out.
