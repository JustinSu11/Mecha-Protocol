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

The door comes down in four leaves of 88 studs that hang behind one another, because a door in one piece would stick out of the roof. The top one hangs closest to the hangar, right behind the lintel, so no dark slot shows over the closed door.

## The dock

**Every bay has the same big dock, for small mechs too.** Justin picked that on 2026-12-24 over a dock in three sizes.

**A lift like MechWarrior 5's in place of walkways.** Justin asked for it on 2026-12-24: "I want more like mech warrior 5, they have like a lift instead of a catwalk". The mech stands free on its floor, with only the spine behind it. An open tower stands beside its way out, next to the pilot's rig. Its platform goes up to 15 studs below the top of the mech in this dock, and then slides towards it until about 15 studs are left to the closest part at that height. So a pilot gets close to the head of a small mech too, and to a gun on a mast in the middle of a wide one. It comes down by itself after 3 seconds with nobody on it, and when the mech gets a pilot. Going up is optional: the rig and the build desk stay on the floor. The numbers are Claude's choice.

| Mech | The platform goes up | and out | in |
| --- | --- | --- | --- |
| 80 wide, 110 high, 58 deep | 94 studs | 186 studs | 5.7 s |
| 120 in every direction | 104 | 157 | 5.6 s |
| 330 in every direction | 314 | 29 | 5.8 s |

**It works in Studio** (2026-12-24, in a local copy, with plain bars in place of its model): up and down with a small, a 330-stud and a lopsided mech, and nobody falls off by jumping at the railings. Since then it goes up first and slides after that, and it gets closer to a lopsided mech. That part isn't seen in Studio yet.

**The spine and the bay number go away on a pilot's own screen** while they are between the mech and its camera, like the roof over a tall one. They carry the tag `BehindMech`. In Studio the black back of the number covered most of a 330-stud mech (Claude's choice).

[dock.py](../../models/map/dock.py) makes its pieces, [giant_bay.luau](../../models/map/giant_bay.luau) builds the hall and the airlock around it, [dock.luau](../../models/map/dock.luau) puts the dock into them, and [DockPlan](../../src/shared/DockPlan.luau) has the numbers they share with the code. The hall is plain parts at final size: they stay as what mechs and pilots bump into, and the modeled walls, roof and floor go in front of them. [A test](../../tests/giantBay.luau) runs these scripts and checks that the biggest mech gets from its dock to the lift.

## References

| Taken from | What for |
| --- | --- |
| [MechWarrior 5's mech bay](https://store.steampowered.com/app/784080), fourth picture, and [a player's clip](https://www.tiktok.com/@jester0228/video/7246160856340385067) | A mech that stands free, the open lift tower beside it, and a platform on an arm |
| [The doors of the same NASA building](https://en.wikipedia.org/wiki/Vehicle_Assembly_Building), made of stacked panels | A door in several leaves |
| [Gundam's dock in Yokohama](https://www.fun-japan.jp/jp/articles/12704) and [Pacific Rim's Shatterdome](https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx) | People level with the head, and small busy things that show the scale |

## Still open

- **Practice entrances:** eight bays have a door to a practice arena behind the dock. The practice arenas have to move outward, and a way 360 studs wide has to fit beside the dock.
- **Duos and trios:** two or three of the biggest mechs don't fit side by side on one platform. Only the Solo ring exists so far.
- **Triangles:** the dock has about 76,000 without its lift, its two shelves and clamps included. With the walkways it had 395,000. What 32 of them cost in a full hangar isn't measured.
- **Speed:** 32 of the biggest mechs are not measured.
- **The picture above** still shows the walkways, from before Justin asked for the lift.
