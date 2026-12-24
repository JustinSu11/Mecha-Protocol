# Job 14: a new film, the player's own mech fires its new cannon (local copy only)

Justin turned the dome film down and picked a new idea: the crate bursts open, the part clamps onto his own mech, and the mech uses it. This is the first sample, for the Forbidden cannon World-Breaker (`ForbiddenCannon`): the mech shoots the moon apart. About 12 seconds, bright and fast. References: SD Gundam G Generation Eternal and Wuthering Waves openings.

1. **New pictures:** everything in `in/pictures` goes into `content\crate-film` again (new: `dawn-*.png`, `moon*.png`, `speed`, `burst`, `slash`, `shock`, `beam`, `stars4`).
2. Swap the newest commit of `feat/crate-films` into a new local copy `film-job14.rbxl`, with the hero mechs (`FilmHeroes` true), the new `FilmTest.client.luau`, `FilmCrate` "Kingpin", and everything else as in job 12. Never the shared place, and leave Studio windows alone that aren't yours.
3. Record `FilmPlay` = `ForbiddenCannon` with sound, as before, at 1920x1080 and 60 frames if it holds, and push it as `crate-film/out/film14/forbidden.mp4` **as soon as you have it, even if it looks wrong**. If the script stops with an error, fix it in your copy and push the changed file next to the video, with one line per change.
4. Report: errors and warnings, the `FILM` lines, and for each of these whether it's right in Studio:
   - the cannon sits on the mech's right shoulder without a gap and without cutting deep into its neighbor, and its burning little world and particles move with it
   - `held.muzzle()` is at the end of the barrel and the beam leaves from there
   - the mech doesn't sink or rise, and its feet stand on the rock
   - the sky has no seams, the moon and its pieces are in front of the sky and behind the mech
   - the long beam shows (a Beam with a static texture)
   - light, sky and camera are back to normal afterwards, and the rock is gone from the terrain
5. Keep the playtest or at least the window open. My notes come right after I've looked at the frames, and speed matters: Justin waits for the clip.
