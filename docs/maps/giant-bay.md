# The hangar bay for mechs of 33 cubes

Justin chose on 2026-12-24 that a mech may be 33 cubes (330 studs) in every direction, like [Robocraft's garage bay](https://robocraft.fandom.com/wiki/Garage), up from 12. The arena for it is planned separately. On the same day he chose to make that arena 2.5 times wider, so the ring moved out with it. This page is about the hangar. **Nothing here is in the game yet.** Justin approved the finished look for all 32 bays on 2026-12-24. They get built and measured in a local copy first, and go into the game together with the new arena.

![A typical mech and the biggest one in the same bay](giant-bay.jpg)

These are Blender renders at full size, with our own part models as the mechs. The big one has 378 parts, so the limit of 400 stays.

## Sizes

All numbers are Claude's choice, worked out from a mech of 330 studs that needs a circle of 467 studs to turn. Distances count from the middle of the arena.

| Piece | Today | New |
| --- | --- | --- |
| Arena side of the airlock | 3,202 | 8,002 |
| Airlock platform | 136 wide, 144 deep | 360 by 360 |
| Hangar door | 136 wide, 144 high, at 3,356 | 360 wide, 350 high, at 8,375 |
| Lane around the ring | 234 deep | 361 deep, so the biggest mechs can walk around |
| Middle of the dock | 3,656 | 8,970 |
| Outer wall | 3,750 | 9,280 |
| Width of a bay at its dock | 720 | 822 |
| Lowest roof beam | 198 | 394, with the crane's bridge at 352 below it |
| Lift in the arena | 136 | 360 by 360, one size for all |

The 32 bays stay. A walk of 380 studs from dock to lift becomes 785: about 13 seconds instead of 6 on legs that do 60 studs a second. Mechs get about 2.5 times faster together with the wider arena, so it ends up shorter in time than today.

The wall towards the arena is 440 high now, so the dome starts 412 studs up instead of 180. Any lower, and it would hang in the openings of the airlocks. Its top goes up from about 1,600 to about 3,560 studs, so it stays as round over the wider arena, and has 32 sides instead of 16 (Claude's choice).

The door comes down in four leaves of 88 studs that hang behind one another, because a door in one piece would stick out of the roof. The top one hangs closest to the hangar, right behind the lintel, so no dark slot shows over the closed door.

## The dock

**Every bay has the same big dock, for small mechs too.** Justin picked that on 2026-12-24 over a dock in three sizes.

**A lift like MechWarrior 5's in place of walkways.** Justin asked for it on 2026-12-24: "I want more like mech warrior 5, they have like a lift instead of a catwalk". The mech stands free on its floor, with only the spine behind it. An open tower stands beside its way out, next to the pilot's rig. Its platform goes up to 15 studs below the top of the mech in this dock, and then slides towards it until about 15 studs are left to the closest part at that height. So a pilot gets close to the head of a small mech too, and to a gun on a mast in the middle of a wide one. It comes down by itself after 3 seconds with nobody on it, and when the mech gets a pilot. Going up is optional: the rig and the build desk stay on the floor. The numbers are Claude's choice.

| Mech | The platform goes up | and out | in |
| --- | --- | --- | --- |
| 80 wide, 110 high, 58 deep | 94 studs | 186 studs | 5.7 s |
| 120 in every direction | 104 | 157 | 5.6 s |
| 330 in every direction | 314 | 29 | 5.8 s |

**It works in Studio** (2026-12-24, in a local copy, with plain bars in place of its model): up and down with a small, a 330-stud and a lopsided mech, and nobody falls off by jumping at the railings. With its real model it passed again on the same day: it goes up first and slides after that, waits while the pilot is on it, and touches none of the three mechs.

**The spine and the bay number go away on a pilot's own screen** while they are between the mech and its camera, like the roof over a tall one. They carry the tag `BehindMech`. In Studio the black back of the number covered most of a 330-stud mech (Claude's choice).

[dock.py](../../models/map/dock.py) makes its pieces, [giant_bay.luau](../../models/map/giant_bay.luau) builds the hall and the airlock around it, [dock.luau](../../models/map/dock.luau) puts the dock into them, and [DockPlan](../../src/shared/DockPlan.luau) has the numbers they share with the code. The hall is plain parts at final size: they stay as what mechs and pilots bump into, and the modeled walls, roof and floor go in front of them. The modeled walls stand 30 studs in front of the plain ones, so a solid plinth 56 high stops pilots there (`WallFoot`). Mechs go through it, like through a dock. [A test](../../tests/giantBay.luau) runs these scripts and checks that the biggest mech gets from its dock to the lift.

## Practice arenas

The way into a practice arena goes straight out between two docks, through a doorway in the outer wall that is as wide and as high as the one to the lift. Today it lies beside a dock and goes around two corners, which a 330-stud mech can't do. Behind it lies a room of 1,500 by 1,284 studs with walls of 440 and no roof, so it is as bright as outside. All of this is Claude's choice, and [giant_practice.luau](../../models/map/giant_practice.luau) builds it in plain parts.

- There is one behind the middle of each hall: behind bays 2, 6, 10, 14, 18, 22, 26 and 30, each between that bay and the next.
- The way in runs 20 studs beside the line between the two bays, towards the next one, because the lift of the first dock stands closer to it. The two docks beside it have no shelves and no small props on that side, and the hall no piers there. Modeled pieces have to leave the same gap: 360 studs wide, from the lane to the wall.
- Nobody shoots out, although the way in is straight: a shot ends at the edge of the arena ([Practice](../../src/server/Practice.luau)).
- **The doorway can be seen from the lane** 480 studs ahead next to docks with mechs of 120 studs, and 320 studs ahead between two of the biggest mechs. The rule of 150 free studs beside a doorway is for the present ring.
- [A test](../../tests/giantPractice.luau) takes the biggest mech from the lane into the arena.

## All 32 bays

**Eight halls of four docks.** This is Claude's proposal, and Justin hasn't picked yet between it and one connected ring with the docks far apart. On the wider ring, 32 docks at even spacing would stand about 1,770 studs apart, more than five of the biggest mechs side by side. So they stand together in halls of four, 822 studs apart, and plain wall closes the ring between the halls. [giant_plan.luau](../../models/map/giant_plan.luau) has the angles and the radius. The even ring is two other numbers there.

[giant_ring.luau](../../models/map/giant_ring.luau) builds every bay, dock and practice arena with the scripts above, and then [giant_outside.luau](../../models/map/giant_outside.luau) moves what is in the way of the larger ring. All of this is Claude's choice:

- **On the roof:** the fence, the power works and the watch towers go up by 216 studs and stay with their bays. The watch towers stand between two halls. A roof over the airlocks closes the gap that the arena could look into from high ground.
- **The foundry** goes behind the new wall and the practice arenas. It grows to 3.5 times its size, or the taller hangar would hide its chimneys.
- **The elevator** stands in front of the pier between bays 1 and 2, and the spectators' gallery in front of the one between bays 3 and 4. Both open towards the lane, and their stops in the Travel menu go with them.
- **The first spawn** moves beside the lane at bay 1.
- **From across the arena:** devices load 3,328 studs around a player, and the ring is 16,000 wide. So every device always keeps the plain halls, the wall between them, the ground behind and the foundry. The modeled pieces load only nearby.
- **Sun:** the roof and the walls cast no shadow, so the hangar's sun reaches the mechs. Only the piers do.
- **The ground behind the ring** is flat plates out to about 12,900 studs, because the arena's terrain ends at the ring. It shows from high up in the arena.
- The old ground under the halls and practice arenas gets cleared.

[A test](../../tests/giantRing.luau) builds all of it and walks the biggest mech through every hall.

## References

| Taken from | What for |
| --- | --- |
| [MechWarrior 5's mech bay](https://store.steampowered.com/app/784080), fourth picture, and [a player's clip](https://www.tiktok.com/@jester0228/video/7246160856340385067) | A mech that stands free, the open lift tower beside it, and a platform on an arm |
| [The doors of the same NASA building](https://en.wikipedia.org/wiki/Vehicle_Assembly_Building), made of stacked panels | A door in several leaves |
| [Gundam's dock in Yokohama](https://www.fun-japan.jp/jp/articles/12704) and [Pacific Rim's Shatterdome](https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx) | People level with the head, and small busy things that show the scale |

## Still open

- **The ground of the practice arenas:** they are plain rooms so far. The design doc wants them to be small copies of the arena, which is being rebuilt.
- **Duos and trios:** two or three of the biggest mechs don't fit side by side on one platform. Only the Solo ring exists so far.
- **Triangles:** the dock has about 76,000 without its lift, its two shelves and clamps included. With the walkways it had 395,000. What 32 of them cost in a full hangar isn't measured.
- **Speed:** 32 bays with 32 of the biggest mechs are not measured.
- **The picture above** still shows the walkways, from before Justin asked for the lift.
