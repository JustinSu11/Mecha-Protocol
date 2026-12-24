# Job 20: which way loads our own 3D meshes, and one check of the walking mech (local copy only)

Justin liked the idea of the film, not the animation: parts of the mech stood still, and the breaking moon was a flat picture. The moon is now a real 3D model in 46 pieces. This job finds out how Roblox shows it best. Speed matters, please push each part as soon as it is there.

**A. Meshes (10 minutes)**

1. Copy everything in `crate-film/in/moon/` (`.mesh` and `.png`) and all of `crate-film/in/pictures` into `content\crate-film` of the Studio install, flat, next to the pictures that are there already.
2. In the local copy (current `feat/crate-films`), add `crate-film/in/MoonBreak.luau` as a ModuleScript and `crate-film/in/Probe.client.luau` as a LocalScript, both in the Client folder of StarterPlayerScripts. Press Play and wait for `PROBE ready`.
3. Set the client attribute `ProbeShow` on workspace to `rows`, `whole`, `gaps`, `burst` and `fire` one after the other. Wait two seconds each time and save a screenshot as `crate-film/out/probe/<name>.png`. Then `film`: record it as `probe/film.mp4`.
4. Push, with every line that starts with `PROBE` and every error about meshes or pictures in `crate-film/out/probe/log.txt`.

What I need to know from `rows`: which of the six objects in the upper row and the five in the lower row show at all, which is the brightest rock, and whether the ball's white cap is at the top (then its blue cap is at the bottom).

**B. The walking mech (10 minutes)**

Branch `fix/cubes-ride-body` (PR 1167) hangs the shared blocks of plain cubes on the part that bounces with every step, as slopes and guns already do. The newest commit of `feat/crate-films` has the same fix.

1. In a playtest of the local copy, spawn a mech made of cubes and slopes on legs, and one on wheels. Walk, turn, jump and stop for about 20 seconds each and record it from the side as `crate-film/out/probe/walk.mp4`.
2. Check: cubes and slopes move together with no gaps, the mech doesn't scrape or get slower (print its speed against the branch without the fix), shots still hit and break the right cube, and a repair puts cubes back.
3. Push with a short list of what you saw. Leave the pull request as it is.
