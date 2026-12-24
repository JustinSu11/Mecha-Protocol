# The new mech dock

**This is the dock of today, for mechs of 12 cubes.** The one for 33 cubes has a lift in place of the walkways: see [the new bay](giant-bay.md).

Justin said on 2026-12-21: "Mech docks need to be reworked". They didn't say what is wrong, so the weak points below are Claude's reading. On the first design they said "The catwalk needs to make sense" and to look at Evangelion, Pacific Rim and Gundam. The walkways below replace that version. Justin approved this version on 2026-12-21 for Dock 01. The other 31 docks wait until they have walked through it. Danny's agent builds it ([D195](../HANDOFF.md#d195-build-the-new-mech-dock-on-dock01)), and [the before shots](dock01-before.jpg) show Dock 01 on 2026-12-22.

![The last version next to the new one](dock-mockup.jpg)

The first picture is the version Justin turned down. The rest are Blender mock-ups at full size, with our own part models as the mech.

| Weak point today | New dock | Reference |
| --- | --- | --- |
| Nothing holds or frames the mech. Four thin posts stand around an empty circle | An open frame around the back and both sides, open at the front, with a spine and power couplings behind the mech | [Gundam's dock in Yokohama](https://www.fun-japan.jp/jp/articles/12704): people stand level with its body and its head |
| The catwalks lead nowhere and can't be reached | See [Walkways](#walkways) | See there |
| A new player first sees the inside of the pilot rig | The rig is open at the back and faces the mech, so the first thing they see is their mech towering over them. The builder stands beside it on the same lit pad | [MechWarrior 5's hangar](https://destructoid.com/?p=224621): a small human staring up at a giant |
| Barrels bigger than the mech stand next to it | Lower racks with mech parts | [Mech hangar kits](https://forums.unrealengine.com/t/lp-architects-mech-hangar-full-modular-500-assets/2876653.md) |
| It isn't clear whose dock it is or where to go | A big bay number behind the mech and on the floor, and a marked lane to the airlock | [Robocraft's garage](https://www.indiedb.com/games/robocraft/images/the-garage-save-as-many-robots-as-you-like): big bay number on the floor |

## Walkways

Each one has a job, a way up, and a height that belongs to the mech.

| Piece | What it is for | Reference |
| --- | --- | --- |
| Lower walkway, 44 studs up, around the back and both sides | Legs and hips | [Pacific Rim's catwalk set](https://deckard.artstation.com/projects/WZ55X?album_id=965699): open scaffolding with railed floors, and the braces show |
| Upper walkway, 80 studs up, around the back and both sides | Shoulders, weapons and CPU, at a pilot's eye level | [Gundam's dock in Yokohama](https://www.fun-japan.jp/jp/articles/12704): one floor at the body, one at the head |
| Bridge across the front, in two halves on hinges | Standing face to face with your mech | [Evangelion's cage](https://wiki.evageeks.org/Evangelion_Cage): one walkway at eye level that pulls back before launch |
| Stairs on the left, a lift on the right | Both stop at both walkways | [MechWarrior 5's hangar](https://www.sarna.net/news/how-nostalgia-and-mechwarrior-5-could-mean-a-better-mechwarrior-6/mechwarrior-5-hanger/): the walkway at cockpit height is a place to walk, not decoration |

Claude's choices, not Justin's: the bridge stands open, so the mech is in full view from the floor. It closes while a pilot is on the upper walkway, and opens as soon as someone plugs into the mech. The heights fit a mech that fills its 120 studs. Shorter ones stand lower than the bridge. The people in the pictures only show the scale.

The pieces come from [dock.py](../../models/map/dock.py), [dock.luau](../../models/map/dock.luau) puts them into a dock, and [DockPlan.luau](../../src/shared/DockPlan.luau) has the numbers that the bridge and the lift share with them.

While the bridge is away, a gate closes each end of the upper walkway, so nobody walks off it. Anyone still on the bridge swings aside with it and waits there until the mech has left.

## What stays

- The mech's spot, 120 by 120 by 120 studs, stays free. The walkways and the closed bridge start 64 studs from its middle.
- Mechs go through every piece of the dock, or a big or lopsided one gets stuck when it turns. Only pilots on foot stand on them. Keep anything that has to stop a mech at least 150 studs to the side of the middle, as the shelves are.
- Rig and builder stay on the ground floor, and players never need the stairs.
- `Rig`, `MechSpot`, `BuilderControls.BuildHere`, `PilotSpawn`, the 12 `Tick` clamps, the `Umbilical`s and the `Emitter` keep their names, because the code looks for them. The front clamps don't stand in the way out.
- The dock is about 270 studs wide, so it also fits the bays with a practice entrance. The racks are left out there.
