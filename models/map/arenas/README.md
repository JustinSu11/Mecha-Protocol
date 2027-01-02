# The arena maps

Everything that builds the seven maps after The Mechyard. The first arena's own scripts lie one folder up, and these use its wrecks, its small things, its cover rocks, its stadium and its export. What the maps are for and which rules they follow is in [the design doc](../../../docs/design/arena.md#the-maps).

How a round of changes goes, with the pictures in Roblox and the critic, is in [the workflow](../../../docs/maps/arena-workflow.md).

Results go into `build/arenas/<map>/`, or into the folder in `ARENAS_OUT`. Each step reads what the one before it wrote. It needs Python with `bpy`, `numpy`, `scipy`, `numba`, `scikit-image`, `pillow` and `zstandard`.

| Step | Command | What it does | Time |
| --- | --- | --- | --- |
| 1 | `python3 land.py <map>` | Shapes the ground, the roads, the 32 lift places and the 10 wreck sites from `specs/<map>.py`. A lift that wrecks could shut in goes somewhere else | 45 s |
| 2 | `python3 dress.py <map>` | Places the landmark, wrecks, walls, boulders and trees. After every solid piece the biggest mech must still get to every lift and every wreck, also with a wreck filling every site. Walls and boulders leave a ring around each site free that the biggest mech fits through. A wall on a slope turns until its props reach the ground (`footing.py`) | 1 min |
| 3 | `python3 measure.py <map> solids` | Cover, views and drive times | 15 s |
| 4 | `python3 -W ignore lifts.py <map>` | A lift that sees mostly rock and stadium wall moves to a level place nearby with an open view, and stays at least 1,140 studs of the game from the next lift | 15 s |
| 5 | `python3 -W ignore pack.py <map>` | Fills the open ground (`open_ground.py`): low dunes, ruts and stones in the roads, groups of stones, footprints, drive marks, plants of the map's own kind, scrap along the roads, more plants and stones where two grounds meet, gravel around water, up to two stops of the show in front of each lift (`camps.py`), and more of the map's trees, crystals or coral (`flora.py`) where a first view shows too few. A lift that sees neither the landmark nor a wreck gets a dead mech, and every lift turns to what it can see best. The ground under it is made level in that direction, because the game puts a lift elsewhere if it isn't. For the ground that a lift sees it lays trails of footprints, shell craters and groups of stones (`wear`), and the borders between two grounds are torn ragged (`torn` in `../arena_export.py`). On The Caldera the lake gets its crust and cracks, and a pond of lava goes into view of each lift (`lava.py`). Then it writes the ground as modules for `arena_ground.luau` in Studio, with the footprints pressed into it (`prints.json`) | 1 min |
| 6 | `python3 pieces.py <map>` | The landmark, trees, stops and the map's own small things as `.glb` files for `lune run models`, and where everything stands, for `wrecks.luau`. A landmark is two models: its rock, which is solid, and what people left there, which isn't. It fills every low gap under them and stops if a small mech could still get stuck in one | 1 min |
| 7 | `python3 mixes.py <map>` | Every wreck at every site in all four turns, 480 mixes, and 40 whole matches with ten wrecks at once | 4 min |
| 8 | `python3 -W ignore scene.py <map> hero,play,scale,air,lifts` | Five pictures. The first one takes 2 minutes longer, because it makes the rocks. `scale` has pilots and a mech in it, `lifts` shows what players see from eight of the lifts (`lift3-17` from those two), and `loading` is the view of the loading screen. The ground is drawn as Roblox builds it: the ledges and blocks of the cliffs (`cliffs.py`), one color for each kind of ground, and the pictures on it. Only Roblox's own materials, such as grass and ice, are guessed | 10 min |
| 9 | `python3 far.py <map>` | What a weak phone sees of the map from far away, with `arena_far.py` | 4 min |
| 10 | `python3 upload.py <plugin.rbxmx> <folder>` | Once for all maps: every mesh without an ID in a Studio plugin, and the pictures of the far view. How the upload goes is in `../wreck_upload.py` | 30 s |

Steps 8 and 9 need the pictures of the wrecks and the stadium in the folder `tex` beside the maps: `python3 ../wreck_textures.py <tex>`, `python3 ../stadium_textures.py <tex>/crowd.png`, and for step 9 a picture of any arena as `screen.png`. Step 8 also needs those of the ground and the lifts in the folder `pictures`: `python3 ../ground_textures.py <pictures>` and `python3 ../lift_plate.py <pictures>/LiftPlate.png`.

The same script always gives the same map.

**Dry Dock as it is in the game** has a newer look on top of these steps: real sand and rock textures, and rocks of its own. The scripts for that, for the upload and for its place file are in [tmp-dry-dock](https://github.com/JustinSu11/Mecha-Protocol/blob/bd6dc91f/tmp-dry-dock) on the branch `maps/dry-dock-8`, together with the tools in `tmp-map-look` that they use. They move here when the next map uses them, too. Until then, don't delete that branch.

## A new map

1. Pick a ground color that no other map has. On the scale that compares colors the way people see them (CIEDE2000), today's closest two are 16 apart. Under 15, two maps look alike. On the same scale the roads are at least 14 away from the ground, so they show from the air, and the rock at least 15, or cliffs melt into the ground.
2. Copy the spec that plays most like the new one, and draw the big shapes, the roads and the 10 sites. A map is 6,400 studs across here and 2.5 times as wide in the game. A normal mech is 40 wide, the biggest 132, and a pilot is 2 tall.
3. Build the landmark in `landmarks/`: something of nature, or a dead giant, about eight mechs high, so it can be seen from everywhere. `nature.py` turns a few thick lines into weathered rock or ice. Around its foot goes a place where people lived, from the small things in `../props.py`, with footprints through it. What only this map needs, such as a snow cabin, is drawn in the landmark's own file with `own()` from `small.py`, and then mechs crush it like any other. Two or three stops of such things go into `STOPS` in `camps.py`. Nothing that people built is higher than a mech's hip ([the sizes](../../../docs/maps/arena-scale.md)).
4. Pick what grows on it from `KINDS` in `flora.py`, or draw something new there. Add its colors to `looks.py` (a `top` in its `GROUND` entry paints the ledges of its rocks, such as snow) and its name to `MAPS` in `standing.py`, then run the steps.
5. Fix what steps 2 to 7 report: every lift and site has to be reachable for the biggest mech, whichever wreck stands there, and every lift needs something to go to in view.
6. Look at the pictures with [what the critic found](../../../docs/maps/arena-critique.md) next to you. No stretch of open ground is wider than about 600 studs of the game without a stone, a plant or a wreck.
