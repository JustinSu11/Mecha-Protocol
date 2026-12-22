# Studio job: ten parts made from scratch, branch tmp/scratch-upload

This branch is feat/from-scratch-effects (PR 943, with dev taken in on 2026-12-22 19:10 UTC) plus this folder. Use its `src`.

**Justin approved all ten looks** on 2026-12-22 at 19:09 UTC: "All 10 parts are good, blueprint is good". That answers a post that said what a yes covers: "all ten get uploaded and tested in Roblox. They then replace the current models with the same names in the shared place, with a backup first and no publishing." Both messages are attached to the message that started you. This job is only about these ten parts, not about Blueprint.
At 14:12 UTC Justin said that the two auto mode rules for this are in the settings: uploading our game assets and installing our upload plugin, and saving the shared place after a backup. If anything still asks for permission or gets refused, STOP, don't work around it, and report the exact step and the exact wording.

Everything is tested in a LOCAL copy. Until part C, do not save or change the shared place. Never publish, never restore a version, never use "Download a Copy" (it opens a permission prompt).

Parts: ForbiddenRailgun, GodShield, ColossusFlak, GodCannon, WarlordLauncher, WarlordReverseLeg2, ColossusQuadLeg, CataclysmSkateLeg, GodArchSpiderLeg, ForbiddenSpiderLeg2. The railgun, the cannon and the five legs also have a finer model for up close with Full at the end of its name. Small models that move next to a part: HoleRubble, WarBanner, WorldRing, WorldTrail. Together 21 models and 188 meshes, no pictures. counts.txt lists every mesh.
Not in here, never upload: the 36 flak guns and 36 punching arms that are on hold. This ColossusFlak is a new one.

## A. Upload (about 30 minutes, a guess)
1. Take every other Mecha upload plugin out of the Plugins folder. Put in upload/MechaScratchParts.rbxmx (batch `scratch2`).
2. Open the shared place so the 188 meshes upload. This adds nothing to the place. Wait for "every mesh is uploaded", then close it without saving.
3. Write the 188 `MESH ...` lines to a file at once and push it to this branch as upload/results/mesh-ids.txt. If the run stops, open the place again: it goes on where it stopped and uploads nothing twice.

## B. Test in a local copy with this branch's `src`
4. In ReplicatedStorage.PartModels, MOVE the models that already have one of the ten names into ServerStorage.OldPartModels.BeforeScratch1, and write down which ones. The plugin keeps a model that it didn't build, so one that stays would block its new part. Leave names with a 2 or 3 at the end alone, except the ones listed above.
5. Set the Workspace attribute BuildKitModels = true. Expect 21 models with the counts in counts.txt, no KEPT and no FAILED line. ForbiddenRailgunFull has bones, nothing else does.
6. Before playing, take one screenshot of each part. Compare with the pictures in upload/pictures/ (right side of each pair), from the same camera, and put the two side by side. Name every detail and every color that is weaker or different. Justin complained today that these parts lost detail, so look closely. Known traps in Roblox: the sky turns gold khaki, glow orange turns yellow, brown turns blue-grey, and a lamp close to a mech burns a white spot on it. One flat color on the railgun, the skate leg or the small world means that the colors of the points didn't arrive: report it.
7. Play. Film each part for 8 seconds from about 40 studs, and once from the normal camera. Guns and the shield go on the front, on a side, on top and underneath.

| Part | What should happen |
| --- | --- |
| ForbiddenRailgun | The broken ring of armor turns slowly around the black hole. Light and scrap go INTO the hole, not out of it. The wide disc of light lies flat like a plate and is not a standing band: if it stands upright, report it. Walk away until the light model takes over: no jump |
| GodShield | Two rings turn slowly in opposite directions around a small sun |
| ColossusFlak | A storm in the glass ball, and now and then a small spark climbs between the barrels |
| GodCannon | Two bands of law turn around the chamber in opposite directions. The barrel stays still |
| WarlordLauncher | Four banners wave behind it and stay on their poles |
| WarlordReverseLeg2 | The oil lamps swing a little |
| ColossusQuadLeg | Water falls from ledge to ledge, downward |
| CataclysmSkateLeg | The rock halves slide slowly. The fork stays with the wheels, and the four millstones roll on the ground |
| GodArchSpiderLeg | The light behind the glass breathes |
| ForbiddenSpiderLeg2 | A ring of rubble and a small moon turn around the world and stay with it while the mech walks |

8. The cannon and the legs show stains, layers of rock, chipped paint or coasts up close, and lose them further away without a jump in shape. All parts: movement stays calm, no effect is so bright that it hides the part's shape, nothing floats off while walking, turning or on a slope, legs bend without gaps at knee and ankle, and shots leave the gun's muzzle.
9. Paint the effects of the railgun, the shield and the small world leg green, then reset them.
10. Turn the camera so that your own part is in the way of the crosshair: model and effects fade together and come back together.
11. In the builder, each part shows at rest with its light.
12. Speed: 32 mechs bunched together, each with a mix of these ten parts. FPS over 20 seconds, three times: as it is, without ShowpiecePlayer.start, and with the ten parts removed. Target 60. Repeat the first one in the phone emulator, and say that this isn't a real phone.
13. Push videos (H.264, under 20 MB each), side by side pictures, results.txt with the FPS numbers and the IDs to upload/results/ on this branch. Take the plugin out. STOP, say that Studio is free, and report. The thread looks at the videos and says what passed.

## C. Swap in the shared place, only after the thread says it passed
14. Only after PR 943 is merged AND Danny's agent has synced dev to the shared place. These models replace ones that are in use, and the old code would hold some of their moving pieces and the skate leg's fork wrongly.
15. Save a version named "Backup before the from-scratch parts" and write down its number. Make no backup file on the PC.
16. MOVE the old models of the same names into ServerStorage.OldPartModels.BeforeScratch1. Copy the 24 tested models from the local copy of job 4 into ReplicatedStorage.PartModels (the ten, their ten `...Full` twins, and WarBanner, WorldRing, WorldTrail, HoleRubble). Touch nothing else, and leave alone what someone else has open.
17. Save a version, close, open it fresh, and check the 24 models, their 205 meshes and the colors of the two glow meshes in job 4. Report both version numbers.
