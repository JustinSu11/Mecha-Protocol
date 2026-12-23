# Weapons on the left of a mech (local copy only, about 15 minutes, no upload)

Missile launchers, seekers and repair beams hung upside down on the left of a mech. The branch `fix/upright-specials` turns the ones of tiers 1 to 6 upright and moves them until they touch the mech. Six of tier 7 and up get a mirrored model for the left (`<ID>Left`, `<ID>LeftFull`), and the other twelve stay as they were.

Rules as always: **only a LOCAL copy**, never the shared place, never upload, publish, restore a version or use "Download a Copy". Don't touch windows or programs that others opened. Pictures of the Studio window only.

1. Take the code of `origin/fix/upright-specials` into your local copy (Rojo build or sync as before).
2. Move the models of the same names out of `ReplicatedStorage.PartModels`, then run `try-left.rbxmx` with `BuildKitModels = true`: 54 models, 306 meshes, all from IDs that are already up. No KEPT, no FAILED.
3. Unpack `MechaLeftLook.rbxmx.gz` (Python's `gzip`) and run it the same way: 12 models, built from their points right in this window. It uploads nothing. Don't close the window in between, or they are gone.
4. In EDIT mode run `grid.luau`. It prints 108 lines that start with `LEFT`. Push them all as `left/grid.txt`.
   Expected: `up 1.00` on right and left for tiers 1 to 6 and for the six mirrored ones, whose model on the left is `<ID>Left` or `<ID>LeftFull`; `up 1.00` on the roof for tiers 1 to 6; `gap` between -0.05 and 0.25 everywhere.
5. Twelve pictures by day, at least 1600 wide: `_G.LeftView(kind, isHigh, view)` for kind `"Missile"`, `"Seeker"`, `"RepairBeam"`, isHigh `false` and `true`, view `"front"` and `"left"`. Save them as `left/<kind>-<low|high>-<view>.jpg`. **Push them right away and report**, then go on.
6. Play by day with a mech that carries the same weapon on both sides, tier 1 to 6: JunkMissile, SiegeMissile, MilitarySeeker, StreetRepairBeam. Fire each one. How far from the tip that players see does the shot start on the left and on the right, in studs? Wanted: under 1 with the mech standing still. Does the model turn to the target and come back to the same place? Red errors?
7. Play with ForbiddenRepairBeam and ColossusSeeker on both sides, with their left models built on the client the way you did it in the third look (fixed-size meshes). One picture of each from the front, `left/play-<ID>.jpg`, while the effect runs. Is the effect (light, dust, mist) in the mirrored place on the left? Does the drum of ColossusSeeker turn, with the wolves upright? Does the crystal train of ForbiddenRepairBeam open?
8. `left/result.md`: what you saw, what you measured and what you didn't check. Push and report.
