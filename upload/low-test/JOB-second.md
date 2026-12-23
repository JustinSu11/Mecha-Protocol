# Second look before the second swap (local copy only, about 10 minutes, after the 9:35 PM sync)

Package `try-second.rbxmx`: the 38 special parts of the second swap, built from IDs that are already up. It uploads nothing. If this file is there but the package isn't, wait: it comes as soon as the IDs of `last2` are in.

1. Bring the code of the local copy to the newest `dev`. It must contain PR 1102 (`Barrel.tube` reads `Muzzle`) and PR 1106 (scenes of CataclysmMissile and ExtinctionDrone in `RemakeSpecials.luau`).
2. Move the models of the same names out of `ReplicatedStorage.PartModels`, then run the package with `BuildKitModels = true`. Expected: nothing uploaded, no KEPT or FAILED line. Write down how many models it built.
3. **The two new weapons first.** For CataclysmMissile (missile launcher, 16x14x24) and ExtinctionDrone (owl drone, 12x12x12): one picture by day close up beside the view from 300 studs, as `studio/<ID>.jpg`. Do the lids of the launcher and the feathers of the owl move? Give the size of the movement over 6 seconds in studs (`Body_Primary.HaloA`; `Body_Secondary.HaloA` and `Body_Secondary.HaloB`). Does the glow stay green and blue by day, or does it turn yellow or white? Fire both once.
4. **Where missiles start.** Measure from the tip that players see, in studs: JunkMissile, SiegeMissile, GodMissile, ExtinctionMissile, CataclysmMissile. Wanted: under 1 stud each (without PR 1102 it was 2.67 to 3.86). One picture from the side of a missile that just left, into `studio/shots/`.
5. **Rotors.** JunkDrone, SalvageDrone, WarlordDrone: does the hub stay in place while the blades turn? Wanted: blade tips at 4.90 studs (Junk) and 4.70 (Salvage), and not through the ring.
6. SalvageSeeker, MilitaryMissile, MilitarySeeker, MilitaryDrone: one close-up each. The buckles and lifting eyes have to touch the body.
7. Report after step 3 already, then at the end. Say what you didn't check.
