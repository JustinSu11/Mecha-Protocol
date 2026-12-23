# Studio job 3: speed of the remade parts, and pictures of the first Junk parts

Rules and limits as in job 1 and 2: a LOCAL copy only, never open, save or change the shared place, never publish, leave the windows of others alone. Both plugins hold asset IDs only and upload nothing.

**Set up.** Take your local copy of job 2 with the newest `src` of dev (3e47511 or newer: the effect player changed, and an effect only plays once the part's Full model is there). "Today" are the models that the shared place has now, as they were before job 1. Keep both sets in the copy, so you can switch.

## A. Pictures, now, no quiet PC needed
Build `first6.rbxmx` (6 Junk parts: Emp, Blink, Drone, Missile, RepairBeam, Seeker). One picture by day of each, close up, on a mech, as `upload/results/3/<ID>.jpg`. Do the same for the 17 parts of job 1 and 2 if you have a good one already: only copy it. Push them.

## B. Speed. Prepare it, then wait for a message that says go
1. 32 mechs that walk or drive, standing in the same places with the same camera in every run. Eight designs, four of each, all built only from these parts, plus plain body blocks:
   - tracks: SalvageTrack, MilitaryTrack, WarlordTrack, GodTrack, one design each with two tracks, two MilitaryCannon and one WarlordRamPlate
   - wheels: JunkWheel, WarlordWheel, GodWheel, one design each with four wheels, two MilitaryCannon and one WarlordRamPlate
   - pads: two SiegeHoverPad, two StreetHoverPad, two JunkThruster, two MilitaryCannon
2. The same 32 mechs twice: with today's models (A) and with the remade models from `fps1.rbxmx` (B). 20 seconds each, in the order A, B, A, B.
3. For each run: average, median and slowest 1% of the FPS, triangles, draw calls, and meshes for each mech. If FPS is capped at 60, also give the frame time in milliseconds for the main thread, the render thread and the graphics card.
4. If B is more than 2 FPS slower than A, name the piece that takes the time, from a few MicroProfiler frames: which script, the render thread or the graphics card. Then one more run of B with the effects off (move the Full models away).

Set everything up and try a short run now, so that the measurement takes under 5 minutes. Then push, and say that you're ready. Write `upload/results/3/results-3.md`.
