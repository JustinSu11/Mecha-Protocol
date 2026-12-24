# What the new weapon effects cost up close (about 8 minutes, the measuring needs a quiet PC)

One playtest in a local copy. Two walls with 36 guns each shoot at each other within 500 studs of the camera, with no effects, the new ones and the ones of `dev` in turn, while 32 mechs walk in the arena. The first test on 24 December doesn't count: its camera stood too far away for any effect to show.

Hard limits: own Studio window with a local copy, never open, save or publish the shared place, upload nothing, no screen recording, close and stop only what you started, change no Studio-wide setting.

1. Before the go: in your temporary folder, fetch `tmp/vfx-fps`, build `code.rbxl`, keep `code-dev.rbxl`, and make a new `vfx-fps-2.rbxl` with `lune run vfx-studio/place.luau <map copy> code.rbxl vfx-fps-2.rbxl code-dev.rbxl`. Open it in your own window.
2. Also before the go, because it needs no quiet: playtest and set `workspace:SetAttribute("VfxShow", "Load 36")` on the client. Take one still while the print says `VFX LOAD now new` and one while it says `VFX LOAD now old`. **Many flashes, shots and hits must show in both.** If not, stop and report. Then the looks at the end of this list, then stop the playtest.
3. After the go: your window in front, playtest, wait 30 seconds, `Load 36` (2 minutes and 15 seconds, nine lines `VFX LOAD round ...` with the engine's own render times), then `Load 36 phone` (the same again, with the lighter effects of a phone for the new ones). Take no pictures meanwhile. Stop the playtest.
4. Report at once: for each kind the average of the three rounds of frame time, slowest 1%, render time on the CPU and the GPU and hits a second, the graphics level, and that the PC is free.
5. Put `log.txt` and the stills into `vfx-studio/result-5/`, push only `tmp/vfx-fps`, close your own window without saving.

The looks of step 2 are done (`result-5/`). A short sixth look at what changed after them, stills into `result-6/`, before the measuring:
- `Bolts`: the glow of both railgun beams is three soft strips now instead of ten flat ones. Is it one smooth fade to both sides, all along the beam, with no stripes, no gaps and no change of thickness between its pieces? Does the blue one still stand out from the sky?
- `Emp`, at about 2 s and 3 s: no straight line across the ground inside the dome? Is its bright outline still whole down to the ground?
