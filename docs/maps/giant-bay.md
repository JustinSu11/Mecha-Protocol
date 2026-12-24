# The hangar bay for mechs of 33 cubes

Justin chose on 2026-12-24 that a mech may be 33 cubes (330 studs) in every direction, like [Robocraft's garage bay](https://robocraft.fandom.com/wiki/Garage), up from 12. The arena for it is planned separately. This page is about the hangar. **Nothing here is in the game yet:** one bay gets tested in a local copy first, and Justin sees the finished look before the other 31.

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
| Middle of the dock | 3,656 | 4,170 |
| Outer wall | 3,750 | 4,480 |
| Lowest roof beam | 198 | 394, with the crane's bridge at 352 below it |
| Lift in the arena | 136 | 360 by 360, one size for all |

The 32 bays stay. A walk of 380 studs from dock to lift becomes 785: about 13 seconds instead of 6 on legs that do 60 studs a second.

The door comes down in four leaves of 88 studs that hang behind one another, because a door in one piece would stick out of the roof.

## The dock

**Every bay has the same big dock, for small mechs too.** Justin picked that on 2026-12-24 over a dock in three sizes. It has walkways at 80, 152 and 224 studs, with 338 studs of room between the two sides, and the bridge belongs to the highest one. The stairs have a landing every 36 studs, and the lift stops at the floor and at each walkway. A typical mech stands about 130 studs from the walkways at its sides.

[dock.py](../../models/map/dock.py) makes its pieces, [giant_bay.luau](../../models/map/giant_bay.luau) builds the hall and the airlock around it, [dock.luau](../../models/map/dock.luau) puts the dock into them, and [DockPlan](../../src/shared/DockPlan.luau) has the numbers they share with the code. The hall is plain parts at final size: they stay as what mechs and pilots bump into, and the modeled walls, roof and floor go in front of them. [A test](../../tests/giantBay.luau) runs these scripts and checks that the biggest mech gets from its dock to the lift.

## References

| Taken from | What for |
| --- | --- |
| [NASA's Vehicle Assembly Building](https://www.nasa.gov/sites/default/files/atoms/files/vabhighbay3_workplatformsfs.pdf): 20 platform halves on ten levels slide in around the rocket | Walkways that close around what stands there |
| [An aircraft tail dock](https://www.airport-suppliers.com/?p=167204) that fits planes from the 737 to the 777 | One dock for every size |
| [The doors of the same NASA building](https://en.wikipedia.org/wiki/Vehicle_Assembly_Building), made of stacked panels | A door in several leaves |
| [Gundam's dock in Yokohama](https://www.fun-japan.jp/jp/articles/12704) and [Pacific Rim's Shatterdome](https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx) | People level with the head, and small busy things that show the scale |

## Still open

- **Practice entrances:** eight bays have a door to a practice arena behind the dock. The practice arenas have to move outward, and a way 360 studs wide has to fit beside the dock.
- **Duos and trios:** two or three of the biggest mechs don't fit side by side on one platform. Only the Solo ring exists so far.
- **Triangles:** the dock has about 273,000, its shelves, clamps and props included. Its bolts, railing posts and floor plates are as simple as a pilot can't tell, because there are hundreds of each. `dock.py` cuts every mesh over Roblox's 20,000 into several, so it can be uploaded. What 32 of them cost in a full hangar isn't measured.
- **Speed:** 32 of the biggest mechs are not measured.
- **The picture above** still shows the small dock on the left, from before Justin's pick.
