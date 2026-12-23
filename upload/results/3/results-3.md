# Studio job 3: 2026-12-22

Local copy with the `src` of dev 092c56f9. The shared place wasn't opened, saved or changed. Nothing was uploaded.

## A. Pictures
`first6.rbxmx` built 12 models, 0 failed. One picture by day of each of JunkEmp, JunkBlink, JunkDrone, JunkMissile, JunkRepairBeam and JunkSeeker, close up on a mech. The other 17 pictures are copies from jobs 1 and 2.

The repair beam and the seeker color a large area of the blocks around them, pink and purple. Their shapes stay clear.

## B. Speed: the remade parts are not slower on this PC
Measured from 6:10 to 6:16 PM with the walking fix (`Walk.luau` of e8bbb07) in both sets, on top of dev 092c56f9. A fresh playtest for each run, the models in place before Play, 12 seconds to settle, 20 seconds measured, 1920 x 1080. No other window was playing, one other Studio window was open. Free memory: 31 of 63 GB.

| | A1 today | B1 remade | A2 today | B2 remade | A3 today |
| --- | --- | --- | --- | --- | --- |
| FPS, average | 59.4 | 59.5 | 59.2 | 60.1 | 59.3 |
| FPS, median | 66.3 | 60.8 | 66.3 | 60.8 | 66.6 |
| FPS, slowest 1% | 36.2 | 38.7 | 36.1 | 40.6 | 36.3 |
| Render thread, ms | 11.0 | 10.4 | 11.3 | 10.2 | 11.3 |
| Graphics card, ms | 5.9 | 7.5 | 5.3 | 7.1 | 5.9 |
| Main thread, ms (at most) | not measured | 14.0 | 12.8 | 14.6 | 12.6 |
| Physics step, ms | 2.8 | 1.7 | 2.7 | 1.5 | 2.8 |
| Triangles, million | 1.20 | 3.15 | 1.20 | 3.08 | 1.20 |
| Draw calls | 1117 | 1458 | 1113 | 1432 | 1115 |
| Visible pieces for each mech | 160 to 276 | 46 to 63 | 160 to 276 | 46 to 63 | 160 to 276 |

- FPS is capped at 60, so it can't show how much room is left. The average of the remade set is not below today's, so the MicroProfiler and the run without effects from step 4 weren't needed.
- The graphics card needs about 1.6 ms more for each frame with the remade parts, and the triangles go from 1.2 to 3.1 million. This PC has room for that. **What a phone does with it isn't tested.**
- The main thread's time is from the start of a frame to its Heartbeat. It can include waiting, so read it as an upper limit. It is about 1.6 ms higher with the remade parts.
- The median of today's set is higher because its frames are less even: many a bit faster than 60, more of them slow.
- **Effects:** checked before and after both remade runs. Eight parts close to the camera had their detailed model, with 47 to 62 effects switched on. That is the most the game allows at once for this kind of part.
- The walking fix hardly shows here: these 32 mechs have wheels, tracks and pads. Only my own mech behind the camera has legs.
- A3 is an extra run, because I added the main thread's time after A1.

## Setup and trial run
`fps1.rbxmx` built 26 models, 0 failed. Both sets are in the copy and swap while the game runs.

**Setup:** 32 mechs, eight designs, four of each, as in the job. All 32 are on screen, with the same spots and the same camera in every run (`speed-setup-today.jpg`, `speed-setup-remade.jpg`). The script of the trial is `speed-measure.luau`; the real runs used the same one plus the main thread and a check of the effects.

What differs from a real fight:
- Each mech circles within about 20 studs of its spot. After about 20 seconds up to four drifted further, 68 studs at most.
- They stand on an invisible flat floor, pass through each other and take no ram damage. Before that they pushed each other away and lost blocks, so no two runs were alike.
- Nobody shoots.
- The game needs one mech for me, so there is a 33rd. It stands behind the camera.
- The game shows the detailed model only on the few special parts closest to the camera. In a check that was 8 parts. All others show the plain model. That is the game's own rule, and I left it on.

**Trial run, 5 seconds each. Don't judge by it:** other Studio windows were busy at the same time.

| | Today | Remade |
| --- | --- | --- |
| FPS average / median / slowest 1% | 57.7 / 67.0 / 33.0 | 57.4 / 64.1 / 36.6 |
| Whole frame | 17.4 ms | 17.5 ms |
| Render thread | 11.8 ms | 11.0 ms |
| Graphics card | 5.9 ms | 7.7 ms |
| Triangles | 1.20 million | 3.08 million |
| Draw calls | 1119 | 1423 |
| Pieces for each mech | 160 to 196 blocks | 29 to 36 meshes |

- FPS looks capped near 60, so the times in milliseconds will tell more than the FPS.
- Today's old models are built from loose blocks, not from meshes. That is why they have so many pieces.
- The main thread's own time isn't in the table: Roblox gives the whole frame, not the main thread alone. If the real run needs it, it comes from the MicroProfiler.

