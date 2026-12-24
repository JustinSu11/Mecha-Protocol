# The hangar for mechs of 33 cubes

Justin chose on 2026-12-24 that a mech may be 33 cubes (330 studs) in every direction, like [Robocraft's garage bay](https://robocraft.fandom.com/wiki/Garage), up from 12. On the same day he chose one connected ring of 32 docks around a yard, and the arena moved out from the middle of it. This page is about the hangar and its yard. **Nothing here is in the game yet.** Justin approved the finished look for all 32 bays on 2026-12-24. They get built and measured in a local copy first, and go into the game together with the new arenas.

![A typical mech and the biggest one in the same bay](giant-bay.jpg)

These are Blender renders at full size, with our own part models as the mechs. The big one has 378 parts, so the limit of 400 stays.

## Sizes

All numbers are Claude's choice, worked out from a mech of 330 studs that needs a circle of 467 studs to turn. Distances count from the middle of the yard, where the arena is today.

| Piece | Today | New |
| --- | --- | --- |
| Wall of the yard, where the gates start | 3,202 | 3,202 |
| Gate, once the airlock's door | 136 wide, 144 high, at 3,356 | 360 wide, 350 high, up to 3,575 |
| Way to the match | A lift of 136 by 144 in the airlock | A hatch under each mech, wherever it stands in the yard |
| Basement under the yard | None | 490 deep, with walls at 3,480 |
| Lane around the ring | 234 deep | 361 deep, so the biggest mechs can walk around |
| Middle of the dock | 3,656 | 4,170 |
| Outer wall | 3,750 | 4,480 |
| Width of a bay at its dock | 720 | 822 |
| Lowest roof beam | 198 | 394, with the crane's bridge at 352 below it |
| Lift in the arena | 136 | 360 by 360, one size for all |

The middle of the hangar lies 7,500 studs from the middle of the map, and the two arenas on the other side of it. The ground around the hangar ends 5,900 studs from its middle, and nothing of the arenas comes closer than 5,980. [giant_plan.luau](../../models/map/giant_plan.luau) has these numbers for all the scripts.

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

[dock.py](../../models/map/dock.py) makes its pieces, [giant_bay.luau](../../models/map/giant_bay.luau) builds the hall and the gate, [dock.luau](../../models/map/dock.luau) puts the dock into them, and [DockPlan](../../src/shared/DockPlan.luau) has the numbers they share with the code. The hall is plain parts at final size: they stay as what mechs and pilots bump into, and the modeled walls, roof and floor go in front of them. The modeled walls stand 30 studs in front of the plain ones, so a solid plinth 56 high stops pilots there (`WallFoot`). Mechs go through it, like through a dock. [A test](../../tests/giantBay.luau) runs these scripts and checks that the biggest mech gets from its dock through the gate to its waiting place.

## The yard

![The yard with its stage, road and targets](the-yard.jpg)

**The picture still shows 32 launch pads.** They are gone, and the floor is whole.

**Everyone waits together in one yard.** Justin said on 2026-12-24 at 09:49 UTC: "I want them to be forced together so that the gathering area cant be empty thats why I had them loaded up in the ring so that they hang out where they spawn in and there really is no other place to be until the match starts. The yard will be weapons damage off so they can still shoot and fly and move and test their mechs and weapons but they can also just hangout too in their mechs". So the docks, the way to the match and the place to try out weapons all open to the same yard, and the practice arenas and airlocks go away. [The design doc](../DESIGN.md) has the rules for weapons there.

**Being out in the yard in a mech means ready.** On the card with this picture, Justin picked "Yes, but get ready in docks" on 2026-12-24 at 10:48 UTC, and explained at 10:51: "Well i meant that the mechs still sit in the docks and you pilot them out into the yard when ready". Asked whether being out in the yard also counts as ready for the match, he said yes. Players who are still in their dock or on foot sit it out.

What stands in the yard is Claude's choice, and so are all its numbers.

| From the middle | What | Size |
| --- | --- | --- |
| 0 | The stage: a deck for pilots with a rail, and four big screens above it | 660 wide with eight sides, 64 high. A screen is 520 by 292 |
| 800 to 1,160 | The road for the Getaway, the train that a mech pulls | 360 wide, so the biggest mech fits on it |
| 1,400 to 1,500 | Eight groups with a round target, a target mech and two pieces to hide behind | 45 degrees apart |
| 2,300 | 32 waiting places, one straight ahead of each dock. Nothing shows there | 450 apart |
| 3,202 | The gates to the docks | 360 wide |

- **The way to the match** (Claude's choice): when it starts, a hatch opens under each mech where it stands, and the mech sinks 352 studs, so the tallest one is gone. The code does that. The floor itself has no holes, and the gates always stay open. The four leaves of each door hang over them.
- **The basement** (Claude's choice) is a dark room under the whole yard, so a pilot who sinks doesn't look into empty sky. Its walls stand past the end of the yard, because a mech of 330 studs at the edge reaches 3,435. It is solid, because the camera only stops at solid parts.
- **Waiting places:** bots wait there for the match, and new players get led there. Each one is an unseen mark, `Platform` in the model `AirlockNN`. A player can wait anywhere in the yard.
- **The stage is for pilots on foot.** They get there with the stop "Stage" in the Travel menu. An unseen wall over its rail keeps them on the deck. It goes up to the top of the screens and has a lid, so a mech that flies can't end up between the screens and the edge. Shots at the stage end at it too.
- **A forcefield dome keeps flying mechs in.** It closes 1,600 studs up, and [Dome.luau](../../src/server/Dome.luau) builds it when the game starts.
- **Weapons work up to the top of the dome.** A mech of 330 studs that stands on top of the stage reaches 885.
- **The target mechs** stand where [giant_yard.luau](../../models/map/giant_yard.luau) puts an unseen box, with room for one of 120 studs to turn. They look at the gates.
- **Everything plain is always there** on every device, because the yard is 6,404 studs wide and only 3,328 around a player load.

How long the ways take a mech, at 330 studs a second for the fastest and 150 for the slowest:

| From | To | Studs | Seconds |
| --- | --- | --- | --- |
| Dock | Its waiting place | 1,870 | 6 to 12 |
| Waiting place | The middle of the road | 1,320, or up to 1,610 around the targets | 4 to 11 |
| Dock | The stage | 3,840 | 12 to 26 |
| Once around the road | | 6,160 | 19 to 41 |

On foot, at 16 studs a second, the stage is 4 minutes away. That is why it has a stop in the Travel menu.

[A test](../../tests/giantYard.luau) checks that the floor is whole, that the biggest mech gets from every waiting place to the road and all the way around it, that nothing gets onto the stage, and that the basement is closed for a mech that sinks anywhere. [Another one](../../tests/yardDome.luau) looks for a way out of the yard.

## All 32 bays

[giant_ring.luau](../../models/map/giant_ring.luau) builds every bay and dock and the yard with the scripts above, and then [giant_outside.luau](../../models/map/giant_outside.luau) moves what stood around the old ring. All of this is Claude's choice:

- **On the roof:** the fence, the power works and the watch towers move with the ring and go up by 216 studs. A roof over the gates closes the gap that a flying mech could look into.
- **The foundry** stands behind the new wall and grows to 1.75 times its size, or the taller hangar would hide its chimneys. Any larger than 1.85, and its buildings would stand in each other.
- **The elevator** stands in front of the pier between bays 1 and 2, and the spectators' gallery in front of the one between bays 3 and 4. Both open towards the lane, and their stops in the Travel menu go with them.
- **The first spawn** moves beside the lane at bay 1.
- **From across the yard:** every device always keeps the plain halls, the yard, the ground behind and the foundry. The modeled pieces load only nearby.
- **Sun:** the roof and the walls cast no shadow, so the hangar's sun reaches the mechs. Only the piers do.
- **The ground behind the ring** is flat plates. It shows to mechs that fly, and past a mech so tall that its pilot loses the roof.
- **The roof stays away for the pilot of a tall mech until its camera is out too.** A camera 660 studs behind a mech is still inside when the mech is through the gate.
- The old ground in the hall, the yard and the basement gets cleared, and nothing outside of the hangar.

[A test](../../tests/giantRing.luau) builds all of it, walks the biggest mech all the way around, and checks that nothing reaches into the arenas.

## References

| Taken from | What for |
| --- | --- |
| [MechWarrior 5's mech bay](https://store.steampowered.com/app/784080), fourth picture, and [a player's clip](https://www.tiktok.com/@jester0228/video/7246160856340385067) | A mech that stands free, the open lift tower beside it, and a platform on an arm |
| [Splatoon 3's lobby](https://www.nintendo.com/us/whatsnew/ask-the-developer-vol-7-splatoon-3-part-3/) | Players try out weapons and warm up while they wait, and see the others do it |
| [The LS Car Meet of GTA Online](https://gamesbeat.com/gta-online-gets-a-big-update-with-combat-free-los-santos-tuners-social-space/) | One shared place without fighting to show off what you built, with a track to drive it |
| [The doors of the same NASA building](https://en.wikipedia.org/wiki/Vehicle_Assembly_Building), made of stacked panels | A door in several leaves |
| [Gundam's dock in Yokohama](https://www.fun-japan.jp/jp/articles/12704) and [Pacific Rim's Shatterdome](https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx) | People level with the head, and small busy things that show the scale |

## Still open

- **The basement in Studio:** nobody has looked at it there yet, with a mech that sinks at the edge of the yard.
- **The screens** are plain dark boards. A live picture of the fight on them isn't proven in Roblox.
- **Duos and trios:** two or three of the biggest mechs don't fit side by side on one lift in the arena. Only the Solo ring exists so far.
- **Triangles:** the dock has about 76,000 without its lift, its two shelves and clamps included. With the walkways it had 395,000. What 32 of them cost in a full hangar isn't measured.
- **Speed:** 32 bays with 32 of the biggest mechs are not measured, and now all of them can be in view at once.
- **The first picture** still shows the walkways, from before Justin asked for the lift.
