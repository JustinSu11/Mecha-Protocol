# Studio job: Absolute Zero (ForbiddenBlink2 and ForbiddenBlink2Full), branch feat/ice-wolf-blink at 6617984 or later

Justin approved the shape on 2026-12-22 11:45 UTC. Justin typed on 2026-12-22 12:51 UTC: "Upload the ice wolf blink to my Roblox account, and save the ice wolf and the dragon EMP in the shared place once they pass their tests. Make a backup first and don't publish." The files in old-shape-void/ are the old wolf: never upload them.
Two models of one part: 12 meshes, NO pictures. Everything happens in a LOCAL copy. Until step 12, do not save or change the shared place. Never publish.

1. Take older upload plugins out of the Plugins folder. Put in MechaIceWolf2.rbxmx (batch `icewolf2`).
2. Open the shared place once so the 12 meshes upload (this adds nothing to the place; close it without saving). Write the 12 `MESH ...` lines to a file at once and push it to the PC's branch.
3. In a local copy with this branch's `src`: set the Workspace attribute BuildKitModels = true. Expect ReplicatedStorage.PartModels.ForbiddenBlink2 (6 meshes, no bones) and ForbiddenBlink2Full (6 meshes with bones).
4. Look before playing: ice in several blues with thin white edges, a ring of dark steel, crimson in the cracks. One flat blue means that the colors of the points didn't arrive: report it with a screenshot.
5. Play with a mech that carries the part on the front, on one side, on top and underneath. Record 10 seconds of each from close by (about 40 studs) and 5 seconds from the normal camera. Compare with any-side/any-side.mp4. Check: on the front and the side the wolf is upright, on top it looks up, underneath it hangs head down; it breathes and looks around; the small ice shards stay in place and only float, nothing circles; the head stays on the neck; breath leaves its mouth away from the mech; snow comes out of the ring; cold air sinks to the ground on every side; the mech's body bobbing takes the effects along.
6. Walk away until the light model takes over and back again. The change must not jump. Record it.
7. Paint its effects green in the builder: cracks, eyes, breath and snow turn green. Reset brings the usual colors back. One screenshot.
8. Turn the camera so that your own part is in the way of the crosshair while armed: wolf, snow, breath and light turn see-through together, and come back together. Record it.
9. Colors: put a screenshot of the light and of the full model next to docs/models/ice-wolf.jpg. If the ice or the ring looks greyer, report which mesh (Primary, Hardware, ...). Do not upload anything again for that: the Color of that mesh can fix it.
10. Speed: 32 mechs bunched together, each with one. FPS over 20 seconds, three times: as it is, without ShowpiecePlayer.start, and with the 32 parts removed. Target 60. Stop there: no test with dragons.
11. Copy the videos, the screenshots, the FPS numbers and the 12 IDs to the PC's branch. Leave the shared place as it was. STOP and report: the thread looks at the videos and says whether the wolf passed.
12. ONLY after the thread says it passed: open the shared place and save a version named "Backup before the ice wolf" as the backup. That is a version on Roblox: make no backup file on the PC. Write down its number.
13. Put only ForbiddenBlink2 and ForbiddenBlink2Full from the tested local copy into ReplicatedStorage.PartModels of the shared place, with any color fix from step 9. Touch nothing else, and check that ForbiddenEmp2 and ForbiddenEmp2Full are still there. If someone else is editing the place, don't touch what they have open.
14. Save a version, close, open it fresh and check that both models are there with 6 meshes each. Do not publish and never restore a version. Take the upload plugin out of the Plugins folder. Report both version numbers.
Known: the wolf's code reaches the shared place only after its pull request is merged and Danny's agent has synced dev. Until then nobody sees the models there.
