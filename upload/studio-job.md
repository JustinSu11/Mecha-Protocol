# Studio job: the six remade parts, branch feat/scratch-batch-1

**Do not start before the coordinator gives the turn, with Justin's own words for the upload attached. Write the message id here:** cmsg_013YcjdT15FMYMxk1Hmrfr8tUUnqM26Q9Y9Bg7UQvtjnKP (look), cmsg_013YcjdT15FMYMxk1Hmrfr8tM3EMVfaL5YiuXgkbufEZSY (uploads), go from the coordinator 23:41 UTC
Justin approved the looks on 2026-12-22, 22:39 UTC ("A lot better, go ahead", message cmsg_013YcjdT15FMYMxk1Hmrfr8tUUnqM26Q9Y9Bg7UQvtjnKP). They have not seen the game versions: `approved-and-game.jpg` compares them.

Everything is tested in a LOCAL copy. Until part C, do not save or change the shared place. Never publish, never restore a version, never use "Download a Copy" (it opens a permission prompt).

Parts: JunkThruster, StreetHoverPad, MilitaryCannon, WarlordRamPlate, CataclysmEmp, GodWheel, each with a finer model for up close with Full at the end of its name. Together 12 models and 72 meshes, no pictures. counts.txt lists every mesh.

## A. Upload
1. Take every other Mecha upload plugin out of the Plugins folder. Put in MechaRemakes1.rbxmx (batch `remake1`).
2. Open the shared place so the 72 meshes upload. This adds nothing to the place. Wait for "every mesh is uploaded", then close it without saving.
3. Write the 72 `MESH ...` lines to a file at once and push it as tmp/mesh-ids/remake1.txt. If the run stops, open the place again: it goes on where it stopped.

## B. Test in a local copy with this branch's `src`
4. In ReplicatedStorage.PartModels, MOVE the models that already have one of the 12 names into ServerStorage.OldPartModels.BeforeRemakes1, and write down which ones. One that stays blocks its new part.
5. Set the Workspace attribute BuildKitModels = true. Expect 12 models with the counts in counts.txt, no KEPT and no FAILED line.
6. Before playing, take one screenshot of each part from the angle in approved-and-game.jpg. One flat color on a whole mesh means that the colors of the points didn't arrive: report it.
7. Play by day. Film each part for 8 seconds from about 40 studs, and once from the normal camera. The cannon, ram plate and EMP go on the front, a side and on top.

| Part | What should happen |
| --- | --- |
| JunkThruster | Fire comes out of the BACK, blue inside and orange further out. Steam rises from a valve. Boosting adds the big flame |
| StreetHoverPad | The wheel underneath spins, stays round and doesn't wobble. Air goes DOWN from it, and a soft ray stands at the snout on its front right |
| MilitaryCannon | The barrel and the strings slide back half a stud and return, slowly. The bows stand still, and the strings keep touching the drums at their tips. Shots leave the muzzle |
| WarlordRamPlate | Nothing moves. The heat in the cracks swells and sinks |
| CataclysmEmp | The sun shows clouds and isn't a flat disc. Tiles circle around the cage without going through it, and pink loops stand on the sun |
| GodWheel | It rolls with the ground, and the rays roll with it. The arm stays still. The small gold blades move a little |

8. For all: walk away until the plain model takes over, without a jump in shape. No light hides the shape of the part. Nothing floats off while driving, turning or on a slope.
9. Paint one part, and its effect green, then reset it. In the builder, each part shows at rest with its light.
10. Speed: 32 mechs bunched together with these six parts. FPS over 20 seconds, three times: as it is, without ShowpiecePlayer.start, and with the six parts removed. Target 60. Repeat the first one in the phone emulator, and say that this isn't a real phone.
11. Copy videos, screenshots, FPS numbers and the IDs to the PC's branch. Take the plugin out. STOP, say that Studio is free, and report. The thread looks at the videos and says what passed.

## C. Swap in the shared place, only after the thread says it passed
12. Only after this branch is merged AND Danny's agent has synced dev to the shared place. The old code would hold the sliding and circling meshes wrongly.
13. Save a version named "Backup before remakes 1" and write down its number.
14. MOVE the old models of the same names into ServerStorage.OldPartModels.BeforeRemakes1. Copy the 12 tested models from the local copy into ReplicatedStorage.PartModels. Touch nothing else.
15. Save a version, close, open it fresh, and check the 12 models and their counts. Report both version numbers.
