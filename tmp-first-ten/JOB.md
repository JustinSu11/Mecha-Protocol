# Are the arrows on the ground there when the loading screen goes? About 10 minutes

Round 7 and 8: in the first start after opening Studio the arrows on the ground came about 3 seconds after the loading screen had gone. Your guess fits: the log shows their pictures were
only asked for 57 ms before the game had loaded. Now `src/first/Join.client.luau` asks for the six Mark pictures before everything else, and in a new player's first fight the loading
screen waits for them, up to 3 seconds after the game has loaded. Your two ids are in. Nothing gets uploaded.

## Rules
- Never open the shared Mecha Protocol place or any published place. Only your own local .rbxl. Don't save to the shared place, publish or merge.
- Leave every Studio window you did not open alone. Before EVERY Studio MCP write, play, save or close, set_active_studio to your own window and check that its name is your
  local file. If another window disconnects when you open yours, stop and report.
- No desktop computer use. Only the Studio MCP. Never press MAKE ME A NEW PLAYER, never buy anything.
- Before opening Studio: 20 GB free on C, and at most one other Studio window in Play.
- Code: change nothing.

## 1. Build and play
Worktree from `origin/tmp/first-10-mark`. Build as last time, with `batch-test.rbxl` from `D:\projects\mp-test-place\batch-0101\old-2027-01-01\`, into `first-ten-9.rbxl`, `TesterKit` = false.

It only ever happened in the first start of a Studio window, so each start here needs a NEW window: open your file, play once at 1920x1080, close your own window, and again. Three times.
In each start, from a client script or the console, without firing:
1. Write down the seconds from the start of Play to: the game has loaded, the screens `JoinGlass` and its words are gone.
2. At the moment the loading screen starts to fade, and again 0.5 seconds later: `ContentProvider:GetAssetFetchStatus` of the six Mark ids in `FxImages`, and `IsLoaded` of the four
   ImageLabels in the two `TargetMark` BillboardGuis under `workspace.Terrain`.
3. Two pictures as early as you can after the screen is gone. Are the arrows on the ground in them?
Pass: the arrows are in the first picture in all three starts. Also pass or fail: no red errors, and the loading screen doesn't stay more than about 3 seconds longer than in round 8.

If it fails, write down the times and the log lines of the six ids, and go on.

## 2. Report
The three starts in a table, red errors, what you could not test. Push to a new branch `tmp/first-10-pictures-9`: the first picture of each start (`tmp-first-ten/pictures-9/`, no account
name in them) and `lines-9.txt`. Then close your own window without saving anywhere shared, delete the worktree and the files you made this time. Leave `batch-test.rbxl`.
