# Test of the special weapons in a local copy

Run this next to the uploads, in a Studio window of its own with a LOCAL copy, never the shared place. Build the copy with `rojo build` from the branch feat/scratch-specials in a worktree of your own, and put the plugins special1 and special2 in once their meshes are uploaded (they keep the IDs in their settings).

1. If ReplicatedStorage.PartModels has models with the names of these parts, MOVE them to ServerStorage.OldPartModels.BeforeSpecials.
2. Set the Workspace attribute BuildKitModels = true. No KEPT and no FAILED line may appear. Counts: counts1.txt, counts2.txt.
3. A screenshot by day of each part, close up and from about 60 studs, from the angle in `pictures/`. Save them as `studio/<ID>.jpg`. First the four Junk parts: push those four right away.
4. Play. Put parts on a mech: missile, seeker and repair beam on the left side, front and top; a drone floats beside it.

| Part | What should happen |
| --- | --- |
| All | Colors on every mesh, not one flat color. Light and smoke at the right place, no white blob that hides the part. The shot leaves the muzzle. From far the plain model takes over without a jump |
| JunkDrone, SalvageDrone, RiotDrone | The rotor spins flat around its middle without wobbling, also while the mech stands still |
| Every other drone | It floats upright, and nothing falls off when the mech drives, turns or dies |
| JunkMissile | Sparks at the fuse, a small flame at the back |
| JunkRepairBeam | A drop falls from the amber tip, two gears turn |
| JunkSeeker | Violet tubes flicker |
| SalvageSeeker, StreetDrone | The light cone fades to nothing, without an edge |
| ColossusMissile, ColossusDrone | The cloud turns slowly, lightning is visible and not a bright net |
| A type and grade without a model of its own | It shows the Junk model of its type, not a plain block |

5. Film the four Junk parts and any part that looks wrong for 8 seconds each.
6. Write `results-specials.md`: what you saw for each part, what you did not check, and every error in the output window. Don't measure FPS.
