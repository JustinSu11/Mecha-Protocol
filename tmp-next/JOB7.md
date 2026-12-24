# Can a player leave the map or get stuck? (local copy only, about 20 minutes)

Code: branch `tmp/next-all`, newest commit (what the next version will be: bots, Blueprint lines, rebuilt parts' data, and
a new fix in `src/server/Docks.luau`). Rules as in JOB5: own window, own local copy, 20 GB free on C, 12 GB of memory
free, at most one other window in Play, nothing saved to Roblox, nothing uploaded or published. Close the window at the end.
The rebuilt models themselves are not in the local copy, so ignore Blueprint lines that float on guns and legs.

Take the starter mech and put one Junk Thruster on it that pushes up, so it flies (hold Space a quarter of a second).
`TesterKit` gives the parts. If building it by hand takes long, set the build on the server.

1. **The fix.** Sit in the mech in the hangar, outside a match. On the server: put the mech at height -450 (`PivotTo`, x and z
   as they are) and let it fall. Within about 10 seconds the pilot has to stand in the hangar again, with the menu, a new
   mech in the dock and CLIMB IN. Write down the seconds and take one picture.
   Do the same in a practice arena.
2. **The same in a match** with a few bots: put the mech 300 studs under the ground. The server has to put it back on the ground
   within a second (it did so before this fix too).
3. **Out over the top.** Travel to a practice arena in the mech. Fly up for 30 seconds straight. Write down how high it got and
   what stopped it (a roof, a wall, nothing). Then fly outward over the wall if there is no roof, for up to 60 seconds, and
   write down where it ends: does it land on the yard, on the hangar's roof, on the terrain, or does it fall forever?
   One picture from the highest point and one from where it ended.
4. **The same from the hangar's walkway** outside the practice arenas: any gap in the roof or the walls that the flying mech
   gets through? Try the three openings that look widest, at most 5 minutes.
5. If a mech gets out and drives or flies around where nobody should be: can the pilot still press LEAVE, and does that bring the
   mech back to its dock?

Report: per step what happened with numbers, all red errors, and what you skipped. Pictures and a short log into
`tmp-lost-mech-7/` on your branch, account names covered.
