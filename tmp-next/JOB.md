# Studio round for the version after 434 (45 minutes, one window, local copy only)

Code: branch `tmp/after-next`, commit f75f92be980191e5a85794e8ec8839e4b5df97fe (517 scripts). It holds all fixes since 434 plus the new look of every screen. Never save to Roblox, never publish, never open the shared place. Before opening: 20 GB free on C, 12 GB free memory. Stop Play under 5 GB free.

Build the local copy the same way as in the round of 12-24 morning (contents of version 434 with this code in it). Then, in this order:

1. **Swap rehearsal (10 min).** `tmp-weak-swap/SWAP.md` from branch `tmp/weak-swap-1`, steps 2 to 4, plugin out afterwards. Expect `WEAK ok: 104 of 104 models`, PartModels 815 to 819. From here on every step runs with the new guns and legs.
2. **Builder (4 min).** The new row of tracks, the red copy and the paint list already passed in the bug hunt's own window (PRs 1356 to 1358). So only once each here, all in one build: 8 cubes in a row, sweep tracks under them, a quadruped leg and a spider leg on the sides, a rebuilt launcher and railgun on top, one color from the bottom of the list. Save, close, reopen: same mech. In the PS5 emulator open PAINT: the chosen color shows. Then Siege shotgun 2, Riot launcher 3 and Junk launcher 2 on top of a block and under one: no air between gun and block, and the green preview sits where the placed gun does.
3. **Watching (8 min).** Sit in a spectator seat while bots fight. Switch both ways through all of them, at least 12 switches. For each: seconds until the mech shows, distance to it. LOADING after 2 seconds, never an empty view for good. Watch one mech until it explodes. Stand up from a seat walked into: it doesn't sit down again within 6 seconds. After standing up, frame rate is as before.
4. **Flying (8 min).** Own mech on 4 thrusters: hold jump to rise, let go to hold the height, sink key down. A quadruped with ONE thruster facing down (too weak to fly): hold jump in the air, it hovers 4 seconds as without the thruster. Three flying bots: under a crane jib, under a hanging wreck and at a cliff. None stays pressed against an underside for more than 3 seconds.
5. **Railgun in the air (2 min).** Ticks open in the air and close on the ground, shots spread in the air.
6. **Open shaft (1 min, together with step 8).** The ride itself already passed in the bug hunt's window (4 rides). Only look at one open shaft from outside: no small scrap floats over it. After the match, or once the lift is gone, the scrap lies there again.
7. **Scrap at the camera (3 min).** Stand on the pad at (-1494, 64) and turn around once: the mech stays visible from every side, small pieces fade together, nothing flickers.. Lose all legs near (-208, 101, -1240): is the view black, and what covers it?
8. **Match (6 min).** One full match with bots as a player with a huge lopsided mech full of guns: fight, lose, respawn, results, reward. While shooting level, up and steeply down: the roof guns stay on the roof, shots leave the muzzle, and no gun jumps when you look from near and then from far. Then all red and orange lines of the log since Play.

9. **New screens (10 min).** Six places that only tests and drawings have shown so far:
   a. TV, and a phone on its side: a part's page in the shop. BUY and SELL stay in view while the text scrolls.
   b. iPhone on its side, Galaxy A06 on its side, upright iPad: the SEASON tab doesn't cover SCRAP, also with 10,000,000 Scrap.
   c. Upright iPhone, hangar: the headline DRIVE INTO AN AIRLOCK TO FIGHT is whole.
   d. Any phone, builder: drag until you look up from below. You see the mech, not black.
   e. Upright iPhone, hangar: stand beside the BUILD console with its middle off the screen. BUILD shows, and a tap opens the builder.
   f. Galaxy A06 on its side, builder: the Power shows its limit too, such as 500 / 2,500.
   Then the pages nobody has opened yet in the new look, on PC and on a phone on its side: Titles, Season, Extras. Buttons work, nothing overlaps, no text is cut off. Never confirm a Robux purchase.
   Last, an invite card (squad) on an upright phone next to the lines of the next match: neither covers the other.

If time runs short: 1, 2, 3, 8 and 9 come first. If a new screen fails, say which one: the version can go out without the new screens (that is branch `tmp/next-round`).

Report for each step: passed or not, numbers, pictures of anything odd. Close the window at the end.
