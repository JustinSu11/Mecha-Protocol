# What the critics said about the new arena

Justin asked on 2026-12-25 to "Have an agent critique the details of the map". Each round is done by an agent that never saw how
the arena was built. It looks at pictures of the arena next to those of other games, grades eight points out of ten and names
the place of each fault. The bar is 8 on every point.

| Round | Grades | What was worst | What changed |
|---|---|---|---|
| 1 | 4 to 6 | empty ground, sand, road and rock in one color, walls of equal bricks, things that look set down, houses all alike | ground pictures of our own, stone groups and dunes, rounded rock with deep cracks, earth against every wreck, a wound for the giant, one ground and light color for each place |
| 2 | 5 to 7 | two lifts in front of a bare cliff, ground patterns so large that a mech looks like a person, floors cut like carpet, a giant without a face, one rock head everywhere | a view for every lift, patterns three to six times finer, mixed borders, a face, a neck and fingers, four kinds of rock heads, folded cars, sawn stone, dry plants and scrap along the roads |
| 3 | 6 to 7 | eleven lifts with nothing to go to in view, a giant like a warehouse wall, car stacks like printed boxes, a desert without plants or tracks, dead stadium lamps, four places on the same dark ground | a lost mech where a lift had no goal, openings with pistons and hoses in the giant, real pressed cars, sagebrush and dead trees, rows of footprints and drive marks, lamps and light lines that glow, a beam of light over each place in its color, chipped boulders |
| 4 | 6 to 8 | dead mechs on their feet that look like enemies, no beam of light in half of the first views, a stadium that is the same on every side, empty roads, cliffs like a curtain with a painted stripe, printed car walls, a town no mech ever walked through, flat lifts, borders cut with scissors | dead mechs kneel, lie or stick in the sand, wider beams in 29 of 32 first views, eight sectors with a color and a number, stands with groups of people, four pictures on the screens, ruts, banks of earth, stones and oil on the roads, ledges, fallen blocks and rubble on the cliffs, pressed cars, a trail through the town, a steel frame around every lift, crumbled borders, mud plates of 2 to 3 studs |
| 5 | 6 to 8, the air passed | sand that floats at every lift and is the same at all 32, footprints that stand up like slabs, cliffs wrapped in even round ledges of one red, roads that look plowed, light beams in near-twin colors, places with hard cut-out borders, bare boxes for the giant's ribs, walls that are plain from behind, rock covered with equal black cracks, exact copies side by side | three lift edges, footprints and ruts pressed into the ground, ledges with gaps and uneven heights, orange and pale layers, beams with gaps for every second color, three strips of color around each place, ribs and a spine like steel beams, girders and machines behind the walls, fewer and paler cracks, no neighbor twice, six lifts turned away from the giant |

## The references

- Cliffs in layers that stick out, and dry grass at their foot: [Crossout](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/386180/e407f2e6768c370afb1c105b2852003fabfb80ff/ss_e407f2e6768c370afb1c105b2852003fabfb80ff.1920x1080.jpg)
- Stone in blocks at different depths, and stacks of which no two are the same: [SAND LAND](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1979440/ss_919b05e594d52c8d96f983f0b169f94bc4785481.1920x1080.jpg)
- Ground so fine that vehicles look heavy: [World of Tanks](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1407200/ss_7d5f662c04ea3bbf2dc4618ecdf761c3bca88081.1920x1080.jpg) and [Wreckfest 2](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1203190/dcd12e869c5d4f055fa66a8c1b63586695e8eb60/ss_dcd12e869c5d4f055fa66a8c1b63586695e8eb60.1920x1080.jpg), whose [gravel pit](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1203190/1da48fd1d48eb3f070fda064f23ec9a2cc5ec22d/ss_1da48fd1d48eb3f070fda064f23ec9a2cc5ec22d.1920x1080.jpg) and [wall of crushed cars](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1203190/ss_fc099dc0ba11ce1cbcecdbe9c6f9045f4ed94f83.1920x1080.jpg) the quarry and the car stacks follow
- Ridges of sand with dark rock in them: [Mecha BREAK](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2452280/b3916444413e069ba5d39042347a1eb9941e1ea5/ss_b3916444413e069ba5d39042347a1eb9941e1ea5.1920x1080.jpg)
- Cover near, a landmark far away: [War Robots: Frontiers](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1491000/7b286788cf775de14a6e478604b7b677bb91b706/ss_7b286788cf775de14a6e478604b7b677bb91b706.1920x1080.jpg)
- A robot whose head, shoulders and hands are clear at once: [MechWarrior 5](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/784080/ss_7ad09dce9856d392cf52fbac4602826566e66e85.1920x1080.jpg)

## Rules for the next arena

- Look at the view from every lift, from the height of a cockpit. The giant, a wreck or a lost mech stands within 13 degrees of its
  middle, at most 3,000 studs away and large enough to go to. `arena_places.py` puts one there and picks the direction.
- The simple copy for weak phones stays under the ground as Roblox builds it, not under the height map. It stuck out of the cliffs
  as smooth wedges in 8 of 22 pictures from a playtest. `real_ground.luau` measures that ground without Studio.
- What people walk and drive past from a cockpit is modeled, never printed: a flat picture of a car on a box is seen at once.
- A dead mech never stands on its feet with a whole body and clean paint, or players shoot at it.
- A cliff has ledges at uneven heights that stand out 12 to 24 studs and throw a shadow, and pieces that fell out of it. A layer in
  another color is a ledge too, never only a stripe. Ledges hang at least 80 studs over the ground. None runs all the way around a
  cliff: about half of each is gone, and its gaps don't line up with those of the next one.
- Cracks in a picture of rock differ in width from a hair to 3 studs and are closed over most of their length. Equal dark lines look
  like pen strokes.
- Players can tell from every spot which side of the arena they are on: each eighth of the wall has its own light and number.
- Lamps glow, and each place has a light in its own color that stands over the hills. Colors that are close to each other differ in
  a second way: one beam is solid, the other has gaps.
- The ground of a place fades into the sand over three strips of about 30 studs, each with a ragged edge of its own.
- What players see in every match, such as the edge of their lift, comes in at least three versions.
- Draw every large piece from behind and from close by too. The giant's ribs and the walls of steel were plain where nobody had looked.
- A road is part of the ground: ruts up to 6 studs deep with a lip of earth, and pushed-up earth at its sides
  (`rutted` in `arena_export.py`). Drive marks laid on top look like boards. A lane has one pair of ruts, pale with dust and lost in
  places: four or more side by side look like a plowed field.
- A mech leaves footprints, 34 studs long and 60 apart, on roads and sand, not only inside the places. In the open they are pressed
  into the ground itself (`prints_of` in `arena_places.py`). A mesh of one stands up like a slab when a pilot looks from the side.
- No solid box leaves a gap of 5 to 80 studs over the ground, or a small flying mech gets stuck in it. `low_gaps.py` closes them, and
  the build stops where one is left.
- People know how large dried mud, gravel and ripples are. Mud plates stay under 3 studs and gravel under 2.
- Sand, road and rock each have a color of their own, and a wreck in front of rock a contrast of at least 1.7 to 1.
- No open ground wider than about 500 studs without something small on it.
- Earth lies against whatever fell, in the color of the ground. Nothing stands on a neat cone.
- Noise in steps draws rings into rock like the lines of a map. Break it into blocks instead (`Field.blocks` in `rocks.py`).
- Draw the land the way `arena_ground.luau` builds it, with its blocks, steps and layers. Without them the cliffs look like
  smooth walls, and one round went into a fault that Roblox doesn't have.
