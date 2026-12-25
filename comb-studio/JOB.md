# Upload two effect pictures, then look at the shields that shatter (30 minutes at most)

Part 1 puts two small white pictures (a hexagon and a shard of one, no text or logos) on Roblox. Part 2 takes stills of the effect in a local copy. The judging happens elsewhere. Change no game code: report.

Justin approved both on 2026-12-25 at 08:08 UTC: he picked "Yes, on hits too" on the card "Put this honeycomb shield into the game?", whose text says "A yes also lets me upload its two new pictures, a hexagon and a shard, to Roblox".

## Hard limits

- Never open, save, publish or restore the shared place. Work in your own Studio window with a local copy.
- Upload only `effects/Hexagon.png` and `effects/HexShard.png`, once each, to Justin's own account (Conbano01, user 238398814). The 17 other pictures in that folder are uploaded already: never again. Nothing else, no money, no sharing or permission settings.
- Stills of the Studio game view only, with the MCP tool `screen_capture`. No recording of the screen.
- At most one other Studio window is open beside yours. Before you open yours: 14 GB of memory free. Stop Play below 5 GB free. Close only the window you opened, stop only processes you started (by their id), change no Studio-wide setting.
- No lune tests on this PC. If anything refuses a step, stop there and report. Look for no way around it.

## Part 1: prepare and upload

1. New temporary folder, without touching the checked out branch of `D:\projects\Mecha-Protocol`: `git fetch origin tmp/comb-studio`, then `git worktree add` for it.
2. Map: copy the newest local map that the alpha test uses, `everything-test.rbxl` or `everything-map.rbxl` in the folder of the `tmp/everything-round` job, or `D:\projects\mp-weak-swap-2\base.rbxl`. Only copy it, never edit it. Say which one.
3. Open your Studio window with that copy (Edit, no Play).
4. If `comb-studio/ids.txt` has an id for a picture already, skip that one. Otherwise, the way that worked last time without a prompt: a small web server on 127.0.0.1 that serves a folder with only these two files, and the `upload_image` tool of the Studio connector with each address. Names: `Mecha FX Hexagon` and `Mecha FX HexShard`.
5. Write each id into `comb-studio/ids.txt` at once (`Hexagon 123456789`), before the next upload. If an upload ends without an id, look in the inventory for its name before you try again. Then stop the web server.
6. In `src/shared/FxImages.luau`, add both lines between `Heart` and `Jet1`, first `HexShard`, then `Hexagon`, written like the others. Commit both files and push `tmp/comb-studio` now, before part 2.

## Part 2: the look

If the upload waits, do the look first: copy the two files into a new folder `content\textures\mecha-comb-test` of the Studio version that runs (look the path up), before you open the window. `place.luau` then says `from the Studio folder: Hexagon` and uses them from there, in this local copy only. This worked for the 17 other pictures. Delete that folder when you are done.

7. `rojo build default.project.json -o code.rbxl` (`~/.rokit/bin`), then `lune run comb-studio/place.luau <map copy> code.rbxl comb-test.rbxl`. Close the window from step 3 without saving, then open `comb-test.rbxl` in a window of your own. Start a playtest with one player.
8. Wait for `COMB stage ready` (server), `COMB ready`, `SHIELDS ready` and `COMBSPEED ready`. Then wait 30 seconds, so that the pictures load.
9. For each name: on the **client**, `workspace:SetAttribute("CombShow", name)`, wait for `COMB READY <name>`, and take the still **within 20 seconds** of it. The effect stands still meanwhile.
   `Hit 0.03`, `Hit 0.1`, `Hit 0.25`, `Break 0.1`, `Break 0.19`, `Break 0.24`, `Break 0.4`, `Break 0.7`, `Break 1.1`, `Big Hit 0.1`, `Big Break 0.15`, `Big Break 0.4`
   Look at the first two before you go on. If there are no hexagons at all, or white squares, write me what you see and the lines at once, and go on.
10. On the client `workspace:SetAttribute("CombPhone", true)`, then `Hit 0.1`, `Break 0.24` and `Break 0.4` again (set `CombShow` to `""` in between). Then `CombPhone` to `nil`.
10a. Player's own hits from far away: `Far`, wait for `COMB READY Far: hits 2,000 studs away, own: true`, and take four stills over 5 seconds. In the middle there should be small flashes and hits on the sand, a flying shell and a round mark on the ground to the right. Then `Far other`: the same shots from a bot (`own: false`), two stills. There only the thin lines of the shots may show, no hits, no shell, no mark.
11. `Bot1`: six stills while it fights. Every bot has a shield here, and it comes back 3 seconds after it broke. At least one still should show hexagons around a hit. If Bot1 stands around alone, take another one, `Bot2` to `Bot8`.
12. While it follows that bot, on the client: `workspace:SetAttribute("CombSpeed", 3)`. About 75 seconds, until `COMBSPEED done`. Another window may be in Play, so this is only a rough number.
13. `CombShow` to `""`. Collect every line that starts with `COMB`, `COMBSPEED` or `SHIELDS`, and **every error or warning that names Honeycombs, Honeycomb, Shields, Bursts, Hits, Shells, GradeEffects, AbilityEffects, Vfx or FxImages**, or a picture that doesn't load, with its stack.
14. Answer in one line each: Do both pictures load? Do the hexagons lie flat on the bubble, or do they stand edge-on or turn toward the camera? Do they join into a honeycomb without gaps or overlaps? Can you see the mech behind them? Are lines crooked or cut in half along a diagonal? Is anything left in front of the mech after it is over?
15. Close your window without saving. Put the stills (JPG, each under 1 MB, named after what they show) and the lines of steps 13 and 14 as `log.txt` into `comb-studio/result-1/`, push only `tmp/comb-studio`, and report in a few lines with the two ids. Never touch `dev`, `main` or `tmp/everything`.
