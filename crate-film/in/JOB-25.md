# Job 25: the better version (local copy only)

Your review of film22 was right on every point. This version fixes them. **Nothing here may go into Play before I write "go"** (about 14:50 UTC), because another check uses the PC until then.

## Now, without Play
1. Copy all pictures from `crate-film/in/pictures` into `content\crate-film` again. New: `cloud-1.png` to `cloud-3.png`. Changed: `puff.png`.
2. Take the newest commit of `feat/crate-films`. New file: `FilmClouds.luau`. Get the local place ready with it, and tell me when it is ready.

## After "go", 20 minutes, only the Studio window in the picture
3. Record `crate-film/out/film25/forbidden.mp4` the same way as film22, with the log. Push it right away, before anything else, and tell me. If a script error shows up, fix the obvious ones (a wrong name, a nil), tell me what you changed, and record again.
4. While I look at it, check these points in your own stills:
   - **Clouds:** as bright as the painted ones behind them? If they look too bright or too gray, change the last number in `FilmKit.card(folder, FilmPictures.clouds[...], ..., 1)` in `FilmClouds.luau` and tell me the value that fits. No cloud may cover the mech, the crate or the cannon.
   - **Moon:** it turns until the shot hits it, and craters still show on its bright side.
   - **Fire out of the cracks** (7.9 to 8.9 s of the film): streams that start on the moon and turn into smoke.
   - **Last picture:** no other gun in front of the new one or right beside it, smoke out of the barrel, and the mech never looks frozen.
   - Frames a second, and the worst frame.
5. Probably one or two more takes with small changes. After the last one stop Play and tell me.
