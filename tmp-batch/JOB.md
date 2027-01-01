# TEST ONLY: easier shop, safe SELL, inventory on small phones, doubled shields, flak sound

Do not fix code, push, merge, comment on GitHub, upload, save to the shared place or publish.

## Rules
- Never open the shared Mecha Protocol place or any published place by ID. Only your own local .rbxl.
- Leave every Studio window you did not open alone. Before EVERY Studio MCP write, play, save or close, set_active_studio to your own window and check its name is your local file. If another window disconnects when you open yours, stop and report.
- No desktop computer use (no taking Justin's mouse or keyboard). Use the Studio MCP and UserInputService:CreateVirtualInput.
- Never spend real Robux. Only finish a purchase window that clearly says it is a test and you will not be charged.
- Do not call game:SetPlaceId or SetUniverseId.
- Before opening Studio: 20 GB free on C, enough free memory, at most one window of your own. Run lune one at a time.
- Pick the emulator device BEFORE Play, never during.
- Set the Studio device view back to default at the end, before closing.

## Build (do not touch Justin's checkout)
1. `git fetch origin tmp/batch-shop-shields`, then a temporary detached worktree of it (newest dev + PRs 1549, 1544, 1547 already merged; 1548 and 1550 are in dev). It passed type check, format, lint of the changed files, build and every test in the cloud.
2. `rojo build default.project.json -o code.rbxl` in the worktree.
3. `lune run tmp-batch/place.luau <COPY of D:\projects\mp-test-place\everything-q\everything-q-map.rbxl> code.rbxl batch-test.rbxl` (a newer full local map there is fine). Never edit the original.
4. Open batch-test.rbxl in a second Studio window with the MCP open_place file_path.

## How the game behaves in Studio
- Workspace TesterKit gives every part and never saves. TesterKit=false = a temporary brand-new pilot (use it for buying).
- Workspace MechTest=0 + BotTest=3 = your selected mech in the yard against 3 bots that fight back (Server/MechTest.luau).
- Workspace PrintTracking=true prints the tracking lines.
- You may add temporary server Scripts or temporary edits in YOUR LOCAL COPY to set up states (PlayerData.earn for Scrap, a build, health reads).

## Odd cases: test every one, mark PASS / FAIL / UNTESTED (why)
Devices: PC, phone upright (360x640, 320x568), phone sideways (640x360), a simulated controller.

### A) PR 1549, shop (test all six, then the extras)
1. Shop > Crates > Rustbox: BUY shows without scrolling. Buy three for Robux: "You bought 3 crates." and OPEN shows. If a local file refuses the crate purchase, report exactly what showed, then grant through PlayerData.addPurchase with Products.list[id] and say so.
2. With 100 Scrap: press the grey BUY of a part, of the deal of the day, of a Black Market deal. Each says how much is missing.
3. Parts: scroll far down, open a part, BACK: the list is where it was (also with controller B).
4. Close Roblox's purchase window without buying: no error shows.
5. Controller: a crate's page starts on BUY or OPEN; the right stick scrolls to the last odds.
6. PrintTracking on: each of 1 to 5 prints one line.
Extras: Scrap exactly price-1 / exactly price / 0. Double-press BUY buys once. BUY and OPEN stay in sight on all four screen sizes, nothing overlapping or cut; grade odds first, then bundles, then the chance of every part (all reachable). Builder's missing-parts list: "EACH" when more than one is missing, buys one, crate button opens that crate's page. Thanks after a purchase says where the thing is and does not cover other text. LOADING PRICE never stays forever. A buy during a fight is refused.

### B) PR 1548, SELL (in dev)
- Buy one grade 5 part: no SELL button, in the shop and in the inventory.
- Buy a second: press SELL once = nothing sold; after 5 s the words go back; two presses sell exactly one. A fast double click counts as one press. Same with controller A.
- Press SELL once, pick another part (or BACK): one press there must not sell.
- Fuse page: ADD ALL EXTRA COPIES leaves one of each; a last copy only goes in when added by hand and says "next is your last one".

### C) PR 1544, inventory on short phones
At 360x640, 320x568, 640x360: INVENTORY, tap "Chorus of Suns" and a part with BOTH FUSE and SELL. Every line shows without scrolling. MEASURE IN THE RUNNING GAME (execute_luau on the client): the panel's ScrollingFrame AbsoluteCanvasSize.Y vs AbsoluteWindowSize.Y, each TextLabel's TextFits and TextBounds vs AbsoluteSize, and report the numbers. Then press INFO and LESS once with the simulated controller.
Extras: longest-text part with only FUSE, only SELL, neither; "PRESS AGAIN" fits the narrow SELL button; turn the phone with the screen open; 360x800, PC and TV view look unchanged. Also measure every part at 360x640 by script if you can and give the count that overflows.

### D) PR 1547, every shield doubled
- Same comparison as the last batch: Gorilla (ReadyBuilds "ready-gorilla" shape) with every part Calamity, standing still against 3 bots, time until destroyed: WITHOUT shields vs WITH 5 Calamity shields. At least 8 runs each, alternating A B B A. Give mean, median, min, max, how much shield was used up, and which bot builds showed up (pin them in your copy if they vary). Last time, old shields: 26.3 s without, 28.2 s with (3 runs each).
- 5 Calamity shields read 1860 in the garage, on the HUD and in the damage code; breaking one shield part lowers it; refills after 10 s without damage.
- Starter mech with one Junk shield (600) vs without, against one bot, 3 runs each: does the fight drag?
- A bot that carries a shield shows the stronger number too.

### E) PR 1550, new flak gun sound (in dev)
- All six recordings load (IsLoaded, TimeLength > 0). A shot plays 3, a burst 3.
- Flak only fires from the ground and only bursts next to a mech that is off the ground (Shared/Airborne.is). Set up at least 8 flak guns firing at a target held in the air. Count the most sounds playing at once (cap: 8 shots + 12 bursts, 3 recordings each).
- Loudness: on the client, play each alone several times at the same spot near the camera and sample PlaybackLoudness (sum the recordings). First check whether PlaybackLoudness follows Volume (same asset at 1 and 0.1); if not, multiply by Volume. Compare new Flak with old Flak-i (rbxassetid 87990235164654, volume 0.71), new FlakBurst with old FlakBurst-c (117452745882426, 0.43), and with Cannon and MachineGun. Give peak and first-0.3 s average in dB against the old flak.
- Skipping a crate opening: no game sound still Playing half a second later.
- FPS, LAST, only your window in Play: 30 s each of (a) same scene not firing, (b) 8+ flak firing as shipped, (c) the same with only one recording per shot and burst (temporary edit of Shared/SoundStacks in your copy). Do b and c twice, alternating. Also memory if easy. If FPS sits at the cap in all, say so and try 16+ guns. Say which other Studio windows were open.

## If something breaks
Rebuild with half of the batch (dev + one or two PR heads) until you know which change did it, and give exact steps.

## Report (short)
For 1549, 1548, 1544, 1547, 1550: PASS, FAIL (steps to see it) or UNTESTED (why), with the numbers. Bot fights and FPS as small tables. List what you could not check. Then save_place on your own file, close_place on your own window only, and delete the temporary worktree and files you made.
