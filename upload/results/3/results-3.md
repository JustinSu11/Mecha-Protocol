# Studio job 3: 2026-12-22

Local copy with the `src` of dev 092c56f9. The shared place wasn't opened, saved or changed. Nothing was uploaded.

## A. Pictures
`first6.rbxmx` built 12 models, 0 failed. One picture by day of each of JunkEmp, JunkBlink, JunkDrone, JunkMissile, JunkRepairBeam and JunkSeeker, close up on a mech. The other 17 pictures are copies from jobs 1 and 2.

The repair beam and the seeker color a large area of the blocks around them, pink and purple. Their shapes stay clear.

## B. Speed: ready, the real measurement hasn't run yet
`fps1.rbxmx` built 26 models, 0 failed. Both sets are in the copy and swap while the game runs.

**Setup:** 32 mechs, eight designs, four of each, as in the job. All 32 are on screen, with the same spots and the same camera in every run (`speed-setup-today.jpg`, `speed-setup-remade.jpg`). The script is `speed-measure.luau`.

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

**The real run:** A, B, A, B, with 12 seconds to settle and 20 seconds to measure each time, so about 2.5 minutes. It needs a quiet PC.
