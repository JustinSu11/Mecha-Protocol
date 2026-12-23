# Job 8: the moving film (local copy only)

The stills became a real film: `src/client/CrateDrop.luau` (shots), `FilmStage.luau` (place), `FilmKit.luau`, `FilmMechs.luau`, and `src/server/FilmYard.luau`, on branch `feat/crate-films`.

1. Build a NEW local copy as in job 3 (`film-job8.rbxl`) with the code of `feat/crate-films`, on the same base map as your last one. Add from this folder: `FilmTest.client.luau` as LocalScript `FilmTest` next to the client scripts, `HeroBuilds.luau` and `HeroMechs.server.luau` in `ServerScriptService.Server`. No `ForgeStills`, no `MechTest` attribute: this time you start as a normal player with your mech in the dock. Leave `StreamingEnabled` as the map has it. The test pictures stay in `content\crate-film`.
2. Press Play with one player. Wait for `FILM loaded`, the docked mech, `Hero1` to `Hero3` in `workspace.Mechs`, and then 25 seconds more (the film gets its place ready in the background after 10).
3. On the CLIENT: `workspace:SetAttribute("FilmHeroes", true)`, then `workspace:SetAttribute("FilmPlay", "ForbiddenRailgun")`. It plays about 12 seconds and prints `FILM` lines. If it fails, fix small slips yourself (say what you changed) until it runs through.
4. Record it as video with the recorder from the trailer kit (a copy is in `crate-film/in/kit/`, `FilmTools.cs` has to be compiled to `FilmTools.dll` first; an earlier session on this PC used it, nothing to install): 1920 x 1080, 60 frames, with the game's sound. Start recording about 2 seconds before you set `FilmPlay`. The game window must be the only thing in the picture. Compress the result to an `.mp4` (H.264, about 12 Mbit/s, AAC sound), so it stays under 40 MB.
5. Push it as `crate-film/out/film8/forbidden.mp4` to your branch, and send me the `FILM` lines and every new error or warning. Tell me what looks wrong or unfinished to you, shot by shot, and whether the hangar looks normal afterwards.
6. Then the same for a low one: `FilmCrate` = "Rustbox", `FilmPlay` = "JunkCannon" (`junk.mp4`), and a middle one: `FilmCrate` = "Warden", `FilmPlay` = "SiegeCannon" (`siege.mp4`). Push the first video at once, don't wait for these.

Close your own older film windows first if the PC is short on memory. Never touch a window that isn't yours. Nothing goes into the shared place.
