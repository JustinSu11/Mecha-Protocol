# TEST ONLY: the camera of a new player on a phone, third try

Your start 4 and start 7 gave the cause away: on a touch screen Roblox's own camera goes back to where it looked itself a frame ago, so our turn only lasted while
StartView happened to have switched that off. Now MechCamera switches it off itself. This run first makes the mistake happen on purpose, then checks that it is gone. About 10 minutes.

## Rules (the same as last time)
- Never open the shared Mecha Protocol place or any published place. Only your own local .rbxl. Don't save to the shared place, publish, upload, merge or fix code.
- Leave every Studio window you did not open alone. Before EVERY Studio MCP write, play, save or close, set_active_studio to your own window and check that its name is your
  local file. If another window disconnects when you open yours, stop and report.
- No desktop computer use. Only the Studio MCP. Never press MAKE ME A NEW PLAYER, never buy anything.
- Before opening Studio: 20 GB free on C, and at most one other Studio window in Play. Pick the emulator device BEFORE Play.

## Build
As last time, from `origin/tmp/first-10-retest` (fetch it again), with `batch-test.rbxl` from `D:\projects\mp-test-place\batch-0101\old-2027-01-01\`, into `first-ten-3.rbxl`.
In Edit: `TesterKit` = false and `Lasts` = 3 on the Workspace. Smallest iPhone, sideways.

## Runs
Set the Workspace attributes in Edit before each group. `LateStartView` = 3 is a slow phone: the player is in the mech before StartView runs.

| Group | Attributes | Starts | What should happen |
| --- | --- | --- | --- |
| D | LateStartView 3, NoTrack true | 4 | the old mistake, in most starts |
| E | LateStartView 3 | 8 | never the mistake |
| F | none of the two | 6 | never the mistake |
| G | PC, Beginner "click", Lasts 40, none of the two | 1 | the red mech explodes as before, and SHOP never flashes before the fight |

Of D, E and F keep the last `TEN` line and all `CAM` lines of each start. They say which way the camera came and went (turn, tilt) and how it was held.
A start is good when the target is at 0.50 across and 0.51 down. One picture of a bad start in D, one of a good one in E, and one of every bad start in E or F.
In F, also say whether SHOP was visible at any moment before the red mech exploded (a picture as soon as the loading screen goes, or your small logger).

If two starts of E or F go wrong, stop there and report, don't finish the group.

## Report
How many good starts in D, E and F, the result of G, red errors. Push pictures and lines (`tmp-first-ten/pictures-3/`, `lines-3.txt`) to a new branch `tmp/first-10-pictures-3`, nothing else.
Then device view back to default, close your own window without saving anywhere shared, delete the worktree and the files you made this time. Leave `batch-test.rbxl` where it is.
