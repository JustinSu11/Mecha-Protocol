# Job 11: fourth version of the moving film (local copy only)

Your review of version 3 was right, and your numbers for the mechs are in. This version changes a lot, so please also tune it: the goal is a clip Justin would call spectacular next to a Genshin Impact or Wuthering Waves pull.

1. Close your job 10 window (yours only). Swap the code of `feat/crate-films` (newest commit) into a new local copy `film-job11.rbxl`, everything else as in job 10. No new pictures.
2. Record the Forbidden film. Look at it frame by frame against the goals below. Tune numbers in `CrateDrop.luau`, `FilmStage.luau` and `FilmKit.luau` in your copy and record again, up to four rounds. Then push `crate-film/out/film11/forbidden.mp4`, your changed files next to it, and one line per change. Push the first round too if the second one takes longer than 10 minutes.
3. Then `siege.mp4` and `junk.mp4` with the same code.

**The goal of each shot**
- **Start:** the hangar turns dark in 0.16 s, no buttons and no pointer in the film. The crate is there from its first frame, not only its trail (everything now stands in front of the camera once behind the dark screen, so it should have loaded).
- **Fall:** no hard white spot on the crate's front.
- **Dome:** no cyan bars (hidden in this shot). The crate and the shield are bigger than before. The flash is white and then too bright for a moment, never a grey veil. All flashes now use `ExposureCompensation` (`STOPS`, `FLASH`).
- **Impact:** the crate is seen the whole way from the hole to the ground (the crane is turned away from it). No flat red patch on the ground.
- **Mechs:** three dark giants come over the ridge against lit dust, with bright cool edges, and switch on two searchlights each, one mech after the other. You should see walking shapes and lights first, not colored blocks. No patches of light on the ground. The searchlights must not float in front of a mech or hide inside it. The shoulder guns must not vanish (the mechs already stand behind the camera during the impact, so their fine models should be there).
- **Outline:** starts on the crate as it opens, then rises with the black shape. The shape fills almost half of the width in front of a white-hot light, everything around it is darker. Mechs with searchlights left and right, none cut off.
- **Close-up:** no pale veil at its start.
- **Reveal:** the part fills about half of the width in front of a dark place, with calm rays. No mechs, windows or hole in the dome behind it.

4. For each shot, tell me what still looks wrong or cheap after your tuning. Be strict. Keep the playtest open.
