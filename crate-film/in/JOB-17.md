# Job 17: fourth recording of the action film (local copy only)

No new pictures. The newest commit of `feat/crate-films` has: the place's distance fog switched off during the film (it lay over the moon as a beige veil), the mech in profile in "ready" and in the wide shot of the breaking moon so the cannon lies across the moon, a closer over-the-shoulder shot, less light on the white block below the cannon in the last picture, and the inner pieces of the moon fly apart faster.

1. Take the new commit. Drop changes of your own to `CrateAction.luau`, but tell me what they were if they were better.
2. Before the film: note `Lighting.FogEnd`, `FogStart` and `FogColor`. During the film `FogEnd` must be 1e7, and after it the old number again.
3. Record `crate-film/out/film17/forbidden.mp4` and push right away.
4. Then check three things and fix the numbers yourself if one fails (cameras, `SIDEWAYS`, the two `ahead(frame, ...)` angles, lamps, `light`), record `film17/forbidden-2.mp4`, push the changed file with one line per change:
   - "ready" and the breaking moon: the World-Breaker is clearly readable in profile, not hidden by the body.
   - over the shoulder: the cannon fills the lower left, not a plain white block.
   - last picture: no block is burnt to pure white, the whole cannon is inside the picture.
