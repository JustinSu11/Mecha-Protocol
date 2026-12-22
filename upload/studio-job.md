# Dead Star hull and Slow Burn smoke: one Studio turn

One mesh gets uploaded, the glow of the light star thruster, to Justin's own account. Nothing gets published. Never restore a version. Never open "Download a Copy".
Branch with the scripts: `tmp/showpiece-colors-upload`. Plugin: `upload/MechaDeadStar3.rbxmx` (reuses the other 11 mesh IDs and uploads `ForbiddenThruster2.Glow.Scene`; copy its `MESH` line into the report).

## 1. Local copy test (arena, its normal daylight)
1. Build a local copy with this branch's scripts, the arena and the part models of the shared place. Run the plugin there to rebuild `ForbiddenThruster2` and `ForbiddenThruster2Full`, and put them in place of the old two.
2. Hull: put the thruster on a mech in the arena. Take pictures of the side, the back and the sunny side, close and from the player's camera, for the full and the light model. Target: `target-thruster.jpg`, a brown-black hull. Measure the average color of a shaded and a sunlit patch of the hull. It passes when red is higher than blue in both.
3. If blue is still as high as red, change only the Color or Material of the hull meshes (Primary, Secondary, Hardware) until it passes, and write down the exact values.
4. Light star: `ForbiddenThruster2` next to `ForbiddenThruster2Full`. Its star has dark red pools now, see `target-light-star.jpg` (full left, light right). Seen from the player's camera the two should look about equally dark. If not, report and don't swap.
5. Smoke: put four `ForbiddenWheel2` on a mech in the arena. Take pictures from the player's camera and close by, standing and driving, against the ground and against the sky. Target: `target-smoke.jpg`, soft pale puffs above the wheels that you notice from the player's camera and that never hide the wheel. If it is too weak or too strong, change `clear`, `rate` and `size` of `Smoke` in `src/shared/VolcanoWheel.luau` and write down the values that match.
6. FPS with 32 mechs, each with four of these wheels, and again with the smoke turned off.

Stop here if the hull the light star or the smoke doesn't match, and report.

## 2. Shared place, only when both match
1. Save a version as the backup and note its number.
2. Swap the two `ForbiddenThruster2` models for the tested ones. Change nothing else. Scripts come in by Danny's agent's sync.
3. Save, note the version number, reopen the place and check that both models are there with the new values. Look at the ram plate's gears too: version 257 was not seen in a fresh load yet.

## 3. Film all five in the arena, in the local copy
Ram plate (the new gears, front and close), mirror shield (closed, then breaking), hover pad, volcano wheel (with smoke, standing and driving), star thruster (side and back). 8 to 12 seconds each, 1080p or more, no interface, the same daylight.

Put pictures, videos and `report.md` (measured colors, final values, FPS, version numbers) into `upload/results-5/`.
