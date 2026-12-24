# Job 27: the last picture again, with the cannon on its foot (local copy only)

What was wrong in `film28/forbidden-2.mp4`: in the last shot the cannon lay on its side. Its foot, the black disc, pointed at the camera instead of standing on the roof. The game's own fix for that (draft PR 1367) is in the film's branch now. The camera of the last shot is new too: it is measured from the cannon and looks a little from above, so its burning core shows. There is no second white flash anymore, and the lamps on the white plates are weaker.

## Now, WITHOUT opening Studio (the version round has the PC)
1. Take the newest commit of `feat/crate-films` (19b10eaa or later) and make `film-job27.rbxl` with it. Tell me when it is ready. Run at most one lune process at a time.

## After I write "go": 8 minutes alone (about 18:25 UTC)
2. Open it, press Play, only our Studio window in the picture. Record the second play after joining: `crate-film/out/film29/forbidden.mp4` with its log.
3. Look at the last shot (from about 14.7 to 18.0 s of the recording), one picture every 0.25 s, and every single picture in its first second:
   - The cannon stands with its foot on the roof and turns evenly, without a jump.
   - Its core with the white cracks shows, and nothing blocks the camera, such as a corner of the mech.
   - The name covers the cannon's tail at most, not its core.
   - The white plates aren't burned out after the first 0.4 s.
   - No old gun in any picture.
4. If only one number is off, change it in `drawPoster` in `src/client/CrateAction.luau` of the open place: `lamp(1, …, 1 + 0.5 * …)` for the plates, or the numbers of `eye` for something in the way. Take `forbidden-2.mp4` and tell me the number. If more is off, tell me what you see and stop.
5. Push, stop Play, close our Studio window, and write to me when it is closed. Another round waits behind us.
