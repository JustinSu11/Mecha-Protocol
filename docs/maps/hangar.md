# The hangar ring

Justin asked on 2026-12-21 to "fix up the hangar". This page says what changed in the shared place, the references behind it, and what is next. Danny's agent judges the look ([D156](../HANDOFF.md#d156-judge-the-hangars-light-and-new-textures)).

## What changed in the shared place

| Version | Change |
| --- | --- |
| 76 | The 12 floor ticks of every dock (384 in all) were 1,200 studs off, out in the yard. They now ring each turntable at 72 studs. |
| 78 | 10,620 plain parts became the arena's modeled pieces with [hangar.luau](../../models/map/hangar.luau). Parts the code finds, welds or moves, glowing parts, signs and lights stay plain. The elevator and travel stops are untouched. |
| 79 | [rounds.luau](../../models/map/rounds.luau) turned 416 wide discs (turntables, decks) back into round cylinders. [dress.luau](../../models/map/dress.luau) hung a crane (rails, yellow bridge, trolley, hook) and four work lights over every dock, under the Concourse canopy that already roofs them. |
| 90 | [clutter.luau](../../models/map/clutter.luau) put 1,044 props around the docks: fuel drums, scrap piles, crates, a power cable from each rig, and welding sparks under each crane hook. None stands in the mech's way off the turntable. |
| 92 | [palette.luau](../../models/map/palette.luau) muted 12,974 parts toward gunmetal and rust, turned big CorrodedMetal parts (the pink stone look) into Metal, and turned 1,212 white and cyan neon strips and 562 lights to sodium amber. Hazard yellow and red stay as the only accents. |

Playtested on versions 79, 90 and 92: the pilot spawns at the rig, the mech loads, walks off the turntable to its airlock, and Build opens the builder, with no errors.

![Hangar on version 79](hangar-v79.jpg)

## Where version 79 fell short

Claude's reading of the shots above:

1. **Clean and blue, not grimdark.** Teal metal, white neon strips and orange trim read as tidy sci-fi. Justin's direction is the weight of Warhammer and the exposed machinery of Armored Core, never smooth.
2. **Empty.** No tools, cables, scrap or signs of work around the docks.
3. **Odd materials.** Some pillars and drums show a pink stone-like texture.

## How bright it is

Justin said on 2026-12-21 that the hangar's lighting needs work too, and that the garage is too dark overall. That wins over the dark ceilings Danny's agent asked for in D124.

[Robocraft's early garage](https://www.indiedb.com/games/robocraft/images/the-garage-save-as-many-robots-as-you-like) is the reference: white light on the robot, grey surroundings, orange bay markings with a big bay number on the floor. On a scale from 0 to 255, that picture averages 75, and 90 around the robot. Our shots of version 79 averaged 42 to 74. The goal for a dock with a mech in it is an average of at least 90 on every sky, with the mech as the brightest thing in view (the number is Claude's choice). [light.luau](../../models/map/light.luau) and the lamps in [dress.luau](../../models/map/dress.luau) do the lighting.

**The same on every sky.** The skies set the light of the whole place, so a dark one also darkened the docks. [HangarLight](../../src/client/HangarLight.luau) fades to the hangar's own light while a player's camera and what it looks at are both behind the hangar doors. In the airlocks and the arena, the sky's own light stays, also for a mech that waits in an airlock with its camera still behind the door. The sky's haze, tint and sun go off in the hangar too.

Justin asked on 2026-12-24 for a game as bright as a casino floor. So the goal for a dock went up to an average of 120 to 135, at most 5 apart between the skies (Claude's choice). Measured that day in a Studio playtest at the highest graphics level, with the mech in the dock seen from the front on a scale from 0 to 255: 124 on all three skies. Before, the five old skies gave 102 to 113.

**The bays for mechs of 33 cubes have a sun.** With light from everywhere, the new bay looked flat: no shading and no shadows. So a sun shines into the player's own bay, from the side, above and the yard's end. The roof and the walls throw no shadow, so it reaches every bay at every graphics level. It stays where it is while the player drives out into the yard, and only the brightness changes to that of the sky. For a bay two or more places farther around the ring, it fades out, moves and fades in, so no shadow sweeps over the floor. In the arenas the sky's own sun shines, from the moment the view jumps there behind the loading screen. The map switches all of this on with `SoloYard.HangarMiddle`, the middle of the yard. Justin approved the look of the bay on 2026-12-24. The values are Claude's choice, under `GIANT` in [IndoorLight](../../src/shared/IndoorLight.luau).

- These numbers include the surface colors in light.luau, which the shared place has since version 111.
- The numbers in [IndoorLight](../../src/shared/IndoorLight.luau) and all the colors are Claude's choice, for Danny's agent to judge.
- **Fix the graphics level before measuring.** Studio picks one by itself, and the same view then reads differently: at a low level the lamps reach farther and the sun shines through the roof. That is why the sun goes out indoors.
- The build stage hangs 4,000 studs above the map and has its own light, `IndoorLight.WORKSHOP`. It is as bright as a black mech needs to show its corners and a white one to keep its lines.
- Several wall pieces have cut corners, and the sky shows through where two of them meet. light.luau puts a plain plate behind those spots: above each practice arena's exit and above the test track's gate.

## Props still to build

Danny's agent picked these on 2026-12-21:

- a waist-high tool chest beside the rig, a hose reel with its cable in a service socket, and opposite them a scuffed spare ankle on a low pallet. The service side alternates between bays
- stepped steel brackets for the crane rails, a visible hoist drum with paired cables, and one hanging socket
- bay numbers twice as high, one on each outer upright

## Textures

Justin said on 2026-12-21 that "the hangar needs texture rework". Claude reads that as: floors, walls and metal look blank or like stone, so they need real surface detail. [hangar_textures.py](../../models/map/hangar_textures.py) draws three materials that tile, sized for a 100-stud mech. The part's own color still shows through, and only dirt, rust and bare steel are drawn on top.

| Material | Used on | One tile |
| --- | --- | --- |
| `deck` | floors and turntables: slabs with seams, lifting sockets, faint stains and scuffs | 64 studs |
| `wall` | walls, ceilings, containers and drums: big quiet steel plates with thin joints, bolts and an access hatch. Ribs and runs of dirt were tried on Dock 01 and read as stacked stone | 96 studs |
| `steel` | beams, posts, rails and props: clean paint with a few thin scratches. Scattered chips read as granite, and joints with a brushed grain made the crane read as wood | 48 studs |

![Mock-up of one bay, now and new](hangar-textures-mockup.jpg)

This is a Blender mock-up of a bay, not the game: the first version, seen straight on, above the second. Dock 01 and the walls of Bay 01 behind it have the first version in the shared place. The pictures of the second are uploaded (2026-12-21), but nobody has put them on Dock 01 yet. Justin sees that bay before the other 31. Built from:

- **[Robocraft's early garage](https://www.indiedb.com/games/robocraft/images/the-garage-save-as-many-robots-as-you-like):** a smooth grey floor divided by thin lines, so the robot stands out.
- **[A real Air Force hangar](https://www.constructiondive.com/news/safety-markings-in-hangars-concrete-floor-eliminate-usaf-maintenance/155383/):** polished concrete with colored walkways set into it.
- **[A modular aircraft hangar in UE4](https://80.lv/articles/001agt-modeling-a-modular-aircraft-hangar-in-ue4/):** tiling materials for floor and walls, metal slabs, variation on the floor, yellow lines and tire marks as decals.
- **[Betancur's hangar](https://gamesartist.co.uk/hangar-environment-breakdown-leonardo-betancur/):** two or three colors per piece, one strong orange, wear and oil on top.
- **[Roblox's Duvall Drive](https://create.roblox.com/docs/resources/the-mystery-of-duvall-drive/materialize-the-world):** keep shared textures clean, because a loud stain shows every repeat, and tint one texture into many looks.

## References


- **Pacific Rim's Shatterdome:** artists added scaffolding, cranes and welders "for a very active site", lit it in sections to "feel the space", and dirtied a first version that was "too clean" ([CGW, Go Large](https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx)).
- **Mech hangar kits** list what a bay holds: gantry bay, repair cradle, overhead crane, catwalks and stairs, blast door, weapon racks, missile trolleys, tool carts and chests, welding gear ([LP Architects Mech Hangar](https://forums.unrealengine.com/t/lp-architects-mech-hangar-full-modular-500-assets/2876653)).
- **Hangar environment breakdowns:** two light groups (working lamps and lights that show shape), haze for depth, oil and puddle decals, steam from pipes, one strong accent color on neutral metal ([Betancur](https://gamesartist.co.uk/hangar-environment-breakdown-leonardo-betancur/), [80.lv industrial tips](https://80.lv/articles/industrial-scene-in-ue4-quick-production-tips/)).
- **Armored Core:** concrete, steel girders, rust, broken pipelines and heavy machinery in muted gray and rust, with warning stripes as the accent and tall vertical scale ([overview](https://erickimphotography.com/armored-core-aesthetic-overview/)).
- **Warhammer's Titan docks:** the Adeptus Mechanicus readying a giant war machine in its bay ([Warhammer Fest display](https://spikeybits.com/titan-hanger-bay-display-warhammer-fest/), [Mechanicus art](https://www.warhammer-community.com/articles/vluhyona/warhammer-art-through-the-years-adeptus-mechanicus)).

## Running the scripts again

In Studio, with the pieces uploaded by `pieces.luau`: `require(hangar)(require(swap), { workspace.SoloYard.HangarRing })`, then `require(rounds)(workspace.SoloYard.HangarRing)`, then `require(dress)(workspace.SoloYard.HangarRing.Docks)`. Each can run again. Save a place version afterwards.
