# Look at the bay once more after the fixes

Same rules as JOB.md: only a local copy in a Studio window of its own, no Play, upload nothing, never open, save or publish the
shared place, close only your window, pictures through the Studio tools and never of the whole screen.

Fixed since the third pictures: words on the dock are no longer mirrored, the number fills the big board, the broken yellow mark at
the rig is gone, the grating on the lift is sharp and there is none under the rig, the spine under the roof starts farther from the
door, and the modeled leaves of the door hang under the plain ones, so they are up until the door closes.

1. A fresh folder, the newest `origin/tmp/bay-look`, and steps 1 to 7 of JOB.md with it. Highest quality level, light `day`.
2. `scene("gunner")`, then `final`, `deck`, `rig`, `front`, `high`, `tower`. The mech has its leg models now. If they stand wrong,
   turn or move them in the script until they stand on the floor under the body, and say what you changed.
3. `scene("gunner", 1)` closes the door: `door`. Is there any gap or slot? Then `scene("gunner", 0)` and `door` again: is the way
   free, up to 350 studs high?
4. In `front`, find the plain gray-green shape under the roof on the left from last time, with a ray from the camera. What is its full
   name, and which part of the map is it in?
5. `final` at quality level 1.
6. Is every fault of the third pictures gone? Name anything new that is black, missing, stretched, floating or cutting through.

Pictures as JPEG, 1600 wide, to the branch `tmp/bay-look-pictures`, folder `tmp/bay-look/fourth`. Push after step 2 and at the end.
