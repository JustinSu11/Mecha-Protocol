# Studio job: the cloaking part and the melee mechs

Rules: work only in local copies. Never open, change, save or publish the shared place. Upload nothing. Don't change the game's code or a branch that is checked out. **Before you open a window: drive C needs at least 20 GB free, the memory at least 14 GB free, and at most one other Studio window may be open. Otherwise wait and say so.** One window at a time, and close only the one you opened. Run `lune` one file at a time, never in parallel, and don't run the game's tests: they passed in the cloud. Pictures show only the Studio window.

Push after each step, so nothing gets lost: a new branch `tmp/melee-studio-result`, folder `tmp/melee-studio/result`, from a separate clone or worktree. No pull request.

## Prepare
1. New temporary folder. In the repo's clone `git fetch origin tmp/melee-studio tmp/melee-studio-fast`, then `git archive origin/tmp/melee-studio | tar -x -C <folder>/normal`, and the same for `-fast` into `fast`. Copy `normal/tmp/melee-studio` over the one in `fast`. Write down both commits.
2. `~/.rokit/bin/rojo.exe build -o ../normal.rbxl` in `normal`, `-o ../fast.rbxl` in `fast`.
3. Map: a copy of the newest local map you find that has `Workspace.SoloYard` with `SpawnPoints` and `ReplicatedStorage.PartModels` with `JunkFist` in it, whose parts are named with `Upper`, `Fore` and `Hand` (the arms of 2026-12-23). Copy it, never edit it. Say which one, and if none has those arms.
4. In `<folder>/normal`:
   - `lune run tmp/melee-studio/place.luau ../map.rbxl ../normal.rbxl ../look.rbxl look`
   - the same with `../duels-normal.rbxl duels` and with `../play.rbxl play`
   - `lune run tmp/melee-studio/place.luau ../map.rbxl ../fast.rbxl ../duels-fast.rbxl duels`

## 1. The look (most important)
1. Unpack `normal/tmp/cloaks-upload/MechaCloaksLocal.rbxmx.gz` into Roblox's Plugins folder (`%LOCALAPPDATA%\Roblox\Plugins`) as `MechaCloaksLocal.rbxmx`. It never uploads anything and only works in the places of this job. If the old `MechaCloaks1.rbxmx` lies in that folder, take it out. Open `look.rbxl` with the Studio MCP's `open_place`, and in edit mode set the Workspace attribute `BuildCloaks1 = true`. It builds the 18 models from the uploaded IDs into `PartModels`. Expect `Built 18, failed 0`. **Then take the plugin out of the folder right away:** plugins there load in every window. Save the place to its file, and in `normal` run `lune run tmp/melee-studio/models.luau ../look.rbxl ../play.rbxl ../duels-normal.rbxl ../duels-fast.rbxl`. It says 18 for each. If that doesn't work, go on without it and say so: then only the part looks plain there.
2. Play with one player, by day as the game has it. Twelve mechs stand in a row on a floor 4,000 studs up, and after them a huge one with 361 parts and a lopsided one. Wait for `MELEE RESULT row stands`, then 10 seconds.
3. Pictures at the full size of the window. Set Workspace attributes on the client: `MeleeShot = "Junk"` puts the camera in front of that part. Take one for each grade (`Junk`, `Salvage`, `Street`, `Riot`, `Military`, `Siege`, `Warlord`, `Colossus`, `Cataclysm`, `Extinction`, `God`, `Forbidden`): `look-<grade>.jpg`. For the last six take a second one 3 seconds later. Then `MeleeShot = "row"`: `look-row.jpg`. Then `Huge` and `Lopsided`: each before `MeleeCloak = true` on the server, 0.3 s after and 2 s after, and once it is off again. Nothing of them may stay behind.
   Do the effects show in daylight: the smoke of Warlord, the snow of Colossus, the green mist of Extinction, the black discs of God and Extinction, the thin light lines of Forbidden? Is anything out of place, too bright or missing?
   Compare them with the approved pictures in `docs/models/cloaks.jpg` and `docs/models/cloaks-game.jpg`, and say which look different.
4. Cloaking. Set `MeleeShot = 150` on the client (150 studs away), then `MeleeCloak = true` on the server: a picture right before, 0.3 s after and 2 s after. `MeleeCloak = false`, 1 second, a picture. Then the same with `MeleeShot = 450`.
   Expected: they fade in under a second. Within 200 studs a faint shimmer stays, further away nothing.
5. With `MeleeCloak = true` and `MeleeShot = 450`, set `MeleeList` on the client to `LookWarlord`, then to the other eleven (`LookJunk` and so on), `LookHuge` and `LookLopsided`. It prints everything that still shows near each one. Keep the lines.
6. Frame rate: look straight at the row (`MeleeShot = 450`) for 10 seconds, not cloaked, then for 10 seconds at the sky. Write down both. Only a rough number.

## 2. The duels
Open `duels-normal.rbxl`, Play with one player and read the output until `MELEE RESULT done` (up to 15 minutes). Keep every line that starts with MELEE and every red error, also of the game's own scripts. Close it. The same with `duels-fast.rbxl`. In between, take one picture of Buzzsaw and one of Gorilla while they fight: the arms of Gorilla should hang from its shoulders.

## 3. As a player
Open `play.rbxl` (Buzzsaw and Gorilla have a cloaking part in it) and Play. Copy Buzzsaw from the archive with real clicks, and fight in a match against bots.
1. Press Q far away from the bots. Pictures: your own mech while cloaked, the dial of the ability, the energy arcs. Does the dial show how long it still lasts, and then the 10 seconds of waiting?
2. Drive up to a bot while cloaked. Does it keep quiet until you cut? Does the cloak end at the first cut?
   Then the question that matters most here: **can a player stay on an enemy with Buzzsaw?** Hold W, keep the camera on the bot and stay on it for 20 seconds. Count the seconds in which it cuts, and how often it slides past and has to turn back. Do it with a bot on legs and with one on wheels or tracks if there is one. Take a picture at the moment it slides past, and say why it happens: too fast, turns too slowly, slides along the enemy's side, or drives under it.
3. Once more cloaked, get hit by a bot, or end the match while cloaked if that is quicker. Does your mech show again?
   In between, uncloaked: aim so that one of your own parts with an animated model or a gun turns see-through in front of the crosshair, and look at it for 10 seconds. Nothing of it may pop back into view.
4. In the device emulator (an iPhone, sideways): one picture of the fight HUD with the ability button.

## End
Close your window, take the plugin out of the Plugins folder, delete your temporary folder except the output. Answer with the lines of the duels, the errors and what you saw. If something of the test itself breaks, fix it in your folder, say what you changed, and go on. Don't fix the game.
