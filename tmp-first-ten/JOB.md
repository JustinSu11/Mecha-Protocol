# TEST ONLY: does holding FIRE alone destroy the red mech on a phone? Fifth round, about 12 minutes

You found it: on your 360x640 phone the crosshair started under the red mech. The cause: Roblox draws behind the notch too, but the crosshair is in the middle of the rest
of the screen, so it points lower than the camera. Now the view starts with the crosshair 5 studs above the middle of the red mech's body, on every screen.
This branch is PR 1554 with the newest dev. Nothing here gets merged.

## Rules (the same as last time)
- Never open the shared Mecha Protocol place or any published place. Only your own local .rbxl. Don't save to the shared place, publish, upload, merge or fix code.
- Leave every Studio window you did not open alone. Before EVERY Studio MCP write, play, save or close, set_active_studio to your own window and check that its name is your
  local file. If another window disconnects when you open yours, stop and report.
- No desktop computer use. Only the Studio MCP. Never press MAKE ME A NEW PLAYER, never buy anything.
- Before opening Studio: 20 GB free on C, and at most one other Studio window in Play. Pick the emulator device BEFORE Play.

## Build
As last time, from `origin/tmp/first-10-round5`, with `batch-test.rbxl` from `D:\projects\mp-test-place\batch-0101\old-2027-01-01\`, into `first-ten-5.rbxl`.
`TesterKit` = false on the Workspace.

## Runs
In each start: hold FIRE as soon as the loading screen is gone, never touch the view, and let go when the red mech explodes or after 30 seconds.

| Group | Screen | Starts |
| --- | --- | --- |
| A | your 360x640 phone, upright | 4 |
| B | the same phone on its side, 640x360 | 4 |
| C | smallest iPhone, sideways | 2 |
| D | an iPhone with a notch or Dynamic Island from the emulator's own list, once upright and once sideways | 2 |
| E | PC, holding the left mouse button | 2 |

For each start write down: the seconds from the first FIRE to the explosion, the number of hits, and, in the frame before the first shot, where the crosshair points: the ray of
`camera:ViewportPointToRay(camera.ViewportSize / 2)` at the distance of the red mech, in studs beside and above its middle (`Target<UserId>` in workspace.Mechs, its pivot).
Expected: it explodes in every start, within about 8 seconds, and the crosshair is 0 beside and about 5 above the middle (from 10 below to 25 above still works).
Also say once whether the view looks right at the start: own mech whole in the lower half, red mech ahead, no jump of the view after the loading screen.
One picture for each group, taken before the first shot. If two starts of one group fail, stop that group, write down the numbers and go on.

## Report
Pass or fail for each group with the numbers, red errors, and what you could not test. Push pictures and lines (`tmp-first-ten/pictures-5/`, `lines-5.txt`) to a new branch
`tmp/first-10-pictures-5`, nothing else. Pictures must not show an account name.
Then device view back to default, close your own window without saving anywhere shared, delete the worktree and the files you made this time. Leave `batch-test.rbxl` where it is.
