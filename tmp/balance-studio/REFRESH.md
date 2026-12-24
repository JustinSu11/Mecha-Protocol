# Studio job: refresh the test copy on the desktop

Two things changed since the copy that is there: a blade's charge deals no more than any other part's, so cutting does the work, and
Buzzsaw's blades sit lower, so they reach the chest of a mech on legs.
Rules as in JOB.md: local copies only, C with at least 20 GB free, at least 14 GB of memory free (else don't open a window, and say so), nothing published, uploaded or saved to
the shared place, the game not changed.

1. `git fetch origin tmp/balance-studio`, archive it into a new temporary folder, build it, and make the place with
   `lune run tmp/balance-studio/place.luau ../map.rbxl ../code.rbxl ../play.rbxl play`. Same map as before.
2. Play a copy of it with one player, 10 minutes at most, real input for firing:
   - one match with the starter mech until it is destroyed or two minutes are over
   - Buzzsaw, copied from the archive, into a bot that is held still, god mode on. Hold the blades on it until it is gone. Write down the damage of
     the first half second (the charge), the damage of the cutting after it, the seconds until it is gone, and the energy before and after. The
     charge should take about 360 at most from a bot that size, and the energy should fall while it cuts
   - every red error
3. If nothing is broken: replace `Mecha Protocol - new balance test.rbxl` on Justin's desktop with a fresh `play.rbxl` that hasn't been opened.
   First check that the file there is still the one you put there (same size and date). If it was changed or is open, leave it and put the new one
   beside it as `Mecha Protocol - new balance test 2.rbxl`.
4. Close your own window, delete your temporary folder, and report the numbers and the full path.
