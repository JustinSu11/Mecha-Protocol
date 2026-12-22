# One Studio job: 96 legs, 1,273 meshes

Permission, typed by Justin on 2026-12-22 04:26 UTC: cmsg_013YcjdT15FMYMxk1Hmrfr8tEUdkkPAQqZ382pXYpSHYDf. Name that id when starting the PC session. Look approved: spider legs 04:42 (cmsg_013YcjdT15FMYMxk1Hmrfr8tWDUBcmkrrVaLt6JR2CEFKz), plain legs 05:42 (cmsg_013YcjdT15FMYMxk1Hmrfr8t92BQ6XVkXWWVs1uRgt9MXK), 48 more spider legs 05:44 (cmsg_013YcjdT15FMYMxk1Hmrfr8tPPb4ansu8BfirYp59adtyQ).

The files are on the branch tmp/spider-legs-upload.

| Order | Plugin | Batch | Models | Meshes |
| --- | --- | --- | --- | --- |
| 1 | MechaSpiderLegs1.rbxmx | spiderlegs1 | 24 | 298 |
| 2 | tmp/plain-legs-2-3/MechaPlainLegs23.rbxmx | plainlegs23 | 24 | 348 |
| 3 | tmp/spider-legs-2-3/MechaSpiderhooked.rbxmx | spider23hooked | 24 | 308 |
| 4 | tmp/spider-legs-2-3/MechaSpiderarched.rbxmx | spider23arched | 24 | 319 |

1. Take every other Mecha upload plugin out of the PC's Plugins folder.
2. Save one backup version of the shared place and write down its number.
3. Copy the twelve current `<Grade>SpiderLeg` models to ServerStorage.OldPartModels. All other names are new.
4. For each row, in order: only that plugin in the Plugins folder, set the Workspace attribute BuildKitModels = true, wait for all its MESH lines, write them to a file at once, check the count, take the plugin out. If a row fails, stop there. The rows before it can still be saved.
5. Check: 96 models, 1,273 meshes, none missing. Save once. Don't publish.
6. Push the mesh IDs: row 1 to feat/spider-legs-new-look, row 2 to feat/plain-legs-2-3, rows 3 and 4 to feat/spider-legs-2-3.
7. Pictures, in a local copy with the code of those branches: see step 7 of spider-legs/README.md. Also check that the flames stay on a walking leg, that the God plain leg has soft flames, and that the flames show at once.
