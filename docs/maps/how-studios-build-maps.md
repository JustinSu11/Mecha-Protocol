# How Roblox studios build their maps

Justin said on 2026-12-20 that the arena ground looks right, but that the map still uses lots of primitives, and asked how top Roblox studios make their maps. Claude read what the studios and Roblox have published. Roblox describes the steps in detail. The studios share less, and no source here shows how the makers of Jailbreak, Arsenal or Rivals build theirs.

## Where we are

Claude counted the visible pieces of the Solo yard in the local copy on 2026-12-20:

| Part of the map | Blocks | Cylinders | Wedges | Modeled meshes |
| --- | --- | --- | --- | --- |
| Arena modules, plazas and scrap | 17,353 | 6,867 | 29,826 | 0 |
| Fixed ground and outer wrecks | 2,327 | 852 | 28,400 | 0 |
| Hangar ring | 12,252 | 856 | 0 | 0 |

There are 66 truss parts in the ring as well. The whole yard is still the grey-box stage with colors on it. The 53 pieces that Danny's agent made in Blender for D35 passed the model checker, but aren't in this copy.

Up close, two things give it away: the ground is large flat triangles that each have one color, and the loose scrap is plain blocks and tubes.

## What the studios do

1. **They use plain parts only to plan.** Roblox's team laid out its Beyond the Dark station in parts, tested the sizes and paths, and then replaced them with final art ([Roblox][btd]). Ahlvie, lead map developer of Swordburst 3 at Twin Atlas, also starts with references and a grey box ([Roblox forum][ahlvie]).
2. **They model the pieces in Blender or a similar program, and arrange them in Studio.** Fluorlite, who does environment art at Twin Atlas, says so directly ([Roblox][interviews]). Frontlines made its assets with Blender, Adobe's programs and Substance Painter ([Dexerto][dexerto]).
3. **They make a small kit and use it many times.** The Beyond the Dark station is a handful of wall, floor and trim pieces on one 16-stud grid. One wall panel was placed over 1,000 times ([Roblox][btd]).
4. **They get fine detail from a few shared textures.** In that station, 90% of the architecture shares a handful of trim sheets: one image with strips of panels, bolts and edges that many models use ([Roblox][btd]). The Mystery of Duvall Drive does the same with wood, and tints one texture set into several colors ([Roblox][duvall]).
5. **The ground is sculpted, with materials of its own.** Ahlvie turns parts into Roblox terrain, sculpts it and paints it. Duvall Drive replaced about 10 ground materials to get mud, gravel and puddles ([Roblox][duvall]). On the forum, some builders prefer ground made of meshes for large maps, because terrain works in cells of 4 studs and gets heavy ([one thread][terrain]). That is opinion, not a measurement.
6. **They place props last, to tell what happened there.** Roblox's course says a prop needs only enough shape to be recognized by its outline ([Roblox][polish]).
7. **They keep it light.** Copies of one mesh with the same material are drawn together, if it was uploaded once and then duplicated ([Roblox][perf]). Creatures of Sonaria cut its terrain from 99 million cells to about 25 million ([Roblox][interviews]).

## What that means for us

This is Claude's recommendation. Danny's agent decides how it looks.

1. **Scrap first.** Replace the loose blocks and tubes with a small set of modeled pieces: bent plate, torn beam, crushed pipe, engine block, cable bundle, tire. They repeat all over the yard and are closest to the pilot, so a few models change the most.
2. **Then the ground.** Make the visible ground of each module a smooth mesh, and keep today's wedges as the invisible solid shape. Walking, lifts and sightlines then stay as tested, as long as the mesh follows the wedges closely.
3. **Then the wrecks and the hangar ring,** from the pieces of D35 and one wall kit.
4. **Try it on one module before all 24.** Compare it from the cockpit with today's, and measure it on a phone.

**Textures: decided.** Claude asked whether the map may share a few, and Justin answered on 2026-12-20 to do what the top studios do for their maps. The limit is under [The arena](../design/arena.md#the-arena). Mech parts stay without, because players paint them.

## The first try

Claude built the HookCrane module this way on 2026-12-20. These are test pictures from Blender. Nothing has been uploaded or tried in the game yet.

![The module today in Studio and with the new pieces in Blender](crane-yard.jpg)

| Piece | What it is | Count |
| --- | --- | --- |
| Scrap kit | 10 modeled pieces of 820 to about 5,700 triangles | 577 copies, about 300 of them small new ones |
| Crane and wrecks | Each plain part turned into a girder, a paneled box or a drum at its real size | about 119,000 triangles |
| Ground | One smooth surface in 4 meshes, at most 1.2 studs away from today's wedges | about 26,000 triangles |
| Textures | One metal sheet and one ground | 2 sets, 1024 × 1024 |

The scripts are in `models/map/`: `textures.py` draws the textures, `scrap.py` builds the kit, and `wreck.py` turns plain parts into modeled ones.

Still to do: see it in Studio, check that the scrap and the crane stay within 2 studs of their solid shapes, and measure a full fight on a phone.

[btd]: https://create.roblox.com/docs/resources/beyond-the-dark/building-architecture
[duvall]: https://create.roblox.com/docs/resources/the-mystery-of-duvall-drive/materialize-the-world
[polish]: https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets
[perf]: https://create.roblox.com/docs/performance-optimization/improve
[interviews]: https://about.roblox.com/newsroom/2026/07/roblox-studio-fidelity-creator-interviews-twin-atlas-fluorlite-maximillian-ecos
[ahlvie]: https://devforum.roblox.com/t/creator-spotlight-meet-ahlvie-the-environmental-artist-behind-fantastical-worlds/2964648
[dexerto]: https://www.dexerto.com/roblox/roblox-frontlines-creator-reveals-how-he-made-viral-call-of-duty-inspired-game-2338310/
[terrain]: https://devforum.roblox.com/t/best-method-to-make-large-scale-terrain/3980694
