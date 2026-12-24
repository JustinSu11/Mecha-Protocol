# Studio job: play the new balance as a player

Rules as in JOB.md: local copies only, C with at least 20 GB free, at most four other Studio windows, one window at a time, nothing published
or uploaded, the game not changed.

1. `git fetch origin tmp/balance-studio`, archive it into a new temporary folder, build it, and make the place with
   `lune run tmp/balance-studio/place.luau ../map.rbxl ../code.rbxl ../play.rbxl play`. Same map as before. This is the usual game with nothing of the
   test in it.
2. Play with one player. In Studio the tester kit gives every part. Set up mechs with scripts on the server if clicking takes too long, but
   **fire with real input** (hold the mouse button with VirtualInput), because the way from a player's device to the server hasn't been tested with
   the new numbers. Use the admin panel's Match & me to start the fight now and for god mode.
3. For each of these, with four guns of the kind on the mech, in a real match against bots: machine gun, cannon, railgun (two), scattergun,
   launcher, mortar (two), flak, missile, seeker, repair beam, blade (four) and punching arm (four). Write down for each:
   - does it fire for as long as the button is held, at a steady pace, and does it slow down instead of stopping dead when the energy is empty?
   - does the ring around the crosshair drain and fill to match?
   - missile: one lock of 2.5 seconds, then one missile after another while held, and a new lock after letting go
   - does the shot look like it lands where the crosshair is at 500 and at 2,000 studs?
   - anything that looks wrong: effects piling up, sounds cut off, a warning on the screen
4. In the builder, look at the part page of each of these types: does the text fit, and are the numbers readable? One picture each of the machine
   gun, the missile launcher and the blade.
5. One full match against bots without god mode, with the starter mech. How many seconds did it live, and what killed it?
6. Copy the ready mechs Buzzsaw and Gorilla from the archive and drive each into a bot once.
7. Frame rate with a rough look only: say if it ever feels slow. No measurement.
8. Report every red error and what you saw, with pictures in `tmp/balance-studio/result/play` on your branch.
9. If there is nothing broken: put a fresh copy of `play.rbxl` (not the one you saved after playing) on Justin's desktop as
   `Mecha Protocol - new balance test.rbxl`, and say the full path. Don't open it there.
