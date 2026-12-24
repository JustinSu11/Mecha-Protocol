# Studio job, part 4: a second look at two fixes (about 8 minutes)

After the parts of `JOB.md`, with the same rules, if the time allows it. `git fetch` the branch `tmp/melee-studio` again and build `look2.rbxl` as in "Prepare" from the new code. Copy the 18 models over with `models.luau ../look.rbxl ../look2.rbxl`, so no plugin is needed. Set your own mech to not armed on the client again, as you did for the shimmer.

1. **Shimmer.** The legs and the cloaking parts of a cloaked mech are now fainter than before. The same pictures as in part 1, step 4, at 150 studs: `fix-150-before.jpg`, `fix-150-after2.jpg`, and one from 60 studs: `fix-60-after2.jpg`. Expected: legs and body are about equally faint. Also `Huge` cloaked from 150 studs away.
2. **The green mist of Extinction.** `src/shared/RemakeCloakExtinction.luau` has `local GLOWS = 0.5` near the top. Take `look-Extinction` pictures from two sides: from where the camera is now, and from the other side of the part (the camera at the part's position plus `Vector3.new(-14, 5, 24)`, and plus `Vector3.new(10, 5, -26)`). Do it three times, with `GLOWS` at 0.8, 0.5 and 0.2 (change the script's source in edit mode before Play, only in this local place): `ext-08-a.jpg`, `ext-08-b.jpg` and so on. The approved look is `docs/models/cloaks.jpg`, bottom row, second picture. Say which is closest.

Push the pictures, and write me.
