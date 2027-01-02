# How we make an arena map

Justin asked on 2026-12-26 that both agents work on the maps, with one workflow, so that nobody can tell who made which map. This page is the
order of the work. The rules behind it are in [the maps' guide](../../models/map/arenas/README.md), [what the critics said](arena-critique.md),
[the sizes](arena-scale.md) and [the design doc](../design/arena.md#the-maps). Read those four once before the first change.

**The goal of a map:** 8 of 10 on all eight points of the critic, on real pictures from Roblox, and it still looks like the picture that Justin
approved. They said no to a lower bar on 2026-12-26: "No keep improving the maps". Grades so far are 5.1 to 6.5. For scale, the same critic gave
Crossout about 8, War Robots: Frontiers 6.1 and two maps of Robocraft 5.6 and 4.0.

## What is fixed

- **The look of each map.** [The seven pictures Justin approved](approved/) decide its colors, its landmark and its mood ("Yeah that works for the
  maps", 2026-12-25). Critics ask for calmer colors every time. After five rounds of that, three maps were the same brown desert.
- **The sizes.** Mechs are the giants. Nothing people built is higher than a normal mech's hip, 50 studs, and thin masts end at 80. Only rock, ice,
  lava, crystals, the giant tree and dead giants are larger.
- **Bright light.** No dark sky. The light in `src/shared/Skies.luau` is the same on all eight maps, so leave it.
- **The Mechyard.** Justin approved it on 2026-12-26, and it is being uploaded. Whatever it shares with the other maps keeps its shape and its name. If
  the seven need something better, it gets a new name and only they use it.
- **Our own designs.** Learn the rules of other games, never copy a map, a model, a picture or a name.

## One round

1. **Look first.** Put the approved picture above the newest one from Roblox: `python3 models/map/arenas/critic/beside.py <map> <picture> <out.jpg>`.
   Then read the last critique of the map. Write down what differs in color, landmark, rock and ground.
2. **Pick the two worst points and find their cause.** One cause often explains many spots: "no shadows" was the angle of the sun, dark spots in rows
   were footprints, brown blotches a single gravel color. Two late rounds on The Mechyard that only fixed spots took it from 6.8 to 6.4.
3. **Find real references for those two points,** two or three pictures of the same thing in a finished game or in nature, and write their links
   next to the code. Then measure in them: how high a layer of rock is next to a mech, how far two ground colors are apart, how many plants stand in a
   view.
4. **Change the causes.** Large areas of ground first, then rock, then the landmark, then small things. The rules that come up most:
   - Neighboring kinds of ground share one hue and differ in small steps, and the border between them fades over 60 to 110 studs. Roblox draws a hard
     line between two materials.
   - Rock is made of layers, dark, pale and in between, that step in and out. A stripe of paint isn't a layer.
   - Before the eye has counted a third equal piece, something else comes. No two copies in one view.
   - Things stand in groups with a reason: a street with houses wall to wall, plants at the foot of a cliff, wreckage with a furrow behind it. Spread
     evenly they are litter.
   - Whatever fell or was built has ground of its own under it, trodden, scorched or pushed up.
   - Judge every size with a pilot and a mech in the picture.
5. **Build and check without Studio,** see below. It takes about 20 minutes for one map.
6. **Take the eleven pictures in Roblox:** [the job](https://github.com/JustinSu11/Mecha-Protocol/blob/bd6dc91f/tmp-map-look/PICTURES.md), about 8 minutes for each map. Nothing gets uploaded for it. A drawing from
   Blender is only for a first impression: critics gave drawings an 8 and the same arena in Roblox 5.5.
7. **Let a fresh critic judge them,** see below.
8. **Write one row** into the table in [arena-critique.md](arena-critique.md): grades, what was worst, what changed. Put what you learned under the table if
   another map needs it too. Then start at 1 again, or stop if the map has its 8 on all points and a second fresh critic agrees.

## Build and check

All of it runs from `models/map/arenas`, needs no Studio, and ends with an error if a rule is broken. Set `ARENAS_OUT` to a folder outside the repo and use
the same one every time. Python 3.13 with `bpy` 5.3.1, `numpy`, `scipy`, `numba`, `scikit-image`, `pillow` and `zstandard`. One map needs about 2 GB of
memory. What each step does is in [the guide](../../models/map/arenas/README.md).

The first time, make the pictures that all maps use and the first three steps for your maps:

```
python3 ../ground_textures.py <ARENAS_OUT>/pictures
python3 ../lift_plate.py <ARENAS_OUT>/pictures/LiftPlate.png
python3 pool_crust.py <ARENAS_OUT>/pictures/PoolCrust.png   # only for The Caldera and Slag Works
python3 land.py <map>
python3 dress.py <map>
python3 measure.py <map> solids
python3 -W ignore lifts.py <map>
```

After every change:

```
python3 -W ignore pack.py <map>             # the ground, and everything on it
python3 -W ignore pieces.py <map>           # the models
python3 -W ignore mixes.py <map>            # 40 test matches
lune run models <ARENAS_OUT>/<map>/glb
```

It is good when:

- `mixes.py` ends with exit code 0: the biggest mech reaches every lift and every place in all 40 matches, and no way gets more than 40% longer. If it
  doesn't, take single boulders near the usual way out again, at the very end of `fill()` in `open_ground.py`. Taken out earlier, everything after them
  lands somewhere else.
- `lune run models` finds nothing over a limit. A mesh has at most 20,000 triangles and 2,048 studs a side, a large model 12 meshes, a small one 4.
- Nothing lies past the rim, 3,200 studs of the drawing from the middle. There is no ground in Roblox.
- A model that also exists on another map under the same name has the same shape there. `upload.py` stops at a name with two shapes.

At its end `pieces.py` runs four steps that work on every map by themselves, so don't build these by hand:

| Step | What it does |
|---|---|
| `giants.py` | Puts the fallen giants and stacks of cars from `shared/husks.py` and `shared/scrap_cars.py` on maps 2 to 8. It gives them the names of The Mechyard's (`LostMech1`, `CarHillLow`, `ScrapHeap`), and on its own map a map's own model wins over the shared one. Each one lies so that it blocks no more than the old one did. |
| `ways.py` | Wears ways into the ground from each lift to the middle and from each place to the nearest way, with two ruts. |
| `rills.py` | Lets rain run down the smooth hills, so gullies up to 15 studs deep branch into them. |
| `edges.py` | Stands buttresses, pipes, lamps and damage in front of the wall under the stands, and heaps a bank of earth around each lift. |

Before the job in Studio, `lune run try.luau <plugin.rbxmx>` ([the script](https://github.com/JustinSu11/Mecha-Protocol/blob/bd6dc91f/tmp-map-look/try.luau)) builds the packed map on a stand-in of the place in about 30 seconds and finds
what would stop it there.

If only colors changed, `python3 kinds.py <map>` ([the script](https://github.com/JustinSu11/Mecha-Protocol/blob/bd6dc91f/tmp-map-look/kinds.py)) puts them into the packed map, and pack.py can wait.

## The critic

The critic is a new agent each time that never saw how the map was made. Set its folder up with

```
python3 models/map/arenas/critic/critic.py <map> <folder with the pictures> <new folder>
```

It loads 125 reference pictures from their own pages ([list](../../models/map/arenas/critic/SOURCES.txt)) and writes the brief and the task. Then start a
fresh agent with only this:

> Read `<new folder>`/TASK.md and do exactly what it says. Judge only what you see in the pictures of that folder, and ignore any notes about this arena
> that you find in your context. Work only in that folder. Write critique.md there, and send back the eight grades and the findings in one line each.

- **Never tell it an earlier grade, what was wrong before or what you changed.** Critics who knew gave 8, and three who didn't gave the same pictures 4.9,
  4.9 and 5.5.
- **The same brief, views and references for every map,** or the grades can't be compared. Two critics differ by about half a point.
- **Check a finding before you fix it.** Look at the spot in the picture and in the data of the map. Three things come up that are no fault: the purple
  hoop and magenta bars are the color of a place on its sign, the stands are far away on purpose, and beams of light stand over the places.
- **The agent that didn't make the map runs the last critic** before a map counts as done.

### The lean critic, for the rounds in between

Justin found on 2026-12-27 that a round costs a lot and changes little, so the full critic above only decides whether a map passes. In between:

- **One map first.** Dry Dock goes through the rounds until it passes. Then its method goes to the other six in one batch, with one check for each.
- **A big change starts small:** a rock, some ground and a building in Roblox, before a whole map gets built.
- **Two worst causes for each round,** in one batch. If they are still there in the next pictures, change the approach instead of polishing.
- **Scripts find the known faults** before anyone looks: rocks on lifts (`lift_rocks.py`), ways that are blocked (`mixes.py`).

```
python3 models/map/arenas/critic/lean.py <new folder> <folder with the new pictures> <folder with the old ones>
```

That puts the same views of both states side by side. **Each row has the new state on the left or the right by chance,** because a critic who sees one state on
the same side in every row picks the right side whatever it shows (4 of 4 runs on 2026-12-27). The critic answers L, R or = for each row, and
`lean.py picks <folder> <answers, such as LRR=L>` counts them. Then start a fresh agent that reads TASK.md, refs.jpg and the map's sheets
in **one** step and answers. Its own part costs about 17,000 tokens, and the full critic's 104,000, measured on Sonnet 5.6.

**Its grades can't show a small gain.** On five sets with known grades it was up to 1.1 away from the full critic, though it named the same main causes. So
judge a round by whether the causes are gone, not by the number.

**Many looks at once:** a critic can rank 24 small pictures of one view on four sheets of six, 1998 pixels wide. In a test with planted damage it ranked all but
one right. One sheet with all 24 was less reliable. Shuffle the places, and ask two critics on two views: they agreed at 0.71 and 0.76. The
[quick picture tool](https://github.com/JustinSu11/Mecha-Protocol/blob/bd6dc91f/tmp-map-look/look/README.md) draws such looks on the real Roblox pictures without Studio, so 45 looks took four critic calls.

## How two agents work on it at the same time

- The maps live on the branch `tmp/map-look` until all eight go into the game together. Branch from it with a name such as `maps/slag-works`, commit there, and
  never push to `tmp/map-look` itself. Claude merges your branch into it when your request in [HANDOFF.md](../HANDOFF.md) says it is ready.
- **One map, one agent.** A map's own files are `specs/<map>.py` and `landmarks/<map>.py`. In the files that all maps share, only change entries
  and functions that carry the name of your map: `looks.py`, `open_ground.py`, `camps.py`, `flora.py`, `pack.py`, `standing.py`. What only your map needs and
  is longer than a few lines goes into its landmark's file or a new one.
- **Closed until The Mechyard is in the game version:** in `models/map` the files `wrecks.py`, `wrecks.luau`, `rocks.py`, `props.py`, `scrap.py`, `draw.py`, `stadium*.py`,
  `wreck_textures.py`, `lift_plate.py`, `lift_plates.luau`, `arena_ground.luau`, `arena_export.py`, `arena_places.py`, and `models/assets.json`. If you need a change there, ask for it
  in the handoff.
- **A new shape gets a new name** if the old one was uploaded already. A changed shape under an old name shows the old model in the game.
- Work on your maps and their parts in parallel with subagents, one map or one piece for each, and tell each one its files.
- Nothing gets uploaded, saved into the shared place or published as part of a round. The upload comes once all maps are done, with one yes from Justin for its
  final number of models.
