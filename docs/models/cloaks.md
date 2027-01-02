# The cloaking parts

One cloaking part for each grade, new on 2026-12-24. What the part does is under "Ability parts" in [Combat and damage](../design/combat.md#combat-and-damage). Justin approved the look of all twelve on 2026-12-24, from this picture:

![The approved look, drawn in a browser](cloaks.jpg)

The names, the ideas, the models and the effects are Claude's choice. They were built from the [part direction guide](../references/part-direction/README.md). What ships looks like this, drawn in a browser that works about like Roblox. Nobody has seen them in Studio yet:

![The game models, up close](cloaks-game.jpg)

**The outline of the type:** two shells that half close around something you look at through a tall slit. Every part is 14 x 14 x 14 studs and joins the mech at its bottom.

## Grades 1 to 6

No theme and no effect, as for [every part below grade 7](../design/parts.md#part-grades). All six have the same dark lens on a drum, and eight upright plates on two curved rails. `models/kit/cloak.py` holds that outline. Only the material, the joints and the wear change. Each has one model in 5 meshes, for close up and far away. It is built at its final number of triangles, so that nothing breaks when a model gets thinned.

| Part | Look | Triangles |
| --- | --- | --- |
| Shower Curtain, `JunkCloak` | Torn, rusty sheets, patches, welds, straps and a spring | 13,257 |
| Dust Sheet, `SalvageCloak` | Panels of three different machines, big bolts, old numbers | 13,620 |
| Tinted Glass, `StreetCloak` | Blue with white racing stripes, drilled plates, chrome side pipes | 13,805 |
| Smoke Screen, `RiotCloak` | Black and white shield plates with view ports, a cage over the lens, hazard stripes | 13,972 |
| Camo Net, `MilitaryCloak` | Olive plates with vents, lifting eyes, latches and stencils | 13,917 |
| Fog of War, `SiegeCloak` | Thick split plates, heavy red rivets, a red band, battle scars | 13,990 |

## Grades 7 to 12

Effects: `src/shared/RemakeCloak*.luau`, one file for each part.

| Part | Idea | What moves | Triangles, on every mech / up close |
| --- | --- | --- | --- |
| Cloak and Dagger, `WarlordCloak` | Two iron war fans, half closed around a smoke lantern | Indigo smoke breathes in the lamp and creeps out through the slits | 9,145 / 76,346 |
| Whiteout, `ColossusCloak` | A snow machine buried by its own blizzard: one shell is orange steel, the other has turned into ice | Driving snow behind the slit, and a marker pole that rocks in it | 9,128 / 59,449 |
| Fata Morgana, `CataclysmCloak` | Hot foil sheets bend the air until a castle hangs upside down in the sky | The bands of the mirage slide, loose foils float around the part | 11,986 / 46,368 |
| Hollow Shroud, `ExtinctionCloak` | A heavy cloak that hangs as if somebody wore it, and nobody is there | The two halves breathe, green mist rises, a black trail leaves the hem | 12,211 / 48,227 |
| Total Eclipse, `GodCloak` | The case of an astronomical clock around a black disc that hides a sun | The bright bead wanders around the rim, moons run on their rails | 8,978 / 60,908 |
| Never Was, `ForbiddenCloak` | A small world that is being erased, between a shell of black glass and one that is only drawn in light | The world sways, squares lift off its cut edge and vanish | 12,057 / 62,821 |

## What they were built from

- **Warlord:** iron war fans of the samurai (tessen).
- **Colossus:** snow guns with a ring of nozzles, whiteouts in Antarctica and the marker flags along polar routes.
- **Cataclysm:** photos and drawings of Fata Morgana mirages, and the cloak of hot carbon nanotube sheets that UT Dallas built.
- **Extinction:** kinds of folds in cloth, and the mourners of the tomb in Dijon.
- **God:** the corona and Baily's beads, the Prague astronomical clock and orreries.
- **Forbidden:** globes drawn as a grid, and small worlds built from cubes.
- **Grades 1 to 3:** improvised vehicle armor, rat rods and side pipes. Grades 4 to 6 follow the approved parts of their grade.
