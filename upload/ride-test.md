# Test the party train (about 30 minutes, a guess)

After the looks retest, or while waiting for the looks save. Local test only: upload nothing, save nothing online, publish nothing. Your own Studio window only.

Code: `upload/code-ride.rbxl` (branch feat/dance-car, PR 1049). Make a new local test place: these scripts and the same local map as before, saved as `ride-test.rbxl` next to the looks test. With the tested `LookModels` folder in it, so a look can be lent. The car is made of plain parts on purpose.

In a Studio playtest the tester kit gives every player the car.

**A. One player (Play).**
1. Shop, Extras, Train: both cards stand beside each other, texts inside the cards, the big one says CALL IT. Still.
2. Press CALL IT. Within a few seconds the player stands behind the desk on the car, dancing, and a copy of their mech pulls it. Film 20 seconds from the side and from the car.
   Measure on the server every second for a whole ride (5 minutes): the car's height above the hangar floor, its distance to the middle of the map (should stay near 3,490), its speed (about 40), and the gap to the mech (nil or over 25 studs = report). Write down the smallest and the largest of each.
3. Read the output for errors and warnings.
4. Hop off: the player stands at their dock and can walk at once. Count seconds until they can.
5. In 10 minutes the car can be called again. Don't wait: set the player's save extras `TrainReady` to 0 on the server, or start a new playtest.
6. Start practice (plug into the mech, leave through the airlock or stay in the hangar), then press CALL IT from the shop: the player must get out of the mech and onto the car.

**B. Three players (Test, Local server, 3 players).**
1. Player 1 wears Overgrown and calls the train. Players 2 and 3 see the alert at the top right with "Hop on". Still.
2. Player 2 hops on from the alert, player 3 from the Travel menu ("The party train"). Still of the car with all three, and film 10 seconds of the lights and the floor.
3. After 60 seconds on board: players 2 and 3 have 400 more Scrap once, player 1 none. Their docked mechs show Overgrown.
4. Player 2 hops off and walks. Player 3 resets their character (Humanoid.Health = 0): both must stand in the hangar, able to move, without the attribute `Riding`.
5. A piloted mech stands still in the train's way: the train passes through it and the mech doesn't move. Compare its position before and after.
6. Player 1 leaves the game: the train goes on until its 5 minutes are over, then it is gone, and nobody is stuck. Look for a leftover `DanceCar` in workspace or `Getaway` in workspace.Mechs.

**C. Screens.** The card on board at PC size, as an iPhone 13 on its side, and as Xbox at 1920x1080 with the controller emulator: B hops off. Three stills.

Report pass or fail for each number, exact error texts, and the measured numbers, with stills in `ride-result/` on the PC's branch.

**D. After the first run: getting home (code-ride.rbxl of this commit).** Riders are now held still at their dock for half a second before their device takes over, and `Riding` stays set until then.
1. Hop off, right after boarding and once on the far side of the ring. Read the player's position on the server AND on their device at 0.1, 0.3, 0.5, 1 and 3 seconds: always within 10 studs of their dock, never near the train. Seconds until they can walk. The left menu is there.
2. End of the ride on the far side: the same. To save time, shorten the ride on the server for this test only.
3. Hop off and press Pilot at the rig at once: the player ends up in the mech, held, and can leave it again.
4. Second fix: the weld goes first, half a second later the body moves home, half a second later the device takes over. Repeat 1 to 3 with it.
5. Hop off once more with a slow connection: Studio Settings, Network, Incoming Replication Lag 0.3 (your test only, set it back to 0 after).
6. Riding on the train, the player's match or practice starts (call `Docks.board` for them on the server): 3 seconds later the player is at their rig on the server and on their device, held, in the mech. After leaving the mech they stand at their dock and can walk.

**E. Last round (new code-ride.rbxl), after the publish of 2026-12-22 evening.** D passed. Left:
1. Tow lines: two dark, straight lines from the back of the mech's body down to the front of the car. Still from the side and from behind, with a two-legged and a four-legged mech.
2. The tiles are level with the deck, feet stand on them, not above. Still from low.
3. B5: a mech in the train's way. B6: the owner leaves.
4. Hop off with two or more players. The output read to the end.
5. Xbox at 1920x1080 with the controller emulator: B hops off.
