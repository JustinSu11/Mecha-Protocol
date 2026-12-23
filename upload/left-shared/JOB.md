# 56 mirrored left-side weapons into the shared place

Justin answered "Yes, upload and swap in" on 2026-12-23 at 16:00 UTC, on the card "Upload the upright left-side weapons after you publish?" in the project thread "Remake all special weapons from scratch". That covers exactly this: 56 new models, 300 meshes, uploaded from this PC into the shared place and saved there, with a backup first. **Never publish, never restore a version, never "Download a Copy".**

**Start now.** On 2026-12-23 at 17:00 UTC Justin chose "Sounds in first" on the card "Put the new sounds in before you publish the alpha?". That card said: "The upright left-side weapons can go into the same build." So this goes in before the publish, and the coordinator gave this thread the save turn. Version 369 is the state to fall back to: note it, change nothing about it. One Studio window has the shared place open. If somebody else has it open, wait and say so.

## Part 1: upload (10 to 15 minutes, saves nothing)
1. Take our older upload plugins out of the Plugins folder. Unpack `left2.rbxmx.gz`, put `left2.rbxmx` in, open the shared place and wait for "every mesh is uploaded".
2. Write all `MESH ...` lines to `tmp/mesh-ids/left2.txt` on your own branch. It has to be 300 lines for 56 models. Push at once and report. If a mesh is refused, write down its name and the message and go on. If the run stops, open the place again: it goes on where it stopped.
3. Take the plugin out and close the window without saving.

## Part 2: swap (after the thread has pushed `swap4.rbxmx` next to this file)
1. Open the shared place and note the version number. A higher number alone is no sign of a change, Roblox seems to make a version by itself when a window closes. Repeat your comparison of Part 1: 472 scripts equal to 715a28f2, 759 models and 5,753 meshes in PartModels, 49,280 descendants in SoloYard, 2 looks, 17 items in ServerStorage, no attributes on Workspace. Go on only if all of it matches.
2. None of the 56 names below may exist there yet. If one does, stop and say which.
3. **Backup:** save the place to Roblox once and note the version number.
4. Put `swap4.rbxmx` in as a plugin (it holds asset IDs only and uploads nothing) and set the Workspace attribute `BuildKitModels = true`. Expect 56 models, no `KEPT` and no `FAILED`.
5. Before saving: all 56 names are there, every mesh has a size above 0, and PartModels has 815 children and 6,053 MeshParts, and the scripts, SoloYard, LookModels and ServerStorage are the same as in step 1. If anything is off, delete the new models, don't save, and report.
6. Take the plugin out, check that `BuildKitModels` is gone, save once and note the version number.
7. Close the place, open it again and press Play (never the public game). Run `check-models.luau` on the server and on a client and send every LOOK line.
8. On one mech put JunkCannon, SalvageSeeker, MilitaryMissile, WarlordMachineGun, GodMissile and ForbiddenRepairBeam on the left side, pointing forward (turn 2), and the same six on the right. Each left one hangs upright like its right twin and fires. Send one picture of the mech from the front and one from the left. Note any red error.
9. Report the backup version, the saved version, the counts, the LOOK lines and the pictures. Close the window.

The 56 names: CataclysmSeekerLeft CataclysmSeekerLeftFull ColossusRepairBeamLeft ColossusRepairBeamLeftFull ColossusSeekerLeft ColossusSeekerLeftFull ExtinctionMissileLeft ExtinctionMissileLeftFull ExtinctionSeekerLeft ExtinctionSeekerLeftFull ForbiddenRepairBeamLeft ForbiddenRepairBeamLeftFull GodMissileLeft GodMissileLeftFull JunkCannonLeft JunkFlakLeft JunkMachineGunLeft JunkMissileLeft JunkRepairBeamLeft JunkSeekerLeft MilitaryCannonLeft MilitaryFlakLeft MilitaryMachineGunLeft MilitaryMissileLeft MilitaryRepairBeamLeft MilitarySeekerLeft RiotCannonLeft RiotFlakLeft RiotMachineGunLeft RiotMissileLeft RiotRepairBeamLeft RiotSeekerLeft SalvageCannonLeft SalvageFlakLeft SalvageMachineGunLeft SalvageMissileLeft SalvageRepairBeamLeft SalvageSeekerLeft SiegeCannonLeft SiegeFlakLeft SiegeMachineGunLeft SiegeMissileLeft SiegeRepairBeamLeft SiegeSeekerLeft StreetCannonLeft StreetFlakLeft StreetMachineGunLeft StreetMissileLeft StreetRepairBeamLeft StreetSeekerLeft WarlordCannonLeft WarlordCannonLeftFull WarlordMachineGunLeft WarlordMachineGunLeftFull WarlordSeekerLeft WarlordSeekerLeftFull 
