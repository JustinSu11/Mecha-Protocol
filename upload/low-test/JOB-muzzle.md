# Short second look: where the shots start (local copy only, about 6 minutes)

`try-muzzle.rbxmx` builds 40 models of 31 special weapons from IDs that are already up. It uploads nothing. The meshes are the same as before. New: every model has an attachment `Muzzle` on its PrimaryPart at the tip of the gun, nose or nozzle, which `src/shared/Barrel.luau` already reads.

Not in it: JunkDrone, SalvageDrone and WarlordDrone. They wait for the upload of `fans1`.

1. In the local copy, move the models of the same names out of `ReplicatedStorage.PartModels`, then run the package with `BuildKitModels = true`. Expected: 40 models, nothing uploaded, no KEPT or FAILED line.
2. Count: 40 of 40 have `Muzzle` on the PrimaryPart.
3. In a match (Bracket = "Rookie", as before), measure how far the line starts from the tip that players see, in studs: StreetDrone, MilitaryDrone, SiegeDrone, JunkMissile, SiegeMissile, JunkRepairBeam, and from the high tiers GodDrone, ColossusDrone, GodMissile, ExtinctionMissile. Wanted: under 1 stud each.
4. One picture from the side of a drone and of a missile launcher firing, into `studio/shots/`.
