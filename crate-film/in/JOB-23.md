# Job 23: record the film now that Justin said yes (local copy only)

Justin said yes on 2026-12-24 at 11:57 UTC: "yes you can record the studio window". So record only the Studio window, and only between 12:20 and 12:45 UTC (4:20 to 4:45 AM on the PC's clock). The other threads stay off the PC in that time.

## Before 12:20, quietly

No window in front and no recording yet.

1. Take the newest commit of `feat/crate-films` (0643d299 or newer), without changes of your own. It has today's `dev` in it. Put its scripts into your local copy, and check that `FilmPlay = ForbiddenCannon` is still set.
2. Copy `crate-film/in/pictures/moon-crust.png` into `content\crate-film` if you haven't done that yet.
3. Get a recorder ready that captures only the one Studio window (Windows.Graphics.Capture on its window handle) and the sound of that Studio process, never the whole screen and never the microphone. If the sound of one process alone doesn't work, tell me, and record without sound rather than with everything the PC plays.

## At 12:20

4. Check that nobody touched the mouse or keyboard in the last few minutes, and that no other Studio window is in Play. If one of the two isn't so, wait and tell me at once.
5. Bring your Studio window to the front and record 3 seconds as a test. Look at one picture of it: only the Studio window may be in it, and it must not be black. If anything else is in it, delete it and stop.
6. Record `crate-film/out/film21/forbidden.mp4`, 60 pictures a second if the PC holds that, at the largest size of the game's view. Before you push, check pictures from the start, the middle and the end: nothing but the Studio window. Then push right away, with the frames per second of each second and every error.
7. Look at 4.2 to 5.6 s and 8.6 to 10.6 s: are the legs in the picture, do both feet stand on the rock, and is the new cannon clearly visible? If the rock, scrap or a cloud blocks the mech, change only `overlook` in `CrateAction.luau`, record `film21/forbidden-2.mp4` and push it with the changed file.
8. If there is time left before 12:45: a mech on two legs with plain cubes, slopes, guns and thrusters that walks in the local arena for 10 seconds, seen from the side: `film21/walk.mp4`.

If someone uses the PC or another window comes to the front, stop the recording at once, delete that take and tell me.

## By 12:45

9. Stop Play and minimize your window, but leave the place open until I have looked at the film. I tell you within a few minutes whether I need another take.
10. Send short, strict notes: what still looks like a flat picture, or stands still when it should move? Justin judges exactly that.
11. Send me the full paths of every folder on this PC that you made or use for the film, with its size, and say which ones can go after the clip is approved. Justin is cleaning up the drives.
