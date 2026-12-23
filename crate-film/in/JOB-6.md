# Job 6: the crate falls through the dome (local copy only)

Justin chose the story at 21:51 UTC: the crate falls from the sky, breaks through the arena's dome, hits the ground, pilots take their mechs out to see what happened, and they find the part. These six pictures are its key moments, on a small stage of their own at y = 8000.

1. Copy the new files of `crate-film/in/pictures` into `content\crate-film` too (same folder as in job 5). The six `sky-*` files there now have the corrected order. `night-*` and `high-*` are new skies in the same order.
2. In Edit: replace the source of ForgeStills with the new `ForgeStills.client.luau`, and add `FilmMechs.luau` as a ModuleScript named `FilmMechs` next to the client scripts (it is not in any branch yet). Set on Workspace: `MechTest = 0` and `BotTest = 5`, so that other mechs exist to be copied. Press Play, and wait until your own mech stands in the dock and other mechs are there.
3. Take 1920 x 1080 pictures of `drop1` to `drop6` (attribute `Still`). Building one takes some seconds, because it writes terrain. The mechs in `drop4` walk for two seconds first, then they stand. Take that picture while they walk, about 1 second after `StillReady`.
4. Look at `drop4` for ten seconds and tell me: do the copied mechs really step, do they stand steadily on the ground, do they have all their parts, and does the Output complain?
5. Push the pictures to the same branch and send me the `STILL` lines and new errors. Fix small slips in the script yourself if a scene fails (say what you changed), so that I get all six pictures. Keep the playtest open.
