# Studio job 9: 2026-12-22

Local copy with the `src` of dev eb510e95. `local9.rbxmx` built 20 models, 0 failed. Fresh playtest, by day, on a mech. No errors on the player's side and no red lines in the output, only the usual messages that a local copy can't reach the data stores.

| Part | Result |
| --- | --- |
| WarlordHoverStabilizer | Pass on motion: the card swings calmly, at most 0.9 degrees a frame. Its light leaves the part: a bright blue-white spot on the block behind it |
| ColossusHoverStabilizer | **Not right: the hanging stone stands still** (0.00 studs, 0.0 degrees in 6 seconds). Small orange light spot on the block below |
| ExtinctionHoverStabilizer | **Not right: the top and its armor plates stand still** (0.00 studs, 0.0 degrees in 5 seconds). The light stays inside |
| GodHoverStabilizer | Pass on motion: the ring turns and the scales rock, no jumps. Its light leaves the part: a yellow spot on the block behind it |
| ForbiddenHoverStabilizer | Pass on motion: the two stairs turn slowly against each other, the house stands still. Its light leaves the part: a green spot on the block behind it |
| CataclysmHoverPad | Pass. The fan turns flat and shows from below |
| ExtinctionTrack | Pass. No gaps, both end wheels turn: 212.6 studs rolled for 213.7 driven |
| ForbiddenTrack | Pass. No gaps, both end wheels turn with the belt |
| ForbiddenWheel | Pass. Rolls with the ground, the arm turned 1 degree |
| WarlordSkateLeg | Pass on walking: no holes at knee and ankle (`WarlordSkateLeg-film.jpg`). It is an ice skate with a blade: the model has no wheels, so "both wheels turn" can't be checked |

## Why the two cores stand still

In `src/shared/RemakeStabilizers.luau` the scenes `keystone` (Colossus) and `still` (Extinction) have `bones` but no `meshes` list. The three that move have one. A search through all `Remake*.luau` files found only these two. `check-models.luau` doesn't notice it.

**The fix, tried in the local copy only.** One line for each, right after its `bones` line:

```lua
keystone.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA" }
still.meshes = { ["Body_Primary.HaloA"] = "HaloA", ["Body_Glow.HaloA"] = "HaloA", ["Body_Secondary.HaloB"] = "HaloB" }
```

With them the Colossus stone swings up to 8.4 degrees in 6 seconds (at most 0.2 degrees a frame), and the Extinction top and its plates turn 60 degrees in 5 seconds (at most 0.8 degrees a frame). No errors. The fix is not in the repo and not in the saved copy.

## check-models.luau: lines that start with LOOK

The server and the client gave the same lines. This copy is an older local one, so missing models here say nothing about the shared place.

- LOOK parts that show as a plain block: 154 (every ArchSpiderLeg but God's, every QuadLeg but Colossus' and God's, every Blink, Drone, Missile, every Flak but Colossus', every Launcher but Warlord's, every Emp but Cataclysm's)
- LOOK models much bigger or smaller than their part: 3 | ForbiddenRailgun 2.3x, ForbiddenRailgun2 2.3x, ForbiddenRailgun3 2.3x
- LOOK full models below grade 7 (would play an effect): 14 | JunkRepairBeamFull, JunkReverseLegFull, JunkSeekerFull, JunkSkateLegFull, JunkTrackFull, MilitaryThrusterFull, MilitaryWheelFull, RiotHoverPadFull, RiotTrackFull, RiotWheelFull, SiegeTrackFull, SiegeWheelFull, StreetThrusterFull, StreetWheelFull (left over from the earlier test packages)
- LOOK effects that miss a piece of their model: 1 | ForbiddenRailgun:bone Rubble
- LOOK effects that wait for their full model: 81

Totals: 393 models, 54 full, 1184 meshes, held parts 0.

The shared place wasn't opened, saved or changed, and nothing was published. The local copy is kept.
