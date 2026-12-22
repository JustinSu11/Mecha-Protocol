# One Studio job: 36 four-legged legs, 464 meshes

Permission to upload approved parts, swap, save, back up first and not publish, typed by Justin on 2026-12-22 04:26 UTC: cmsg_013YcjdT15FMYMxk1Hmrfr8tEUdkkPAQqZ382pXYpSHYDf. Name that id when starting the PC session. Look approved, typed: the first twelve 05:45 (cmsg_013YcjdT15FMYMxk1Hmrfr8tVqyHxMytTLZ8DFM9Liitsm), the other 24 07:22, "Yes the legs can" (cmsg_013YcjdT15FMYMxk1Hmrfr8tSWHb2B4GWdyggKMtAmnc2W).

Everything is on the branch tmp/spider-legs-upload.

| Order | Plugin | Batch | Models | Meshes |
| --- | --- | --- | --- | --- |
| 1 | tmp/four-legged/MechaQuadLegs4.rbxmx | quadlegs4 | 12, replaces `<Grade>QuadLeg` | 155 |
| 2 | tmp/four-legged-2-3/MechaQuadLegs23.rbxmx | quad23 | 24, new names `<Grade>QuadLeg2` and `3` | 309 |

1. Take every other Mecha upload plugin out of the PC's Plugins folder.
2. Save one backup version of the shared place and write down its number.
3. Copy the twelve current `<Grade>QuadLeg` models to ServerStorage.OldPartModels.BeforeQuadLegs4.
4. For each row, in order: only that plugin in the Plugins folder, set the Workspace attribute BuildKitModels = true, wait for all its MESH lines, write them to a file at once, check the count, take the plugin out. If a row fails, stop there. The row before it can still be saved.
5. Check: 36 models, 464 meshes, none missing, all other models unchanged. Save once. Don't publish.
6. Push the mesh IDs to tmp/spider-legs-upload as tmp/mesh-ids/quadlegs4.txt and tmp/mesh-ids/quad23.txt, the same format as the files there.
7. Pictures in a local copy with the code of feat/quad-legs-2-3, into tmp/leg-pictures/: `quad1`, `quad2` and `quad3`, front and side, standing and walking, for Junk, Siege, Warlord, Extinction, God and Forbidden, plus one close-up of a God foot on the ground. Look for: the point touches the ground, knee and ankle closed, flames stay on. Also `redbanner_stand`: a WarlordSpiderLeg mech up close. Its pink flames should look like flames now, not thin needles.
8. Close the local copy and say that Studio is free.
