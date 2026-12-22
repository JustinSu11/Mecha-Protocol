# Studio job 4: speed of the ten parts, with the tuned light

Rules and limits as in studio-job.md, studio-job-2.md and studio-job-3.md. Nothing gets uploaded, published or saved in the shared place in this turn. Leave the windows of others alone.

1. Use the local copy of job 3. Take this branch's newest `src` (the tuned numbers are in it now) and set the `Color` of two meshes in PartModels and their `...Full` twins: ColossusQuadLeg Body_Glow.Shin #a6d2ee, WarlordReverseLeg2 Body_Glow.Thigh #f2704a. Save the local copy.
2. In a running playtest (not in Edit mode), one picture each by day of the railgun, the shield, the sunrise leg and the elephant leg in front of the sky: no thin dark lines around the lights (the star shape of the dot picture made some in job 3), and no loose dark red dots beside the elephant's thigh. In job 3 the dots only showed in the still pictures, not in the video, so check whether the picture setup put the fine mesh in the wrong place.
3. **Speed**, 32 walking mechs, same mechs and camera as in job 2, 20 seconds each: new, old, new, old. "Old" are the models the shared place has now, as rebuilt in job 2. Average, median, slowest 1%, triangles and draw calls, and which other programs ran.
   If new is slower than old by more than 2 FPS, find out in the MicroProfiler or Stats whether the graphics card, the render thread or a script takes the time, and which one.
4. Push pictures and results.txt to upload/results-4/, keep the local copy, close your own test window, and report.
