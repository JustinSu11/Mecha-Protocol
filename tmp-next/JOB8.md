# Does a flying mech still stick to a roof? (local copy only, about 8 minutes)

Code: branch `tmp/next-all`, newest commit. The fix is in `src/shared/MechDrive.luau` and `src/shared/Flight.luau`. Same mech
(starter plus one Junk Thruster under its middle), same local copy and rules as JOB7.

1. In a practice arena: hold Space until the mech is under the roof, keep Space held and press W for 6 seconds, then W and boost for 6
   seconds. Before the fix it moved less than 4 studs in 12 seconds. Write down how far it gets now, and whether it stays up at the
   roof.
2. The same under the hangar's roof, forward and backward.
3. Let go of Space under the roof: it holds its height. The sink key takes it down, and it lands.
4. Take off three times from the ground, once right under something low, such as a doorway: it rises as fast as before (about 30 studs a
   second in the open).
5. In a match with 6 bots: fly up under the overhang of a wreck, if there is one close by, and get out again with W and Space held.
   Skip this if it takes more than 3 minutes.

Report: the numbers per step, red errors, what you skipped. A short log into `tmp-roof-8/` on your branch, no pictures needed. Close the
window, no plugin left.
