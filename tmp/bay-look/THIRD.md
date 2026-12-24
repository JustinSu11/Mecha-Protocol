# See the bay with the lift, after MechWarrior 5

What changed since the second pictures: Justin wants the hangar more like MechWarrior 5, with a lift in place of the catwalks. The
walkways and the bridge crane are gone. There are open white towers, a lift with an arm that runs out to the mech, yellow machines, a
runway on the floor and a spine with lamps under the roof. The pilot's rig and desk have their new, small size.

Same rules as JOB.md: only a local copy in a Studio window of its own, no Play, upload nothing, never open, save or publish the
shared place, close only your window, pictures through the Studio tools and never of the whole screen.

**Time:** another session measures frame rates on this PC from 08:20 UTC on 2026-12-24. Close your window before 08:18 UTC, wherever you
are, push what you have, and say where you stopped. If it is past 08:10 when you read this, do only step 1 and wait for a message.

1. A fresh folder, the newest `origin/tmp/bay-look`, and steps 1 to 7 of JOB.md with it. `add.luau` puts three more scripts in: `scene`,
   `gunner` and `station`.
2. `return require(game.ServerStorage.BayLook.scene)("gunner")` puts a mech with many guns into the dock, runs the lift out to it, and
   puts pilots on the platform, at the rig and at the desk. Keep the answer. If a part of it fails, fix that line, say what you
   changed, and go on.
3. Highest quality level. `return require(game.ServerStorage.BayLook.view)("final", "casino")`, wait 5 seconds, picture
   `final-casino.jpg`. Then `final` in `day` and in `even`.
4. In `casino`: `deck`, `tower`, `pilot`, `rig`, `front`, `high`, `door`.
5. `final` in `casino` at quality level 1 and 3. What is missing at level 1? Then back to the highest level.
6. `scene("giant")`: `front`, `final` and `pilot` in `casino`. Does the lift reach the head of the mech? Does any part of the bay cut
   through it?
7. `scene("empty")`: `front` in `casino`. The lift is down and the arms wait at the side.
8. Triangles and draw calls in `front`, if the tools give them.

Pictures as JPEG, 1600 wide, to the branch `tmp/bay-look-pictures`, folder `tmp/bay-look/third`. Push after step 3 and again at the end. In
the report: the answers, errors, and anything black, missing, stretched, floating, flickering or cutting through something else.
