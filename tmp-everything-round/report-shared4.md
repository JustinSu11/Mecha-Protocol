# Update of the shared place after the first live playtest, 2026-12-28

The five files of 30a0e257 are in the shared place and in the Dry Dock place. Nothing was published.

| Place | Before (backup) | After | Scripts |
|---|---|---|---|
| Mecha Protocol | 492 | 493 | 649, 0 differ, checked again after the test |
| Dry Dock | 3 | 4 | 649, 0 differ |

The shared place was at 491 when it was opened, with 0 differences to the old code. It was saved once as 492 before the swap.

## Test (Play, one player, PC)

| Point | Result |
|---|---|
| Match starts during TEST, normal mech | Platform under it, 4 other mechs in sight, focus is its root (e440) |
| The same, 6 x 6 x 6 cubes | Platform, 5 others, focus right, drives 1,086 studs in 8 s (e441) |
| The same from TRY IT | Platform, 6 others, focus right (e443) |
| Flyer in the yard | Up to 5,807 studs from its dock, turned right round out there, about 225 studs per second, never paused, focus right in 312 of 312 checks (e444) |
| Camera, rock behind the mech | Held at 126 studs, zoomed in there, then drove away: at most 1.1 studs per frame |
| Camera, zooming on the last part of the lift | At most 5.5 studs in a frame of 30 ms |
| Camera in the open | Follows the wheel at once |
| Mech blown up | View of the wreck (e442), results, awake in the hangar, climbs in again |
| Galaxy A06, Rustbox | GOOD, BETTER, 10 CRATES and all prices whole, sideways, upright and back (e445, e446) |

How it was tested: TEST and TRY IT were started by script, through the same requests as the buttons. The bots were held still for the rock test, and the mech was put next to the rock by script. A first rock run didn't count, because a bot had knocked the mech over.

Not seen: watching other mechs after dying. With one player the match ends as soon as they are destroyed.

## Red lines

16 times between 17:03:39 and 17:03:42 UTC, in the first match: `Attempt to shapecast with distance 1024.2 to 1036.2. The maximum distance is 1024.` From `Detour.isClear` (line 65), called by `Detour.step` (113) and `Bots` (558, 654). This update doesn't change those files.

Read in the code, not tried: a bot that backs out of an obstacle looks `LOOK + backed` studs ahead, and nothing limits that to 1,024. The error leaves the loop over all bots, so during those 3 seconds the bots after it may not have been moved. Limiting the distance in `Detour.isClear` would fix it.

The other lines are Studio's missing access to saved data.
