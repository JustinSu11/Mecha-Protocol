# Upload the 24 spider legs

Justin approved both shapes on 2026-12-22 03:42 UTC and "Both shapes in every rarity" at 03:43 UTC. Permission to upload, swap, save, back up first and not publish: cmsg_013YcjdT15FMYMxk1Hmrfr8tEUdkkPAQqZ382pXYpSHYDf (04:26 UTC). Name that id when starting the PC session.

1. Take other Mecha upload plugins out of the PC's Plugins folder. They start on the same trigger.
2. Save a backup version of the shared place and write down its number.
3. Put `MechaSpiderLegs1.rbxmx` (batch `spiderlegs1`) into the Plugins folder. It uploads 298 meshes and prints `MESH <model>.<channel> <asset ID>` for each.
4. Copy the twelve current `<Grade>SpiderLeg` models to ServerStorage.OldPartModels. `<Grade>ArchSpiderLeg` is new: nothing to move. Then set Workspace attribute BuildKitModels = true.
5. Check: 24 models, 11 to 15 meshes each, 298 in all, none missing. Save, don't publish.
6. Push the mesh IDs into models/assets.json on feat/spider-legs-new-look, replacing any old `<Grade>SpiderLeg.` lines. Model and code belong together: the code has one knee, the old models have two.
7. Pictures, in a local playtest with the code of that branch: a mech on six hooked legs and one on six arched legs, standing and walking, from the front and the side, for Junk, Siege, Warlord, Extinction, God and Forbidden. Compare with hooked-in-color.jpg and arched-in-color.jpg. The knee must stay closed, and the flames must sit on the blade (hooked) or over the arch (arched).
