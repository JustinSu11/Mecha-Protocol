# Section L: steps 55, 58 and 59

Version 823abb099, a local copy in Studio, 2026-12-25, 21:51 to 22:17 UTC. Input by script only. Nothing saved, uploaded or published, no purchase window opened.

## Not right

**The line about too much Power is cut off below FIGHT in the hangar, on a phone held sideways (58).** Seen while piloting in the hangar, before the yard. It should say "TAKE PARTS OFF: 2,500 POWER AT MOST".

| Phone | What shows | Label (`PlayerGui.MatchHud`, TextLabel) | Picture |
|---|---|---|---|
| iPhone 14, 749 x 388 | "TAKE PARTS OFF: 2,500 POWER AT" | at 280,52, size 193 x 18, text size 18, wrapped, `TextFits` false | e188 |
| iPhone 7, 666 x 374 | "TAKE PARTS OFF: 2,500" | at 260,52, size 150 x 18, text size 18, wrapped, `TextFits` false | e189 |

The copy has no Power limit without the attribute `Bracket`, so the tester set the player's `PowerLimit` on the client. The screen reads the same attribute in the game.

## Passed

- **loads.luau:** 157 of 157 load.
- **55, PC:** nut at every price and at the top right, Daily (pile at 300 and 500, heap at 800 and 1,500), results, both reward cards, Boosts, Overtime, starter pack, season pass. e168 to e177.
- **55, iPhone 7 upright:** shop, Daily, results, starter pack (the heap is inside its box). e178 to e181.
- **iPhone 7 sideways, small items:** the square of the mech slot (y 80 to 122) is below its name (ends at y 77). e182.
- **58, level card, iPhone 7 sideways:** at 407,9 right below the level, clear of Jump and FIGHT, gone after 12 s, then the part to save for is back. e183 to e185.
- **58, cloak in the yard, iPhone 7 and 14 sideways:** "CLOAK READY" is whole, also with the Power limit set, and clear of the weapon pictures. e186, e187.
- **58, new player, PC:** SKIP is at y 140 from its first frame, the lines above end at y 117. 984 frames, none overlap. e193.
- **58, only gun shot off in the first fight, twice:** back after 0.15 s and 0.03 s. "NO GUNS LEFT" showed in none of 1,500 frames. e195.
- **59, Kingpin Crate, opened three times:** the scene plays in the dock, a click skips it, the parts show, BUILD and CLIMB IN answer. No line about the crate's film. e190 to e192.

## Seen on the side

- In the first fight the new player's mech lost a part and fell over 5 seconds after reaching the marker. It lay there until Space was pressed, although GET UP was offered after 3 seconds. The cause was not looked into. e194.
- Season pass, level 8 free (400 Scrap and the title "Yard Hand"): only text, no Scrap picture. e174.
- Starter pack on PC: the top of the Lift Leg touches the edge of its box. e171.
- The crate's plates are empty for a moment before the parts drop onto them.

## Red lines

None from the game. All 25 came from the tester's scripts: 23 times "Script timeout" at 22:04:39 (one search for a free spot held the server), one wrong module path at 21:58:36, one wrong call at 22:02:19.

## Not tried

- A mech that is really over the limit in a server with a bracket.
- The results on the upright iPhone with a reward above 0 (the mech there dealt no damage, so it says +0).
- A real phone. Both iPhones are Studio's emulator.
