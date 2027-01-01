# TEST ONLY: the finished start of a new player, second try

Two things were fixed since your first round: a player who only clicks never finished the red mech, and on the phone the camera faced the wrong way in 1 of 13 starts.
This checks both. About 10 minutes. Nothing here measures the frame rate.

## Rules (the same as last time)
- Never open the shared Mecha Protocol place or any published place. Only your own local .rbxl. Don't save to the shared place, publish, upload, merge or fix code.
- Leave every Studio window you did not open alone. Before EVERY Studio MCP write, play, save or close, set_active_studio to your own window and check that its name is your
  local file. If another window disconnects when you open yours, stop and report.
- No desktop computer use. Only the Studio MCP. Never press MAKE ME A NEW PLAYER, never buy anything.
- Before opening Studio: 20 GB free on C, and at most one other Studio window in Play. Pick the emulator device BEFORE Play.

## Build
1. `git fetch origin tmp/first-10-retest`, then a temporary detached worktree of it.
2. `rojo build default.project.json -o code.rbxl`, then `lune run tmp-first-ten/place.luau <batch-test.rbxl> code.rbxl first-ten-2.rbxl`.
   `batch-test.rbxl` is where you moved it last time: `D:\projects\mp-test-place\batch-0101\old-2027-01-01\`.
3. Open `first-ten-2.rbxl` in its own window. In Edit: `workspace:SetAttribute("TesterKit", false)`, so you are a brand-new pilot.

## Runs
The start in front of the red mech is now always on. `Beginner` = "click" only clicks from second 2 on. `Lasts` = how many seconds it writes `TEN` lines.

| Run | Device | Attributes | What I need |
| --- | --- | --- | --- |
| A | PC | Beginner "click" | pictures at about 1 s, 5 s and right when it explodes, all `TEN FIRST` lines |
| B | the same | the same, twice more | only the `TEN FIRST` lines |
| C | smallest iPhone, sideways | Lasts 3 | TEN starts one after the other. Of each only the last `TEN` line. A picture of the first, and of every one where the target isn't near 0.50 across |

Answer:
1. A and B: after how many seconds is the red mech destroyed? Does it look like an explosion that the player caused?
2. A: what does the heading say from the first frame on? It should never say WALK TO THE MARKER. Do SHOP and INVITE come back after the explosion?
3. C: in how many of ten starts does the camera look at the red mech?
4. Red errors, and what you could not check.

## Report
Commit the pictures (`tmp-first-ten/pictures-2/`) and lines (`tmp-first-ten/lines-2.txt`) on a new branch `tmp/first-10-pictures-2` and push only that. Then device view back to default,
close your own window without saving anywhere shared, delete the worktree and the files you made this time, and delete `batch-test.rbxl` with its folder
`old-2027-01-01`, which you made for this job and nobody else needs. Delete nothing else.
