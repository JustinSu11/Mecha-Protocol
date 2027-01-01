# TEST ONLY: four small looks on an upright phone, one window, about 15 minutes

This branch is dev (ad97bd5) with PRs 1549, 1554 and 1555 merged in. Nothing here gets merged.

## Rules (the same as last time)
- Never open the shared Mecha Protocol place or any published place. Only your own local .rbxl. Don't save to the shared place, publish, upload, merge or fix code.
- Leave every Studio window you did not open alone. Before EVERY Studio MCP write, play, save or close, set_active_studio to your own window and check that its name is your
  local file. If another window disconnects when you open yours, stop and report.
- No desktop computer use. Only the Studio MCP. Never press MAKE ME A NEW PLAYER, never buy anything, no Robux prompt confirmed.
- Before opening Studio: 20 GB free on C, and at most one other Studio window in Play. Pick the emulator device BEFORE Play.

## Build
As last time, from `origin/tmp/first-10-round4`, with `batch-test.rbxl` from `D:\projects\mp-test-place\batch-0101\old-2027-01-01\`, into `first-ten-4.rbxl`.
Device: a custom phone of 360x640, upright, touch.

## Looks
Measure with AbsolutePosition and AbsoluteSize, and take one picture for each look. A small logger in the running copy is fine, never in the code.

**A. New pilot, `TesterKit` = false on the Workspace (PRs 1554, 1555), 2 starts**
1. Log every frame from the join until the red mech explodes whether the FIGHT button is visible. Expected: never, not for one frame. SKIP may show.
2. In the mech, before the explosion: LEAVE is a square of about 44 px with its icon and no text, at the top left. It overlaps neither the crosshair with its arcs nor the percent
   ("100%") beside it. Give the box of LEAVE and of the percent.
3. Hold FIRE until the red mech explodes. When the prompt says to tap Leave, LEAVE has its name again and is readable. Say if it covers the prompt or anything else.
4. Tap LEAVE: the pilot gets out.

**B. Normal player, `TesterKit` as it is in the file (PR 1555), 1 start**
1. Upright: in the mech in the yard LEAVE is the square, and tapping it gets the pilot out.
2. Same start or a new one at 640x360: LEAVE has its name, as before.

**C. Locked mech slot with a controller (PR 1549)**, normal player, 360x640, simulated controller (say how you simulated it)
1. Menu, Parts, Mechs, press A on a LOCKED card. Extras has to open on Small items with MECH SLOT selected. One second after the press the whole card with its price is on the
   screen: its bottom edge is at or above the bottom edge of the list around it, and its top edge isn't above the list's top. Twice at 360x640, once at 640x360.
   Give CanvasPosition and the position and size of the card and of the list, one second after the press.

**D. Back from a crate's page (PR 1549)**, 360x640, simulated controller
1. Shop, Crates, move to a crate that isn't the first (Warden, then Rustbox). Note the list's CanvasPosition, press A, scroll the odds down with the right stick, press B.
   Expected: the same crate is selected and CanvasPosition is what it was. With both crates.
2. Once with a mouse: BACK keeps the place too.

If a look fails, do it once more, write down the numbers and go on with the next one. Don't look for the cause in the code.

## Report
For each look pass or fail with the numbers, red errors, and what you could not test. Push pictures and lines (`tmp-first-ten/pictures-4/`, `lines-4.txt`) to a new branch
`tmp/first-10-pictures-4`, nothing else. Pictures must not show an account name.
Then device view back to default, close your own window without saving anywhere shared, delete the worktree and the files you made this time. Leave `batch-test.rbxl` where it is.
