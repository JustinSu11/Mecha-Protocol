# Studio test of 28 parts in a local copy

Local copy only: never the shared place, never save there, never publish. Other windows stay as they are. Result needed by **9:45 PM San Diego time (05:45 UTC)**. Send what you have after each group.

What it holds: the 24 special weapons of tiers 1 to 6 (missile launcher, seeker, repair beam and drone, Junk to Siege; one plain model each, no Full model, no effects) and four parts of tier 9 and up with effects (ExtinctionHoverPad, ForbiddenHoverPad, GodThruster, ForbiddenThruster).

1. Worktree on the latest `dev`, `rojo build` into a local file, open it. Put `try-low.rbxmx` into the Plugins folder. It uploads nothing: it builds 32 models from IDs that are already up.
2. Models of the same names in ReplicatedStorage.PartModels move to ServerStorage first. For the 24 low parts also move `<ID>Full` out. Set the Workspace attribute `BuildKitModels = true`. Expected: 32 models, no KEPT and no FAILED line.
3. **Pictures by day** (fixed camera, sun on the side that shows, never in shadow): one per low part close up and one from about 300 studs, next to each other, as `studio/low/<ID>.jpg`, 1200 pixels wide. The four parts with effects: on a mech, effects on, as `studio/<ID>.jpg`, once standing and once boosting for the thrusters. Compare each with `pictures/<ID>-game.jpg`: for the low parts the right half is the game model, for the other four the middle.
4. **Turning rotors:** each of the six low drones has a mesh `Hardware.Fan`. Does it turn, flat, around the middle of its ring? Measure the turn over 10 frames.
5. **Shots:** a mech with JunkMissile, JunkRepairBeam, JunkSeeker and JunkDrone, then the same with Military. Weapons only work in a match, so set the Workspace attribute `Bracket = "Rookie"` in the LOCAL copy before Play: bots join and a match starts (wait up to 2 minutes, then leave the airlock). Fire each weapon. Does the shot start at the muzzle? Does the beam start at the nozzle? This is the check that was missing last time, so do it before the pictures of the higher tiers.
6. **Look for:** one flat color instead of colors, anything black that shouldn't be, a number that is mirrored or missing (Salvage and Military have one), holes, pieces that float from far, a second color that vanishes from 250 studs on, red lines in the output.
7. ForbiddenHoverPad: is any dark disc visible where only glow should be? GodThruster: are the tips gold and blue, not white? ExtinctionHoverPad: is the ember ball inside its seven plates and not a white blob?
8. Push `studio/` and `results-low.md` (one line for each part: good, or what is wrong) on your branch. No FPS measurement. Close only the window you opened.
