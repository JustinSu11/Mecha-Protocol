# TEST ONLY: a new player's first 10 seconds, today's start against a trial start

Justin sent a video that says: simulate a new player who joins for the first time, check whether they get the goal within 10 seconds, without reading.
This films both starts. About 20 minutes. Nothing here measures the frame rate.

## Rules
- Never open the shared Mecha Protocol place or any published place. Only your own local .rbxl. Don't save to the shared place, publish, upload, merge or fix code.
- Leave every Studio window you did not open alone. Before EVERY Studio MCP write, play, save or close, set_active_studio to your own window and check that its name is your
  local file. If another window disconnects when you open yours, stop and report.
- No desktop computer use (not Justin's mouse or keyboard). Only the Studio MCP. Never press MAKE ME A NEW PLAYER, never buy anything.
- Before opening Studio: 20 GB free on C, and at most one other Studio window in Play. Pick the emulator device BEFORE Play.

## Build (don't touch Justin's checkout)
1. `git fetch origin tmp/first-10-seconds`, then a temporary detached worktree of it. It is the newest dev plus the trial start and a test script.
2. In the worktree: `rojo build default.project.json -o code.rbxl`, then
   `lune run tmp-first-ten/place.luau D:\projects\mp-test-place\batch-0101\batch-test.rbxl code.rbxl first-ten.rbxl`
   (the other thread handed that file to this job; the script replaces all code in the new file, so its older code doesn't matter). Delete `batch-test.rbxl`
   at the very end, because nobody else needs it. Delete nothing else in that folder's parent.
3. Open `first-ten.rbxl` in its own Studio window (MCP open_place with file_path). In Edit: `workspace:SetAttribute("TesterKit", false)`, so you are a brand-new pilot with
   the starter mech. Nothing is saved.

## How a run works
Set the attributes in Edit, press Play, and call `screen_capture` again and again from the first moment, as fast as it goes, until 12 seconds after the line
`TEN screen gone`. Write down the newest `TEN` line of each picture, that is its time. Then wait for `TEN done` (40 s) or stop earlier once `TEN FIRST target destroyed` came.
Keep every `TEN` line and every red error. The pictures have to show the whole game view with its buttons and texts, as a player sees it, at the largest size the tool gives.

`OldStart` = true is today's start. Without it you get the trial: the mech starts in the yard in front of the red mech. `Beginner` plays: `walk` holds W from second 2 until the
guns work and then clicks, `click` only clicks from second 2.

| Run | Device | OldStart | Beginner | Names of the pictures |
| --- | --- | --- | --- | --- |
| 1 | PC | true | nil | old-pc-<seconds>.jpg |
| 2 | PC | true | "walk" | oldwalk-pc-<seconds>.jpg |
| 3 | PC | nil | nil | new-pc-<seconds>.jpg |
| 4 | PC | nil | "click" | newclick-pc-<seconds>.jpg |
| 5 | smallest iPhone, sideways | true | nil | old-phone-<seconds>.jpg |
| 6 | the same | nil | nil | new-phone-<seconds>.jpg |
| 7 | the same iPhone, upright | nil | nil | new-upright-<seconds>.jpg (one at about 2 s) |
| 8 | PC | nil | nil | with workspace attribute `StartAway` = 230, then 450: away230-pc-2.jpg, away450-pc-2.jpg |

Needed of runs 1 to 6: one picture each at about 0 to 1 s, 2 to 3 s, 5 s and 10 s. If the tool is too slow for that, play the run again and take the missing second.

## Look at the trial start and tell me
1. Does the player ever see the hangar or a jump before they stand in the yard? How many seconds, and a picture of it.
2. Is the red mech right in front of them, in the middle, in sight, on the ground, and does it shoot? Does the camera look at it from the first moment?
3. Does a click hit it without moving the mouse (run 4)? After how many seconds is it destroyed?
4. After that: does LEAVE bring them to their dock, and does the free Rustbox open there, as today?
5. In run 3, when the player's mech loses its last gun or both legs: is it repaired at once, as today?
6. Do SHOP and INVITE stay away until the red mech is destroyed, and come back then?

## Report
The `TEN FIRST` lines of runs 1 to 4 as a table, your answers, red errors, and what you could not check. Commit only the pictures (in `tmp-first-ten/pictures/`) and the `TEN` lines
(`tmp-first-ten/lines.txt`) on a new branch `tmp/first-10-pictures`, and push that branch, nothing else. Then device view back to default, save_place on your own file, close_place on
your own window only, and delete the worktree and the files you made.
