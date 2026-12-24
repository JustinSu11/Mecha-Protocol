# Flying mechs: a test that runs by itself, pictures, and a short look

About 20 minutes, in Play, in your own window, on a local copy of an older saved place.

**Rules.**
- Before you open a Studio window: drive C has at least 20 GB free, and at most four other Studio windows are open. Otherwise wait 5 minutes and check again, at most six times. Then report back without running it.
- One Studio window of your own. Close it at the end. Don't touch other windows.
- Never the shared place. Never publish. Never save over the original place: you only work on the new copy from step 3.
- No screen recording, no uploads, no FPS measuring.
- If a script of the test fails, fix that line in your copy, say what you changed, and go on. Don't change the game's code: report what you find.

1. In a new temp folder: `git fetch origin tmp/flying-playtest`, then `git archive origin/tmp/flying-playtest src default.project.json rokit.toml tmp-flying | tar -x`. Build the code: `~/.rokit/bin/rojo.exe build -o code.rbxl`.
2. Pick any saved place of the game that is on the PC and copy it next to `code.rbxl` as `base.rbxl`. For example `C:\Users\justi\AppData\Local\Temp\claude\s\362261830067\scratchpad\dock-test3.rbxl`, or `...\s\990102229268\scratchpad\guns-test2.rbxl`. Copy, never edit. Say which one you took.
3. In `tmp-flying/`: `~/.rokit/bin/lune.exe run replay.luau ../base.rbxl ../code.rbxl ../flying-play.rbxl`. It puts in the new code and the test, switches the game's own scripts off and keeps the map. It prints three `swapped` lines and `wrote`.
4. Open `flying-play.rbxl` in a new Studio window (start Studio, then `open_place` with its full path). Check with `list_roblox_studios` that you talk to that window before every step. Highest graphics quality. Start Play.
5. The test runs by itself, about 10 to 12 minutes, and prints lines that start with `FLYTEST`, up to `FLYTEST RESULT done`. It builds its own flat ground far from the map.
   - First the server: ten mechs fly the same course, then a wall, a ramp, a block, a ceiling, lost rotors, and a 90-second fight of four flying and four walking bots. The player's view shows little of this.
   - Then, from the line `FLYTEST pilot run starts`, the player's side flies five mechs with virtual keys (Space, W, A, D, the mouse, Left Shift), about 5 minutes. **Keep your hands and tools off that window.**
   - While it flies, take a `screen_capture` for each `FLYTEST pilot: --- <mech>`: two or three while it is in the air. Look: does the camera stay steady behind the mech, do the blades spin on `twoRotor`, `mixed` and `legsRotors`, does the body lean or bank when it flies forward and turns, is anything jumping or shaking?
   - If it says `no virtual input` or `Space did not take it off`, the keys don't reach the game. Then do step 7 for the same five mechs, with the connector's keyboard tool if it has one, and say so.
6. After `RESULT`, pictures with `screen_capture`, 1600 wide. On the server: `workspace:SetAttribute("FlyView", "twoRotor quarter near")`, wait 5 seconds, take the picture. The mechs are `smallThruster`, `bigThruster`, `twoRotor`, `fourRotor`, `smallPlane`, `bigPlane`, `mixed`, `lopsided`, `legsRotors`, `tooHeavy`. All ten as `quarter near`; `twoRotor`, `fourRotor`, `bigPlane`, `mixed` also as `side near`; `twoRotor` and `bigPlane` also as `quarter far`. All but `tooHeavy` hover about 60 studs up: does each look right, is any tilted, do the rotor blades turn (compare two pictures), are the wings the right way round on both sides?
7. By hand, only if time is left (or for step 5). On the server: `workspace:SetAttribute("FlyView", nil)`, then `workspace:SetAttribute("FlyTake", "smallPlane")`. That makes you its pilot. Hold Space to rise, let go to hold, W to fly, the view steers it up and down, Left Shift to sink. `workspace:SetAttribute("FlyTake", nil)` takes it away.
8. Touch, only if you can switch on Studio's device emulator for a phone: `FlyTake` = `legsRotors`, take a picture (the Sink button is there on the ground, because its legs crouch). Then `twoRotor`: no Sink button while it floats. Hold Space (Jump) until it is up: the Sink button appears. Take a picture of each. If you can't, say so.
9. Stop Play, `save_place` (the local copy, so closing doesn't hang), `close_place`. Close only your window.
10. Put the pictures and `flytest.log` (every `FLYTEST` line, in order, then every red error) into `tmp-flying/results/`, commit only that folder on top of `origin/tmp/flying-playtest` and push it to `tmp/flying-playtest`.

Report: all `FLYTEST` lines, every red error, the place you used, what you saw in the pictures, and what you skipped or changed.

**Read the FAIL lines with this in mind.** `smallPlane`, `bigPlane` and `mixed: a player can build it` fail because of a real bug: with a wing on each side a mech is wider than the 120-stud limit. The test flies them anyway.
