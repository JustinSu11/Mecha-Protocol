# Studio job 1: what I saw, 2026-12-22

Tested in a local copy with this branch's `src`, by day, in Play. The shared place wasn't saved or changed.

Upload: 72 of 72 meshes, IDs in `tmp/mesh-ids/remake1.txt`. Build: 12 models, no KEPT, no FAILED.

| Part | Matches the table | Doesn't match, or not clear |
| --- | --- | --- |
| Water Heater (JunkThruster) | Fire out of the back, blue near the nozzle and orange further out. The boost flame is big, lights the wall next to it and goes out again | The steam is switched on, but I couldn't make it out in the videos |
| Turbo Fan (StreetHoverPad) | The wheel spins, stays round, 0 degrees of tilt, its middle moves 0.01 studs. Air goes down | **The soft ray at the snout can't be seen by day**, even from 24 studs. It is there and switched on, so it is too weak |
| Longbow (MilitaryCannon) | Barrel and strings slide 0.50 studs and back, nothing else moves. The strings look attached at the tips of the bows. 3 of 3 guns fired, and the shots start within 0.5 studs of the barrel's end | Nothing |
| Skullcracker (WarlordRamPlate) | Nothing moves. The heat swells and sinks (light 1.9 to 3.2) | The gold looks like mustard, not like metal |
| Solar Flare (CataclysmEmp) | The sun shows clouds. Tiles circle outside the cage, loops stand on the sun, on all three mounts | Its pink light colors a large area of the block it stands on. The shape stays clear |
| Sun Disc (GodWheel) | Rolls with the ground, rays roll along (626 degrees while the arm turned 8), blades move 0.3 studs in all | The gold looks like mustard, not like metal. **The plain model has dark slivers in the hub and the rim, and loses the red gem**, see below |

## For all six
- **Far away:** the plain model takes over between about 400 and 430 studs. No outline jumps. Zoomed in, two changes show: the Sun Disc's hub turns into a scribble without its red gem, and the inside of the Water Heater's nozzle goes from pink to orange. Without zoom both are small.
- **Driving, turning, slope:** nothing floats off. On a slope of 13 degrees the Sun Disc's wheels hang up to 16 studs lower, and the strut stays attached to the body and the wheel. That's the game's suspension.
- **Paint:** the Solar Flare's effect turned green, also on the plain model, and went back to pink after the reset. I set the color in the build, not by hand in the builder.
- No mesh has one flat color.
- **Builder:** all six stand at rest with their light (`stills/7-builder-*.jpg`). The server accepted both test mechs.

## Found on the way
- `JunkThrusterFull` in `upload/MechaRemakes1.rbxmx` has 6 broken numbers (NaN) in the normals of its Accent mesh, on triangles without any area. Roblox refused it. I repaired my copy of the plugin and that one is uploaded. The file on this branch still has the fault. `models/kit/studio.py` should catch it.
- In the builder, the Leaderboard button lies over the title of the "Your mech" panel. A click there opens the leaderboard on top of the builder. That has nothing to do with the new parts.

## Not tested
- FPS (step 10), because other Studio windows were busy.
- A real phone.

## How it was filmed
- `videos/` and `sheets/` have the same numbers. `7-distance-a` and `-b` show each part from 60 studs, then zoomed in from 370 studs (full model) and 480 studs (plain model). In `-b` a map piece hides the Solar Flare, so its distance test is in `5b-solar-flare-green`.
- The test mode doesn't start the game's `Thrust` message, so I switched the boost flame on by hand. In a match the boost key does it.
- The mech turns by itself in `3-longbow`. That's my test camera steering the aim, not the part.
- The game fades a mech's own parts in front of the crosshair. I switched that off for the close-ups.
