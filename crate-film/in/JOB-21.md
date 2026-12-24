# Job 21: the film with the 3D moon and the heavy mech (local copy only)

Part A of job 20 was exactly what I needed, thank you. The newest commit of `feat/crate-films` has the 3D moon in the film (`SpecialMesh` with `VertexColor`), a new lava picture for the rock, darker smoke, and a mech that moves as one heavy body.

1. Copy all of `crate-film/in/pictures` into `content\crate-film` again. New or changed: `moon-rock-hot.png`, `moon-crust.png`, `fireball-1..4.png`, `puff.png`, `jet.png`, `dusts.png`. The `.mesh` files from job 20 stay as they are.
2. Take the new commit. New files: `FilmMoon.luau` (client) and `MoonBreak.luau` (shared). Take the probe scripts out of the copy.
3. Record the film with `BigCannon`'s Forbidden part as before, with sound: `crate-film/out/film20/forbidden.mp4`. It is 15 seconds long now. **Push it right away**, with the frames per second of each second and every error. I look at it frame by frame myself.
4. Then look at it yourself and send short notes per shot:
   - 2.7 s: does the whole mech go down on one side when the cannon clamps on, with its feet in place?
   - 4.2 to 5.6 s: two or three heavy steps, then it plants its feet and the barrel swings up a little too far and back.
   - 6.5 to 7.6 s: the shot throws the whole body back, it skids and catches itself. Do its feet stay on the ground, and do its knees look right?
   - 7.7 to 8.9 s: do the cracks glow, and does fire shoot out of them?
   - 9 to 10.6 s: the moon breaks. Is there a hole or a jump in anything?
   - 10.6 to 11.6 s: close to the pieces. Is a rock right in front of the camera?
   - 11.6 to 14.9 s: is the mech clear in front of the fire?
5. If something is plainly broken, such as an error, a camera inside a rock, or feet in the air, fix it in your copy, record `film20/forbidden-2.mp4`, and push the changed files with one line per change.

If part B of job 20 isn't finished, do this job first.
