# The hangar bay for mechs of 33 cubes

Justin chose on 2026-12-24 that a mech may be 33 cubes (330 studs) in every direction, like [Robocraft's garage bay](https://robocraft.fandom.com/wiki/Garage), up from 12. The arena for it is planned separately. This page is about the hangar. **Nothing here is built yet:** he has to pick a dock first, and one bay gets tested in a local copy before the other 31.

![A typical mech and the biggest one in the same bay](giant-bay.jpg)

These are Blender renders at full size, with our own part models as the mechs. The big one has 378 parts, so the limit of 400 stays.

## Sizes

All numbers are Claude's choice, worked out from a mech of 330 studs that needs a circle of 467 studs to turn. Distances count from the middle of the arena.

| Piece | Today | New |
| --- | --- | --- |
| Arena side of the airlock | 3,202 | 3,202, so the arena doesn't move |
| Airlock platform | 136 wide, 144 deep | 360 by 360 |
| Hangar door | 136 wide, 144 high, at 3,356 | 360 wide, 350 high, at 3,575 |
| Lane around the ring | 234 deep | 361 deep, so the biggest mechs can walk around |
| Middle of the dock | 3,656 | 4,170 for the biggest dock, 4,040 for the smallest |
| Outer wall | 3,750 | 4,480 |
| Lowest roof beam | 198 | 394, with the crane's bridge at 352 below it |
| Lift in the arena | 136 | 360 by 360, one size for all |

The 32 bays stay. A walk of 380 studs from dock to lift becomes 650: about 11 seconds instead of 6 on legs that do 60 studs a second.

## The dock

The proposal is three sizes of the same dock, from one script ([dock.py](../../models/map/dock.py)). The bay shows the one that fits the mech.

| Size | Mechs up to | Walkways at | Room between the walkways |
| --- | --- | --- | --- |
| Today's dock, as Justin approved it for Dock 01 | 120 | 44 and 80 | 128 |
| Large | 200 | 80 and 152 | 208 |
| Giant | 330 | 80, 152 and 224 | 338 |

The stairs have a landing every 36 studs, so every walkway meets them and the lift. Small docks stand further forward, which keeps the walk short and the mech large in view.

The other option is one giant dock for every mech. It is simpler, but the walkways at its sides end about 130 studs away from a typical mech.

## References

| Taken from | What for |
| --- | --- |
| [NASA's Vehicle Assembly Building](https://www.nasa.gov/sites/default/files/atoms/files/vabhighbay3_workplatformsfs.pdf): 20 platform halves on ten levels slide in around the rocket | Walkways that close around what stands there |
| [An aircraft tail dock](https://www.airport-suppliers.com/?p=167204) that fits planes from the 737 to the 777 | One bay for many sizes |
| [The doors of the same NASA building](https://en.wikipedia.org/wiki/Vehicle_Assembly_Building), made of stacked panels | A door that opens only as far as the mech needs |
| [Gundam's dock in Yokohama](https://www.fun-japan.jp/jp/articles/12704) and [Pacific Rim's Shatterdome](https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx) | People level with the head, and small busy things that show the scale |

## Still open

- **Practice entrances:** eight bays have a door to a practice arena behind the dock. The practice arenas have to move outward, and a way 360 studs wide has to fit beside the dock.
- **Duos and trios:** two or three of the biggest mechs don't fit side by side on one platform. Only the Solo ring exists so far.
- **Triangles:** the pieces that come in three sizes have about 116,000, 181,000 and 330,000 triangles. `dock.py` cuts every mesh over Roblox's 20,000 into several, so all three sizes can be uploaded. What 32 of the biggest cost in a full hangar isn't measured.
- **Speed:** 32 of the biggest mechs are not measured.
- The walkway changes in PR 1181 (mechs pass through walkways, posts stay solid) stay true for all three sizes.
