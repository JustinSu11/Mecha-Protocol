# Record the quick crate openings (local copy only)

Goal: one recording of four crate openings from our own test place, so that Justin can judge the new opening.

Rules: own Studio window, own local file. Never open, change, save or publish the shared place. Upload nothing. Never touch, cover, close or record
another window, above all RoomNoita. Before opening: 20 GB free on C, 17 GB of memory free, at most ONE other Studio window open, and the PC quiet
(no mouse or keyboard input) for 3 minutes. If the PC is in use, wait with checks a few minutes apart and tell me. Stop at once and delete the take if
somebody uses the PC or anything but our window shows. No lune tests on the PC. No screenshots with other windows, people, IDs or tokens in them.

1. Make a git worktree of branch `tmp/quick-crates` (newest commit) in `D:\projects\mp-quick-crates`. In it: `rojo build default.project.json -o code.rbxl`,
   then `lune run tmp/quick-crates/place.luau D:\projects\mp-test-place\everything-reh-d.rbxl code.rbxl D:\projects\mp-test-place\quick-crates-1.rbxl`.
   Don't change `everything-reh-d.rbxl`. Send me what it prints.
2. Open `quick-crates-1.rbxl` in a second Studio window with the Studio MCP, press Play (F5, one player, highest graphics level for this window), and wait
   until the pilot stands in the hangar beside the mech and the Output says `QUICK ready`. If the game opens a first crate by itself, let it.
3. Without recording: on the server run `workspace:SetAttribute("QuickCrates", "all")`. Wait for `QUICK done`. Copy every line with QUICK and every red
   line into `tmp/quick-crates/out/log.txt`. If anything is red, push the log and stop there, but leave the window open and tell me.
4. Record the 3D view only, no toolbars, 1920x1080 if it fits, 60 pictures a second, with sound: `tmp/quick-crates/kit/record.ps1` (compile
   `FilmTools.cs` next to it first; ffmpeg is where the script says). Start it for 32 seconds, wait 2 seconds, then set the attribute to `""` and to
   `"all"` again. Save as `tmp/quick-crates/out/all.mp4` (h264, crf 18 or better, with the sound). **Commit and push at once** to branch
   `tmp/quick-crates-out`, and tell me: from then on the PC may be used again.
5. Leave our window open in Edit, minimized. I look at the recording and send small changes for one more take.

At the very end, only when I say so: close our window, delete `quick-crates-*.rbxl`, `code.rbxl`, the recordings and the worktree that this job made.
