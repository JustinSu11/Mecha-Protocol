# Dry Dock: critique

Judged from still pictures, so flicker and movement are not checked. Pixel boxes are x1,y1–x2,y2 on the 1600x900 pictures. (A) = arrangement, color or light. (M) = new mesh or picture. The numbers to change to are proposals. Brightness values are 0–255 luminance, measured on the pictures where a figure is given as "now".

## Grades

| # | Point | Grade | Reason |
|---|---|---|---|
| 1 | Ground | 4 | One pink noise with soft blotches: hardly any salt, no tracks or footprints to be seen, and the plants sit on it as separate islands. |
| 2 | Rocks and cliffs | 6 | Good layered outlines and a strong arch, but hard-edged color patches up close and the same color as the sand. |
| 3 | Buildings and small things | 5 | Tank farm and train yard have color and variety, but they are smooth toy pieces on flat slabs, and distant stacks turn into static. |
| 4 | Wrecks and landmarks | 5 | The arch and the striped wrecks read well, but one wreck is see-through and others are plain grey boxes. |
| 5 | Color and light | 4 | Pink on pink on pink: no value step between sand and cover, and near-black maroon shadows beside it. |
| 6 | Lifts, steel walls, stadium | 7 | The lift pads are the best thing here and the ring is colorful and big; the crowd is speckle and rock cuts into a pad. |
| 7 | Readability in play | 5 | The signs and beams tell where to go; the ground does not tell where you are or where the cover is. |
| 8 | Composition from the air | 4 | An even scatter on one pink disc: no routes, places barely stand out, and rocks float outside the wall. |

## Findings, worst first

**1. (A) Sand and rock are one color** — `lift20` 100,230–1500,600; also `lift16`, `lift0`, `landmark`.
Player sees: cover melts into the floor, mostly in the middle distance. Now: sand 153 and lit rock 163 (`lift20`), a step of about 7%. Both are hue 346–356°, saturation 27–36%.
References: `cx-09`, `wot-00`, `mb-00` separate ground from rock by value and by temperature, with darker feet and a lighter or bluer distance.
Change: sand down to about 125 and toward salmon or tan (hue about 10°, saturation about 25%). Keep lit rock at 175 or more. Darken the lowest 15–20 studs of each rock by about 25%. Give far rock a cool haze.

**2. (A) The salt and the ground variety are missing** — `lift20` 0,330–1600,620; `air` 200,200–1400,850; `lift17` view (`lift16.jpg`) 0,360–1600,640.
Player sees: a flat pink carpet with rust blots. A dried sea with white salt is promised; white shows clearly only in a few places such as `lift12` 700,430–1150,560.
References: `wf-04`, `r8`, `rc00` have clear roads, ruts, bare and overgrown ground, each with an edge you can follow.
Change: salt pans of 200–600 studs at about 215 brightness, on 15–20% of the floor, with crack lines. Darker drag and track lines 30–60 studs wide between the places. Footprint trails (prints about 30 studs) through the places and past the lifts.

**3. (M) A wreck is see-through** — `lift12` 805,285–895,400.
Player sees: pale glass rectangles over the yellow tower, with rock and its own parts showing through, like a broken model.
References: `sl-01`, `mw5-05`: solid, opaque machines.
Change: make every face of this wreck opaque (transparency 0) and remove doubled or overlapping shells. Check the same model wherever else it stands.

**4. (A) Blue-black maroon shadows next to washed-out pale faces** — `lift20` 0,620–230,900 and 1180,580–1600,760; `lift28` 0,0–450,600.
Player sees: holes or spilled paint on the ground (44 brightness beside 150 sand) and a muddy wall on one side, with chalky pink on the other.
References: `wf-04`, `cx-09`: shadows keep the ground's color and stay readable.
Change: raise the outdoor ambient light so shaded sand is at least 75–85, warm the shadow color (no purple), and lower the exposure of the palest rock by about 10%.

**5. (M) Rock surfaces break into patches** — `lift28` 0,250–470,720; `lift12` 1220,0–1600,450.
Player sees: pale and dark blotches with jagged hard borders that cross the rock layers, and a smeared fine grain up close.
References: `wot-02`, `wot-07`: layers, cracks and ledges run continuously, and color changes follow them.
Change: blend the material edges over at least 8–10 studs, or use one rock material per cliff and let the strata supply the contrast. Add larger cracks, 10–30 studs.

**6. (A) Places don't read as places** — `air` 100,150–1500,850; `lift28` 1025,395–1165,465.
Player sees: from the air, small grey crumbs with a beam standing over them. In the lift view the town is a little white cake on a slab, with no street, shadow or damage around it.
References: `mwc-07`, `mw5-00`: blocks, roads and a yard make one large shape.
Change: give each place a ground patch 600–900 studs wide in its own value (dark asphalt, white concrete), roads leading in, its color line at least 12 studs wide, and 2–3 times as many small things, with rubble and footprints spilling 100–200 studs out.

**7. (M) Scrap stacks and crowd turn into static** — `landmark` 795,550–935,625; `lift24` 780,320–880,385; `lift12` 0,80–680,330.
Player sees: speckled blue-yellow noise. The car stacks don't read as cars.
References: `wf-00`, `wf-07`: each car keeps one body color and a clear outline.
Change: distance models and pictures with flat panels of one color per car (at least 8x3 studs each) and dark gaps between layers. Crowd picture with blocks of at least 4x the present dot size and less contrast inside a section.

**8. (M) Grey box wrecks** — `lift16` 1010,245–1205,425; `place` 30,340–365,535; `lift0` 1245,125–1600,415.
Player sees: large flat grey prisms, like placeholders, standing out from a textured world. The K-32 block sits on a thin stub and looks balanced in the air.
References: `mb-04`, `mm-02`: wrecks show torn edges, ribs, rust, and sand heaped against them.
Change: split faces into plates of 10–20 studs with gaps, add exposed frame and pipes at the breaks, rust or paint on 25–40% of the surface, and sink the base 15–25 studs into a sand drift.

**9. (A) Things floating and cut into each other** — `air` 170,145–260,190 and 330,105–390,132; `lift28` 440,575–570,720; `lift24` 755,425–865,458 (also `landmark` 870,615–965,645).
Player sees: pieces of mesa hanging in the haze outside the wall; a rock running over the left edge of the lift pad; a flat dark brown cut-out shape standing on the sand.
References: `wot-08`, `cx-04`: everything meets the ground, with a horizon under distant hills.
Change: drop the outer rocks or extend them down to the outer ground; keep rocks at least 10 studs clear of every pad; replace the brown shape with a solid lit model, or remove it.

**10. (M) Coral and tank cars look like wire and capsules** — `lift20` 720,400–875,450; `landmark` 510,575–730,690; `place` 395,515–790,755.
Player sees: white outline cages instead of coral tips, and a ruler-straight string of smooth colored pills instead of a train.
References: `rc07`, `wf-04` plants have mass; `wot-02` rail cars have frames and wheels.
Change: close the coral tips into solid branches at least 2 studs thick. Give each tank car a frame, two bogies, end caps and bands. Break the string with gaps and 2–3 derailed cars at 20–40°.

**11. (A) Even scatter in the air view** — `air` 0,180–1600,900.
Player sees: rocks, pads, plants and crumbs spread at one density, no lanes, and the arch in the middle hardly larger in value than the rest.
References: `wrf-04`, `r8`: clear lanes, big masses and open ground.
Change: gather loose rocks and plants into ridges and clumps, leave 3–5 lanes 300–500 studs wide from the rim to the arch, and ring the arch with a pale salt field about 1500 studs across.

## What each point needs for an 8

1. **Ground:** findings 2 and 1: salt pans on 15–20%, track and footprint trails, roads into places, plants in drifts along edges rather than round islands.
2. **Rocks:** findings 5 and 1: no hard material patches, cracks and ledges of 10–30 studs, a darker foot, and talus where rock meets sand.
3. **Buildings and small things:** findings 6, 7, 10: ground and streets under each place, solid readable silhouettes at distance, detail on tank cars, damage and lean on buildings.
4. **Wrecks and landmarks:** findings 3 and 8: opaque models, no plain grey face larger than about 20x20 studs, sand drifts at every base.
5. **Color and light:** findings 1 and 4: at least 25% value step between sand and lit rock, shadows at 75 or more, a warm ground against the cyan sky and cooler far distance. The bright sky can stay.
6. **Lifts, walls, stadium:** crowd in bigger, calmer blocks (finding 7), rock kept off pads (finding 9), and a shaded band about 20–30 studs high along the foot of the wall so the wall reads as steel and thick.
7. **Readability:** findings 1, 6, 11: cover separates from floor at a glance, each place shows its color on the ground over at least 12 studs of width, and lanes lead from each lift.
8. **Air:** findings 11, 6, 9: lanes, big place footprints, a framed center, nothing floating, and a softer join between the outer haze and the sky.
