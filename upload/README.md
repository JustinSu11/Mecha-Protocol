# Upload the body blocks, free shapes and rods (branch tmp/body-blocks-upload, never merged)

Justin's own words, both typed in the project chat:
- 2026-12-22 04:26 UTC: "Upload the parts whose look I approved, now and later, plus the five fixed pictures for the arena and hangar. Swap out the old parts, save Dock 01 when it passes its test, and save it all in the shared place. Make a backup first and don't publish."
- 2026-12-22 04:42 UTC, about these twelve blocks, nine shapes and the rods: "Everything looks good, need more designs and implement it"

Never publish. Only touch the models named here.

## 1. Upload into the shared place (Team Create, Mecha Protocol)

1. Take other Mecha upload plugins out of `%LOCALAPPDATA%\Roblox\Plugins` (move them, don't delete). They start on the same trigger.
2. Save a version of the live state as the backup and write down its number. It was at 162.
3. Look in ReplicatedStorage.PartModels. If a model named JunkCube is there, stop and say so: plain cubes must stay without a model.
4. Move the old frames into ServerStorage.OldPartModels (move, don't copy; if the name is taken there, add a suffix, never overwrite): JunkFrame, SalvageFrame, StreetFrame, RiotFrame, MilitaryFrame, SiegeFrame, WarlordFrame, ColossusFrame, CataclysmFrame, ExtinctionFrame, GodFrame, ForbiddenFrame. Not DockFrame. Do the same with an existing model of any other name in step 6. Write down what was moved.
5. Put `upload/MechaBodyBlocks1.rbxmx` (batch bodyblocks1) into the Plugins folder and set the Workspace attribute BuildKitModels = true. It uploads the meshes and prints `MESH <model>.<channel> <asset ID>` for each.
6. Check: 26 models in PartModels, 64 meshes, none missing, no KEPT line: CataclysmFrame 3, ColossusFrame 4, ExtinctionFrame 2, ForbiddenFrame 2, GodFrame 3, JunkCone 1, JunkCutCorner 1, JunkFrame 5, JunkHollowCorner 1, JunkHollowInner 1, JunkHollowSlope 1, JunkLongRod 2, JunkPoint 1, JunkRod 2, JunkRodElbow 2, JunkRodHub 2, JunkRoundCorner 1, JunkRoundInner 1, JunkRoundSlope 1, JunkShortRod 2, MilitaryFrame 5, RiotFrame 4, SalvageFrame 4, SiegeFrame 5, StreetFrame 4, WarlordFrame 4.
7. Remove the Workspace attribute BuildKitModels, take the plugin out of the Plugins folder, save, don't publish. Write down the version number.
8. If something is wrong that you can't fix, undo it: delete the new models, move the old ones back, save.

## 2. Test in a local copy, never saved into the shared place

Save the place as a local .rbxl, sync the code of this branch into it with Rojo, set the Workspace attributes MechTest = 0 and CrowdBench = true, and press Play. `ShowMech` stands at about (0, 3000, 700): the starter mech with Military, Siege, Warlord, God and Forbidden blocks, all nine shapes and five rod pieces.

- Look at it from close by, from the front, the side and the back. Pictures of each. Every flat side of a shape must touch the part it sits on, no gaps, no part inside another, no flicker where two blocks meet, and the slant must face the way it does in docs/models/shapes.jpg.
- Compare the twelve blocks with docs/models/frames.jpg: put all twelve models next to each other from PartModels and take a picture.
- The benchmark runs by itself (about 5 minutes) and prints `CROWD | ...` lines, two rounds, for 32 walking mechs. Send all lines back. The goal is 60 FPS, as with plain cubes.
- In the output, look for errors about PartModels, PartBlock or ShapePieces.

## 3. Send back

All MESH lines, what was moved, both version numbers, the CROWD lines and the pictures. Close the local copy without saving. Say when Studio is free.
