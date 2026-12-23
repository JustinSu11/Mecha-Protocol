# Job 10: third version of the moving film (local copy only)

What changed after your notes: the hit starts with a really white picture and the white lines around it are gone, less flat red light on the ground, the mechs now walk toward the camera from below (seen from the edge of the crater), the part is bigger in the outline shot and its own glow waits for the reveal, calmer rays, darker mechs behind the part, the part keeps turning until the end, the hangar's buttons are gone before the film starts, thinner lines on the dome.

1. No new pictures. One new file: `in/HeroBuilds.luau` (Hero1 is now white, red and black instead of blue). Use it in place of the old one.
2. Close your job 9 window (yours only). Swap the code of `feat/crate-films` at commit 7939937 or later into a new local copy `film-job10.rbxl`, everything else as in job 9.
3. Record the Forbidden film as before (`FilmHeroes` true, `ForbiddenRailgun`) and push `crate-film/out/film10/forbidden.mp4` as soon as you have it, with the `FILM` lines and any errors. Look at it before you push: if something is plainly broken (camera inside a mech or a hill, a mech cut off, a black picture), fix it in your copy with a small change to numbers in `CrateDrop.luau`, record again, and push your changed file next to the video as `CrateDrop.luau`, with one line per change.
4. Then `siege.mp4` (`FilmCrate` "Warden", `SiegeCannon`) and `junk.mp4` (`FilmCrate` "Rustbox", `JunkCannon`).
5. For each shot, tell me what still looks wrong or cheap next to a Genshin Impact or Wuthering Waves pull. Be strict.
6. Keep the playtest open, so small changes can be tried quickly.
