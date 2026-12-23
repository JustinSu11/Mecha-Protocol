# After 9b and 9d: small pieces that come back must move

Only when both packages are done and pushed. Same rules as in `JOB.md`. Branch `fix/effect-late-detail` (one changed file of the game: `src/client/ShowpiecePlayer.luau`). It needs the CataclysmCannon with its IDs in your local copy (package 7 or 8).

1. Put a CataclysmCannon on a standing test mech. Set the camera by script to 300 studs from it, wait 3 seconds, then move it to 200 studs within 2 seconds, and wait 5 seconds.
2. Without the fix: do the joints `Hold` of the meshes `Body_Detail.Halo...` in the cannon's `Skin` keep the same C0 after that? With the fix: does their C0 change?
3. With the fix, take pictures just before, during and just after the 225 studs. Does a player notice a jump or a flash when the effect starts over?
4. Go back to 300 studs and in again twice. No red errors, no pieces left behind, nothing drawn twice.
5. `result-late-detail.md`, push.
