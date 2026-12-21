# The new mech dock

Justin said on 2026-12-21: "Mech docks need to be reworked". They didn't say what is wrong, so the weak points and the design below are Claude's reading. **Not approved yet, and not in the game.**

![Today's dock next to the new one](dock-mockup.jpg)

Today's side is drawn from the real parts in [dock01.json](dock01.json), and the bottom left picture is the game. The new side is a Blender mock-up at full size, with our own part models as the mech.

| Weak point today | New dock | Reference |
| --- | --- | --- |
| Nothing holds or frames the mech. Four thin posts stand around an empty circle | Two service towers with three decks each and a spine behind the mech with power couplings, so it stands in a cradle | [NASA's VAB](https://www.nasa.gov/sites/default/files/atoms/files/vab_platforms_20160524.pdf): ten levels of platforms in halves that slide in from both sides |
| The catwalks can't be reached | Stairs on the outside of each tower lead to every deck | [Pacific Rim's Shatterdome](https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx): scaffolding with people at work on the machine |
| A new player first sees the inside of the pilot rig | The rig is open at the back and faces the mech, so the first thing they see is their mech towering over them. The builder stands beside it on the same lit pad | [MechWarrior 5's hangar](https://destructoid.com/?p=224621): a small human staring up at a giant |
| Barrels bigger than the mech stand next to it | Lower racks with mech parts | [Mech hangar kits](https://forums.unrealengine.com/t/lp-architects-mech-hangar-full-modular-500-assets/2876653.md) |
| It isn't clear whose dock it is or where to go | A big bay number behind the mech and on the floor, and a marked lane to the airlock | [Robocraft's garage](https://www.indiedb.com/games/robocraft/images/the-garage-save-as-many-robots-as-you-like): big bay number on the floor |

## What stays

- The mech's spot, 120 by 120 by 120 studs, stays free. All decks stop 60 studs from its middle, with their flaps up.
- Rig and builder stay on the ground floor, and players never need the stairs.
- `Rig`, `MechSpot`, `BuilderControls.BuildHere`, `PilotSpawn`, the 12 `Tick` clamps, the `Umbilical`s and the `Emitter` keep their names, because the code looks for them. The front clamps don't stand in the way out.
- The dock is about 270 studs wide, so it also fits the bays with a practice entrance. The racks are left out there.

## Placement

A dock never shares the middle of a bay with an entrance. It stands at least 150 studs beside the doorway, and the doorway can be seen from 480 studs away on the walkway. [entrances.luau](../../models/map/entrances.luau) has the rule, and `lune run check` tries it on [the layout](hangar-layout.json).
