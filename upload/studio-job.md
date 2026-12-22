# Studio job: Absolute Zero (ForbiddenBlink2 and ForbiddenBlink2Full), branch feat/ice-wolf-blink at 6617984 or later

Justin approved the shape on 2026-12-22 11:45 UTC. Justin's typed message of 04:26 UTC covers uploading parts whose look they approved. The files in old-shape-void/ are the old wolf: never upload them.
Two models of one part: 12 meshes, NO pictures. Everything happens in a LOCAL copy. Do not save or change the shared place, and do not publish.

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
11. Copy the videos, the screenshots, the FPS numbers and the 12 IDs to the PC's branch. Leave the shared place as it was.
