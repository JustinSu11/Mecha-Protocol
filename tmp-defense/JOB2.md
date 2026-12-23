# Local test 2: eight legs (package 8) and the plain parts of grades 1 to 6 (packages 91 and 92)

Only in a LOCAL copy of the place, in ONE Studio window of its own, next to the other jobs. Don't open, change or save the shared place. Never publish, never restore a version, never use "Download a Copy". Don't touch or close windows, worktrees or plugins of other jobs. Don't measure FPS. The plugins hold asset IDs and upload nothing.

The clock matters: results have to be on your branch by 9:55 PM San Diego time (05:55 UTC). Push `result.md` and the pictures of a package right after it, before the next one. A package is there once its folder `tmp-defense/8`, `/91` or `/92` is on the branch `tmp/defense-test`. Until then prepare the window.

1. Worktree from `origin/tmp/defense-test` (it holds the newest `dev` plus the plain parts). Build the local place with its `src` and the real map, the same way as for packages 71 and 72.
2. For each package: in ReplicatedStorage.PartModels move the models that have a name from `names.txt`, plain and `Full`, to ServerStorage.OldPartModels.BeforeDefense. For 91 and 92 also move an old `<ID>Full` away: these parts have no Full model now. Install the plugin, set the Workspace attribute `BuildKitModels = true`. Expect no KEPT and no FAILED.

**Package 8, legs** (`ColossusReverseLeg`, `CataclysmReverseLeg`, `ExtinctionReverseLeg`, `GodReverseLeg`, `ForbiddenReverseLeg`, `ExtinctionSkateLeg`, `GodSkateLeg`, `ForbiddenSkateLeg`), by day:
- One picture of each leg on a standing mech, close, from the front at an angle: `8/studio/<ID>.jpg`. One of each while it walks or skates, taken when the knee is bent the most: `8/studio/<ID>-walking.jpg`.
- Look for: a piece that comes off or turns the wrong way when the knee or ankle bends; the wings of GodReverseLeg and GodSkateLeg; the bow string of GodReverseLeg, whose two halves have to meet at the knee; the wheels of the three skate legs, which have to turn around their axle and stay round; the black hole in the knee of ForbiddenReverseLeg, which stays between thigh and shin; light that hides the shape; red errors.
- `ForbiddenSkateLeg` has see-through pink and cyan copies. One picture close up and one with four or more mechs that have it, some behind each other. Say if copies vanish, flicker or cover what is behind them.

**Packages 91 and 92, plain parts** (24: blinks and EMP parts, ram plates and shields, from Junk to Siege), by day:
- Six parts of a type next to each other in one picture, close enough to see the bolts: `91/studio/blinks.jpg`, `emps.jpg`, `92/studio/ram-plates.jpg`, `shields.jpg`. Then `JunkBlink.jpg` and `JunkEmp.jpg` alone.
- One picture of each package on mechs, from about 40 studs, and one while they walk.
- They must have NO effect: no light, no sparks, no glow. Look for that, for torn or dark triangles, for a part that sits the wrong way round (a ram plate's face with the two round studs points away from the mech, the foot of the others sits on the mech), for missing meshes and red errors.
- One blink with `JunkBlink`, one EMP with `JunkEmp`, one shield with `JunkShield`, one ram hit with `JunkRamPlate`: they have to work.

Write in `result.md` one line for each part: ok, or what is wrong. Take the plugins out at the end and close only your own window.
