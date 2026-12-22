# Upload the twelve plain legs

Justin approved them in the project chat on 2026-12-22 04:12 UTC: cmsg_013YcjdT15FMYMxk1Hmrfr8t8wKRie1w387t9CLYJnXsut ("Yes this is what im talking about, all the parts should follow this direction"), answering cmsg_013YcjdT15FMYMxk1Hmrfr8tSQ5XCMANMR5nSYAag91ttH.

1. Take other Mecha upload plugins out of the PC's Plugins folder. They start on the same trigger.
2. Save a backup version of the shared place and write down its number.
3. Put `MechaPlainLegs2.rbxmx` (batch `plainlegs2`) into the Plugins folder. It uploads 176 meshes and prints a line `MESH <model>.<channel> <asset ID>` for each.
4. Copy the current plain legs to ServerStorage.OldPartModels, as for the last batch: JunkLeg, SalvageLeg, StreetLeg, RiotLeg, MilitaryLeg, SiegeLeg, WarlordLeg, ColossusLeg, CataclysmLeg, ExtinctionLeg, GodLeg, ForbiddenLeg. Then set Workspace attribute BuildKitModels = true, so it builds the new ones in ReplicatedStorage.PartModels.
5. Check: 12 models with 14 or 15 meshes each, 176 in all, none missing. Save, don't publish.
6. Push the mesh IDs into models/assets.json on feat/plain-legs-new-look (PR 814), replacing any old `<Grade>Leg.` lines, and mark the PR ready. The code on that branch bends the knee where these models have it, so model and code belong together.
7. Pictures, in a local playtest with the code of that branch: a mech on two legs from the front, the side and the back, standing and walking, for Junk, Siege, Warlord, Extinction, God and Forbidden. Compare with twelve-in-color.jpg. The knee must stay closed and the flames must rise in front of the shin.

Never upload ../plain-legs/MechaPlainLegs.rbxmx: Justin turned those down.
