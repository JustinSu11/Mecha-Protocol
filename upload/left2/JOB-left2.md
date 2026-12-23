# Mirrored weapons on the left of a mech (local copy only, about 20 minutes, no upload)

Your finding was right: a turned weapon leaned on the mech with its mount outside. So the branch changed. `fix/upright-specials` (commit 830cadd) no longer turns or moves the normal model. Where a weapon would hang upside down, the game shows its mirror image, `<ID>Left` or `<ID>LeftFull`. All 36 of tiers 1 to 6 have one, for cannons, machine guns, flak guns, missile launchers, seekers and repair beams, and ten of tier 7 and up. On the roof everything stays on its foot, as on `dev`.

This replaces what is left of JOB-left. If its steps 6 to 8 still run, stop them and push what you have.

Rules as always: **only a LOCAL copy**, never the shared place, never upload, publish, restore a version or use "Download a Copy". Don't touch windows or programs that others opened. Pictures of the Studio window only.

1. Take the code of `origin/fix/upright-specials` into your local copy.
2. `try-left2.rbxmx` with `BuildKitModels = true`, after moving the models of the same names out of `ReplicatedStorage.PartModels`: 112 models, 617 meshes, all from IDs that are already up. Skip the ones you still have from JOB-left. No KEPT, no FAILED.
3. Remove every model whose name ends in `Left` or `LeftFull` except the arms (`...FistLeft`, `...FistLeftFull`). Then unpack `MechaLeftLook2.rbxmx.gz` (Python's `gzip`) and run it the same way: 56 models, 300 meshes, built from their points right in this window. It uploads nothing. Don't close the window in between.
4. In EDIT mode run `grid.luau`. It prints 216 lines that start with `LEFT`. Push them as `left2/grid.txt`.
   Expected: `up 1.00` on the right. On the left `up 1.00` and a model that ends in `Left` or `LeftFull` for the 46, `up -1.00` for the other 26. `up 0.00` on the roof. `gap` on the left the same as on the right, within 0.05.
5. Pictures by day, at least 1600 wide: `_G.LeftView(kind, isHigh, view)` for the kinds `"Cannon"`, `"MachineGun"`, `"Flak"`, `"Missile"`, `"Seeker"`, `"RepairBeam"`, view `"left"`, isHigh `false` and `true`, and view `"front"` with isHigh `false`. That makes 18. Save them as `left2/<kind>-<low|high>-<view>.jpg`. Can the numbers on the Salvage and Military ones be read on the left? **Push right away and report**, then go on.
6. Play by day, mech standing still, the same weapon on both sides: JunkMissile, SalvageFlak, MilitaryCannon, StreetMachineGun, StreetSeeker. Build the left models on the client the way you did it in the third look. Fire each one at something in front and at something to the side. How far from the tip that players see does the shot start, left and right, in studs? Wanted: under 1, or the same on both sides. Do the barrels of StreetMachineGun turn on the left? Does the model turn to the target and come back? Red errors?
7. A mech that was saved before: build one with weapons on both sides from a saved list of parts (the format the game saves), first with the code of `origin/dev`, then with the branch. Are the blocks (name, position, turn) the same, one by one?
8. Effects, one picture each from the front, `left2/play-<ID>.jpg`: WarlordMachineGun, WarlordCannon, GodMissile, ForbiddenRepairBeam, on both sides with their left models. Is the effect in the mirrored place on the left?
9. `left2/result.md`: what you saw, what you measured and what you didn't check. Push and report.
