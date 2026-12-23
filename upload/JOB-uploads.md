# Uploads for all four remake groups, one window

One Studio window on this PC opens the shared place and uploads every group's meshes there, one group after another. Upload only: save nothing, change nothing in the place, never publish, never restore a version, never use "Download a Copy". Leave plugins alone that are not from these groups. Another open window with the shared place makes Roblox close the first one, so check before opening. If somebody else has it open, wait and say so.

**Tier 7 and up** (Warlord, Colossus, Cataclysm, Extinction, God, Forbidden): items 1 to 10, all done. **Tiers 1 to 6: only the plain models under `upload/low/` and the packages guns9a, guns9b and guns9c**, in the look Justin approved on 2026-12-23 at 03:24 UTC ("Yeah those low tiers above look good"). Every part in there passed the review. The older remakes of tiers 1 to 6 stay out.
Order (plugin, batch name):
1. `upload/guns/MechaGuns7a.rbxmx`, `guns7a`: 144 meshes.
2. `upload/guns/MechaGuns7b.rbxmx`, `guns7b`: 96 meshes.
3. `upload/specials/special7.rbxmx`, `special7`: 18 parts, 36 models (ColossusDrone and ColossusMissile are already up from special2).
4. `upload/defense/MechaDefense7a.rbxmx`, then `MechaDefense7b.rbxmx`: batches and counts in `upload/defense/JOB-defense7.md` (116 and 132 meshes).
5. `upload/movement/move7.rbxmx`, `move7`: 5 parts, 10 models (the other movement parts of tier 7 and up are already up).
6. `upload/movement/MechaRemakes8.rbxmx`, `remake8`: 154 meshes, see `upload/movement/JOB-5.md`.
7. `upload/guns/MechaGuns7c.rbxmx`, `guns7c` (plain flak guns that 7a and 7b skipped, see JOB-guns7c.md), then `MechaGuns8a.rbxmx` and `MechaGuns8b.rbxmx`: remade punching arms of tier 7 and up that passed the review, see the JOB files beside them. The old arms that are on hold are not in there.
8. `upload/movement/hover4.rbxmx`, `hover4`: 4 parts, 8 models, 48 meshes.
9. `upload/movement/MechaRemakes9.rbxmx`, `remake9`: 52 meshes, see `upload/movement/JOB-6.md`.
10. `upload/defense/MechaLegs8.rbxmx`, `legs8`: 16 models, 200 meshes, eight legs of tier 8 and up that passed the review. Run it as early as possible, before 8:20 PM.
11. `upload/low/lowspecial1.rbxmx`, `lowspecial1`: 16 models, 86 different meshes.
12. `upload/low/MechaLow1a.rbxmx`, `low1a`: 12 models, 60 meshes.
13. `upload/low/MechaLow1b.rbxmx`, `low1b`: 12 models, 60 meshes.
14. `upload/low/lowspecial2.rbxmx`, `lowspecial2`: 8 models, 40 meshes.
15. `upload/guns/MechaGuns9a.rbxmx`, `guns9a`: 12 models, 84 meshes. First as soon as the place is free.
16. `upload/low/MechaRemakes10.rbxmx`, `remake10`: 24 models, 204 meshes (the fresh version of 8:20 PM), see `upload/movement/JOB-7.md`.
17. `upload/low/MechaRemakes11.rbxmx`, `remake11`: 18 models, 144 meshes, see `upload/movement/JOB-8.md`.
18. `upload/low/fans1.rbxmx`, `fans1`: 4 models, 24 meshes (JunkDrone, SalvageDrone, WarlordDrone and WarlordDroneFull again, with rotors that turn on their hubs). Their IDs replace the ones from lowspecial1 and special7.
19. `upload/guns/MechaGuns9b.rbxmx`, `guns9b`: 24 models, 120 meshes.
20. `upload/low/loose1.rbxmx`, `loose1`: 4 models, 21 meshes (SalvageSeeker, MilitaryMissile, MilitarySeeker, MilitaryDrone again: the buckles and lifting eyes you saw floating now touch). Right after `fans1`. Their IDs replace the ones from lowspecial1 and lowspecial2.
21. `upload/guns/MechaGuns9c.rbxmx`, `guns9c`: 4 models, 26 meshes (WarlordMachineGun and its Full, tier 7; SalvageFist and SalvageFistLeft again with a new number). Passed the review. **Before guns9b**, right after `loose1`. Its IDs of SalvageFist replace the ones from guns9a.
22. `upload/specials/last2.rbxmx`, `last2`: 4 models, 24 meshes (CataclysmMissile and ExtinctionDrone of tier 9 and 10 with their Full, never had a model). **Only after the 9:35 PM sync and only on my word**, because CataclysmMissile is still with the reviewer.
23. `upload/specials/last3.rbxmx`, `last3`: 4 models, 24 meshes (ForbiddenSeeker and ForbiddenRepairBeam of tier 12 with their Full). Passed the review on 12-22 at 9:41 PM San Diego. Right after guns9b. They have old meshes with the same names in models/assets.json, so none of the 24 may be skipped.
24. `upload/guns/MechaGuns9d.rbxmx`, `guns9d`: 2 models, 12 meshes (ForbiddenBlade and its Full, never had a model), see JOB-guns9d.md. Passed the review.
25. `upload/low/MechaRemakes12.rbxmx`, `remake12`: 18 meshes, repairs of SalvageWheel and SiegeReverseLeg, see `upload/movement/JOB-9.md`. Last of all.
26. `upload/low/fix3.rbxmx`, `fix3`: 5 models, 28 meshes (JunkDrone, SiegeDrone, MilitaryDrone, MilitaryMissile, MilitarySeeker again: the blades no longer cut the ring, the buckles touch and keep their shape). Their IDs replace the ones from fans1, loose1 and lowspecial1 and 2. Last of all.
27. Then `git fetch` this branch and take what is new.

**Open the shared place only when you are told that it is free.** The swap has it from 8:14 PM on.

For each group:
- Take the last group's plugin out of the Plugins folder, put this one in, restart Studio with the shared place open and wait for "every mesh is uploaded".
- Write all its `MESH ...` lines to `tmp/mesh-ids/<batch>.txt` on your own branch, compare the number with the counts, push at once and report the branch. The groups wait for these files.
- If the run stops, open the place again: the plugin goes on where it stopped. If a mesh is refused, write down its name and the message and go on.

At the end take the plugins out and close the window without saving.
