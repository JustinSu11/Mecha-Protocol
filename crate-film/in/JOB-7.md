# Job 7: the fall through the dome, second round (local copy only)

Your remarks on job 6 were right, and each of them is worked in: a real hole in the shield, less white, thinner smoke, a flash at the impact, nothing in front of the camera, and mechs that look like something.

1. Copy the one new picture `gap.png` from `crate-film/in/pictures` into `content\crate-film`.
2. In Edit: put the new `ForgeStills.client.luau` in place of the old source. Add `HeroBuilds.luau` (ModuleScript, name `HeroBuilds`) and `HeroMechs.server.luau` (Script, name `HeroMechs`) to `ServerScriptService.Server`. They stand three well-built mechs, `Hero1` to `Hero3`, on free spawn grounds, and the scenes copy those instead of the starter mechs. Press Play as before (`MechTest = 0`, the bots can stay off now, `BotTest` empty) and wait until `workspace.Mechs` has all three.
3. Take 1920 x 1080 pictures of `drop1` to `drop6`. In `drop4` the mechs walk for 4.5 seconds from the moment they appear: take that one about 1 second after `StillReady`, while they still walk.
4. Also one picture of each hero mech alone where it stands, from the front at an angle, by daylight (`hero1` to `hero3`), so I can judge the builds with the real models.
5. Push as before and send me the `STILL` lines and new errors. If something fails or a hero mech has a problem (missing models, legs through the armor), say what you see. Fix small slips yourself, as before. Keep the playtest open.
