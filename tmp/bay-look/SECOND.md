# See the second version of the bay

What changed since the first pictures: the dock has a texture and armor, a bridge crane hangs over it, the roof is darker,
the pier feet are covered, all small pieces are joined into large meshes, and those are fixed content now
(`CreateDataModelContentAsync`), so they may throw shadows. The dock's meshes come from the same pack.

Same rules as JOB.md: only a local copy in a Studio window of its own, no Play, upload nothing, never open, save or publish the
shared place, close only your window, pictures through the Studio tools and never of the whole screen.

1. A fresh folder, the newest `origin/tmp/bay-look`, and steps 1 to 7 of JOB.md with it. `setup` makes all the meshes now, about 424,000
   triangles, so give it a few minutes. If one call times out, run it again: finished meshes are kept only when it got to the end.
   If `CreateDataModelContentAsync` refuses, say why, and use the EditableMesh directly in `make.luau`.
2. Highest quality level. `hero` in `day`: do the dock, the robot arms and the crane throw a shadow on the floor now?
3. Pictures, 5 seconds after each view: `hero` in `even`, `day`, `bold` and `casino`. Then in `casino`: front, door, high, side, roof,
   wall and floor.
4. `hero` in `casino` at quality level 1 and 3. Are the walls and the roof there at level 1? Then back to the highest level.
5. From `Stats` or the render statistics that the tools give you: triangles and draw calls in `front`, if you can read them. Skip it if not.

Pictures as JPEG, at most 1600 wide, to the branch `tmp/bay-look-pictures`, folder `tmp/bay-look/second`, named `hero-day.jpg`,
`hero-casino-level1.jpg` and so on. In the report only: the answers of steps 1 to 5, errors, and anything black, missing, stretched,
floating or flickering.
