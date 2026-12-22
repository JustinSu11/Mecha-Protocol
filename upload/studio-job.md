# Studio job: Dragonstorm rock fix (ForbiddenEmp2, ForbiddenEmp2Full)

Only the underside of one rock changed. 4 meshes are new (Hardware and Glow of both models), the other 8 are reused. Never publish, never restore a version.

1. Take older upload plugins out of the Plugins folder. Put in MechaDragon5.rbxmx (batch `dragon5`).
2. Let it upload the 4 meshes. Push the 4 `MESH ...` lines to the PC's branch as a file.
3. Build both models in a local copy of the newest shared place (Workspace attribute BuildKitModels = true). Expect 6 meshes each, rocks #e6a878, bones only in the full one.
4. Play there: from the front and in profile, dark space shows between the big rock and the black hole through the whole breathing loop, in both models. The claws still touch the rock. Static still ends on the rocks. One still of each.
5. Only if that passed: open the shared place, save a backup version, move the two old models into OldPartModels.BeforeDragonRock, build the new ones, check that nothing else changed, save, read back, and note both version numbers.
