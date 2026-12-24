# Job 26: one clean take (local copy only)

What was wrong in `forbidden-2.mp4`, picture 901 and 902 (15.02 s):
- The old gun flashed up because `LightSkins` takes small pieces off mechs that are far away and puts them back 0.1 s after the camera comes close. The film's mech was 250 studs away in the shot before. Now it counts as the player's own mech and keeps all its pieces.
- The new cannon rolled over by about 130 degrees in one picture, because `Barrel.facing` changes which side is up where the barrel passes the side of the mech. Now the film says which side stays up.

## Now, WITHOUT opening Studio (another thread measures speed)
1. Take the newest commit of `feat/crate-films` and make `film-job26.rbxl` with it. It has your per-frame hiding too (`held.alone(true)` in every frame of the two close shots). Tell me when it is ready.

## After I write "go": 10 minutes alone
2. Open it, press Play, only our Studio window in the picture. Record the second play after joining, like film26: `crate-film/out/film28/forbidden.mp4` with its log.
3. Before you push, look at every single picture from 0.3 s before to 0.8 s after the cut to the last shot (60 a second): no old gun in any of them, and the new cannon turns evenly without a jump. If something is off, tell me at once what you see, and take one more.
4. Push, stop Play, close our Studio window, and write to me when it is closed. Another round waits behind us, so close it even if the take isn't perfect.
