# Filming test (about 20 minutes, local copy only)

Goal: find out how to record clean 1920 x 1080, 60 frames a second footage from Studio on this PC. This is a test, not final footage.

Hard limits: a local copy only, in your own second Studio window. Never save to, publish or change the shared place. Close only windows you opened. Other sessions use Studio at the same time, so don't stop their processes or change Studio-wide settings; put anything you change back. Install nothing without saying so first: report what is missing instead.

1. Look only: monitor sizes and scaling, GPU, is OBS installed (path, version), is ffmpeg installed (version, does `-encoders` list h264_nvenc or another hardware encoder, does `-filters` list ddagrab and gfxcapture).
2. Local place: follow `/mnt/project-files/clan-test/README.md`, "Where to run it" (its text is copied below in the message), with current dev. Add `Film.client.luau` as a LocalScript named Film in StarterPlayer.StarterPlayerScripts.
3. In Edit set on Workspace: `MechTest = 0`, `BotTest = 5`. Start a playtest with one player. Wait for `FILM ready` and for the mechs.
4. Record while you set `workspace:SetAttribute("FilmShot", name)` on the CLIENT, one after another: `orbit`, `low`, `chase`, `wide`, `hud`. Use ffmpeg with ddagrab (or gfxcapture on the window), 60 frames a second, no mouse pointer, near lossless quality; if OBS is already installed, also record `chase` with it, with the window's sound.
5. Stop the playtest. Without the two attributes, start again, wait until the pilot is plugged in at the dock, and record `orbit` and `low` there.
6. Measure, for each clip: size in pixels of the game view alone, frames that repeat (`-vf mpdecimate`, count kept frames), and the `FILM done` line (frames, slowest frame).
7. Look at a still from every clip: is any text, name sign, cursor, Studio toolbar or selection box in the picture? Is the mech in the middle? Does it fill the frame well? Is the edge jagged?
8. Report as a short list: what works, what is missing, the largest clean picture size without upscaling, real frames a second, whether sound can be recorded. Put clips (each under 25 MB) and stills on your own branch `tmp/trailer-test` in `trailer-test/`, never on dev, and give the branch name.
9. End: save_place (the local file), close_place, only your window.
## Where to run it: a local copy, not the shared place

The coordinator decided this on 2026-12-22. It replaces "the open place" above: open the local file and run all three tests there. How, as reported by the PC session of "Remake part models with Opus 5.6", which did it that night with one player:

1. In a new temporary folder on the PC, take current dev without touching the checked out branch: `git fetch origin dev`, then `git archive origin/dev` with `src`, `default.project.json` and `rokit.toml`.
2. There: `~/.rokit/bin/rojo.exe build -o code.rbxl`.
3. Base map: `C:\Users\justi\AppData\Local\Temp\claude\s\362261830067\scratchpad\dock-test3.rbxl` (another session's file, 21 Dec 15:51, older than shared version 161). Copy it, never edit it. It is in a temp folder, so it may be gone. The other copy, `...\s\990102229268\scratchpad\guns-test2.rbxl`, has a test mech and `Workspace.MechTest = 2` in it.
4. `lune run place.luau <copy of the map> code.rbxl clan-test-place.rbxl`. This script was tried in the cloud with a made-up map, not with the real one.
5. Start a second Studio window from PowerShell, then use the MCP tool `open_place` with `file_path` in that window. Don't use File > Download a Copy: it may bring up a prompt.
6. At the end: `save_place` (this saves the local file), then `close_place`. Without the save it hung for 60 seconds. Close only this window.

`execute_luau` worked there in Edit, Server and Client with one player. Data stores don't work in a local file. The clan test doesn't need them. If a refusal stops the run, tell the coordinator and don't move to the shared place.
