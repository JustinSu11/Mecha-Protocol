# Studio job: Dragonstorm (ForbiddenEmp2), second test, PR 888, branch feat/lightning-dragon-emp

Two models of one part, 6 meshes each, NO pictures: `ForbiddenEmp2` (light, no bones, every mech carries it) and `ForbiddenEmp2Full` (with bones, shown on the closest 3). Steps 1 to 10 happen in a LOCAL copy. Only step 11 changes the shared place. Never publish, and never restore a version.

Justin approved the look on 2026-12-22 at 11:46 UTC ("And dragon emp is good"). Their typed upload message from 04:26 UTC covers uploading approved parts, a backup first and saving into the shared place.

1. Take older upload plugins out of the Plugins folder, also MechaDragon3. Put in MechaDragon4.rbxmx (batch `dragon4`).
2. Open the shared place once so the 12 meshes upload (this adds nothing to the place; close it without saving). Write the 12 `MESH ...` lines to a file at once and push it to the PC's branch.
3. In a local copy with this branch's `src`: set the Workspace attribute BuildKitModels = true. Expect both models in ReplicatedStorage.PartModels.
4. Mounts: one mech with the part on top, on the left side, at the back and underneath. Everywhere the dragon and the boulders stand upright, the foot stays flat on the mech, and the black hole is under the dragon. The light model and the full one are in the same place: compare a mech up close with one that is 4th closest. If the full dragon is torn or not turned on a wall, bones don't take a new CFrame: report it with a screenshot.
5. Record 10 seconds close by on top, 5 seconds each on the side and underneath, 5 seconds from the normal camera. Check: rocks are warm brown and the skin is dark blue, the disk circles the same way as the dust flies in, a ring races outward after each charge.
6. Walk over a slope: the glow stays with the dragon.
7. Cloak and uncloak: nothing of either model shows while cloaked, and afterward only one of the two shows.
8. Paint primary red and effects green: light and full look the same color.
   Then walk toward the 4th closest dragon until it switches: the black hole keeps its violet-pink color and about the same brightness. Its disk stands still until then.
9. Speed: 32 mechs bunched together, each with one. FPS over 20 seconds, three times: as it is, without LightningDragon.start, and with the 32 parts removed. Target 60 (last time 51.7 / 54.3 / 60).
10. Copy videos, screenshots, FPS numbers and the 12 IDs to the PC's branch.
11. Only if everything passed, with an average of at least 58 FPS as it is: open the shared place, save a backup version first and write down its number, build both models there from the uploaded IDs (BuildKitModels = true), check that PartModels has ForbiddenEmp2 and ForbiddenEmp2Full with 6 meshes each and that nothing else changed, and save. Write down the version. The game code comes later with PR 888, so nothing shows in play yet. If anything failed, leave the shared place alone and report.
