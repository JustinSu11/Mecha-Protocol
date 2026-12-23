# Job 13: does the film hold up as a player uses it? (local copy only)

The Forbidden clip is with Justin. While he looks at it, test everything around the film, so it can go into the game right after his yes. Newest commit of `feat/crate-films` into a new local copy `film-job13.rbxl` (close your job 12 window first, yours only). No new pictures. Turn off your own FilmTest helper wherever the real crate screen can do it.

**A. Two short recordings first:** `out/film13/siege.mp4` and `junk.mp4`. Changed: golden crates should look golden, brighter rays for common parts, the whole cannon clear of the skip words, no white picture at the start of Junk.

**B. Tests.** For each: passed or not, with the numbers or a picture. Fix small bugs in your copy and push the changed files with one line each.
1. **Skip:** in the first second (also while the screen still darkens) and once in each shot. Afterwards light, sky, camera, sounds, mouse pointer, prompts and hangar buttons are as before.
2. **Two films in a row**, and a film right after a skipped one: light, sky and camera as before, nothing left in workspace, Lighting or PlayerGui, and memory doesn't grow with each film (note `Stats:GetTotalMemoryUsageMb()` before, after 1, after 5).
3. **First film right after joining**, before `CrateScene.prepare` has run: how long is the dark screen, and does the film look whole?
4. **Without a mech in the dock, and from the pilot's seat:** no film, and the result of the crate still shows.
5. **A match starts, or the player dies, mid-film:** the film ends and gives everything back.
6. **Ten crates at once:** one film for the best part, then all ten results.
7. **A Forbidden part:** the server-wide alert comes after the film, not over it. (`Hud.luau` has `isOpening`.)
8. **Nobody else in the server:** the film works with only the own mech, and with no hero mechs at all. Also with a very small starter mech, one that hovers, and one on tracks: the searchlights sit on it and it is in the picture.
9. **Other parts:** the reveal of a small part (a Junk machine gun), a wide one (a shield), a leg, a hover pad, a blade, a showpiece (`ForbiddenBlade`), and an EMP. Is each fully in the picture, a good size, seen from a side that shows what it is? One picture of the outline and one of the reveal for each, in one sheet `out/film13/parts.jpg`.
10. **Screens:** upright phone, sideways phone, tablet and a TV with a controller in the device emulator. Is the name of the part inside the picture, is the skip text right ("PRESS A TO SKIP" with a controller), and does the part stay in the picture on the upright phone? One sheet `out/film13/screens.jpg`.
11. **Weak devices:** with touch as the input the film uses fewer effects. Note frames per second and the worst frame.
12. **Count** the instances, parts and triangles that `ReplicatedStorage.FilmYard` adds, and how large it is.

Report after A and B1 to B7, then again after the rest.
