# Studio test of 20 special weapons, tier 7 and up, in a local copy

Runs next to the uploads in a Studio window of its own. Local copy only: never the shared place, never save there, never publish. Result needed by **8:05 PM San Diego time (04:05 UTC)**, so send what you have after each group of parts.

1. Worktree on the latest `dev`, `rojo build` into a local file, open it. Put `try-specials.rbxmx` into the Plugins folder. It uploads nothing: it builds 40 models from IDs that are already up.
2. Move models of the same names out of ReplicatedStorage.PartModels into ServerStorage if there are any. Set the Workspace attribute `BuildKitModels = true`. Expected: 40 models, no KEPT and no FAILED line.
3. By day, one picture per part with its effects on, close up from the angle in `../specials/pictures/<ID>.jpg`, and one from about 300 studs. Save as `studio/<ID>.jpg` (both next to each other), 1200 pixels wide is enough.
4. Play once with a few of them on a mech (a drone, a missile launcher, a repair beam and a seeker). Drones float upright, rotors spin flat, shots leave the muzzle, nothing falls off, no errors in the output.
5. Push `studio/` and `results.md` (one line for each part: good, or what is wrong) on your branch. Look for: flat color instead of colors on every mesh, a white blob that hides the part, effects at the wrong place, pieces that float from far, dark surfaces that turned white.
6. No FPS measurement. Close only the window you opened.
