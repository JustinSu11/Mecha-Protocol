# Studio job 3: the ten parts, last round of fixes

Same rules, approval and limits as [studio-job.md](studio-job.md) and [studio-job-2.md](studio-job-2.md). Never publish, never restore a version, never "Download a Copy", save nothing in the shared place, and leave Justin's own Studio window alone. If anything asks for permission or is refused, STOP and report the exact step and wording.

What changed since results-2: the model that every mech carries has 7,500 to 9,700 triangles instead of 11,000 to 16,000, 97 meshes throw no shadow any more, gold glows start out pink so that Roblox shows them as gold, browner rock and calmer water on the mountain leg, soft light covers the sky 90% instead of 60%, rays use the soft puff picture, a haze instead of the hard shell around the small world, and the lamps in the cannon, the railgun and the elephant leg reach less far.

**Other jobs run at the same time** (the looks Blueprint and Overgrown, and Dock 01), each in its own Studio window. Use your own window, your own git worktree and your own copy of the local test place, and leave every other window alone. Studio loads every plugin of the local Plugins folder in every window. So before you open a window, look into that folder: if another job's upload plugin is there, wait until it's gone, or its uploads would run in your window too. Take yours out as soon as your 98 meshes are uploaded, before you open the local copy again, and only put it back while you build the models there, when no other job opens a window. Say in your report if you had to wait.

## A. Upload (98 meshes)
1. Put in upload/MechaScratchParts4.rbxmx (batch `scratch4`), and no other Mecha upload plugin.
2. Open the shared place until every mesh is uploaded. Change and save nothing, and close it.
3. Push the MESH lines to upload/results-3/mesh-ids.txt.

## B. Test in the local copy, with this branch's newest `src`
4. Start from the local copy of the last test. Delete the 24 models of batch scratch3 from its PartModels, and set BuildKitModels = true. Expect 24 models and 205 meshes, no KEPT and no FAILED line.
5. **Speed LAST, and only after a go.** Other jobs run in Studio at the same time and would slow it. Do steps 6 to 9 first, report, and wait for a message that says go before you measure. Then: same mechs and camera as last time, 32 walking mechs, 20 seconds each, in this order: new, old, new, old. Give average, median, slowest 1%, triangles and draw calls. The goal is not slower than the old models of today, or 58 and up.
   If the new ones are still slower, record a few MicroProfiler frames or use Stats to say whether it's the graphics card, the render thread or scripts (which script), so that the next fix isn't a guess.
6. **Pictures by day** of all ten, same cameras: approved | last test | now, into upload/results-3/compare/.
7. **Tune what is still off, right there.** Change only colors, `clear`, `bright`, `size`, `reach` and `picture` in the local copy, look again, and keep going until it is as close to the approved picture as Roblox allows. At most 25 minutes in all. What to look at:
   - Color of the Glow meshes: cannon letters and shield core (warm pale gold), elephant flames (warm orange-yellow), world (orange cracks), mountain water (white with pale blue streaks). Neon color of a mesh = its `Color`.
   - Rock of the mountain leg: orange-brown (mesh `Color` can't change that, so only say how it differs).
   - `PICTURES` and `COVERS` in src/client/ShowpiecePlayer.luau: soft wide rays on the shield and the sunrise leg. Try `rbxasset://textures/particles/sparkles_main.dds` against `smoke_main.dds`, and any other soft round picture that ships with Studio.
   - The haze around the small world: soft, without an edge, about 1.7 studs wide around the ball.
   - The spot of light on the body under the cannon and behind the railgun: gone.
   - The purple disc of the railgun.
   Too strong is a fault too. Nothing may hide the shape of a part or look like a solid disc.
   Write the final numbers into upload/results-3/tuned.txt: file, name, old value, new value. Don't push changes to src.
8. If you changed numbers, take the pictures of those parts again, and the body spots.
9. One video of 10 seconds for each part, up close, with the tuned numbers, and the walk from 30 to 400 studs.
10. Push everything with results.txt (once before the speed test, once after) to upload/results-3/. Take the plugin out, keep the local copy, and report. Don't start part C.
