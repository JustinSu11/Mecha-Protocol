# Why test mechs tipped over (packages 8, 91 and 92)

Written from my scripts, the session log and the source code. No new Studio run. The stats were calculated outside Studio with the game's own `MechStats.of`.

## The two questions first

- **Armed and squads:** all 12 test mechs were armed (`Armed = true`, set by `MechTest.luau`), and so was my own mech. None had a `Squad`. So every mech was an enemy of every other one, and bumping into each other did damage.
- **Steering:** by `MechDrive.step`. `MechTest.luau` calls `MechDrive.step(mech, direction, seconds, false)` for each of the 12 in every physics step on the server. Nothing set a velocity or moved them with a script while they walked.

## Most likely cause: they ran into each other

This follows from the code and fits the numbers, but I did not log any single fall or hit, so it is not proven.

1. In this code only a hit can knock over a mech on legs (`MechHealth.push` calls `MechDrive.tip`). Leaning out of turns is only for cars. `docs/DESIGN.md` says: "Steep ground doesn't tip a mech yet."
2. Nobody fired in these runs. The hits left are collisions between mechs (`Collisions.luau`). Scenery does no damage there, only another mech.
3. In package 92 the shields lost a lot while walking, so the mechs did hit each other.
4. A hit only pushes a mech once its shield is gone. Both fallen mechs of package 92 had shield 0, and the three that still had shield all stood.
5. In package 8 my own mech lay on its side too. Nobody steered it: it stood at one spot, and one of the skating mechs started 130 studs away.

A fall takes hits of about 10% of the mech's whole health within a short time (`STAGGER` 2.9 divided by a stance of about 0.28).

**So hilly ground is probably not the cause.** It may have helped by blocking some mechs so that others ran into them. The new models are unlikely to matter: the solid blocks and the stats come from `Parts.luau`, not from the models.

## 1. Which mechs

All had the same body: 6 `JunkFrame` blocks and 2 legs, no wheels or pads as separate parts. The legs of package 8 differ, see the table. The lists are in `tipping/loads8.txt` and `tipping/loads91.txt`, one mech per line. "Up" is 1.00 for standing and 0 for lying on its side. Height from the root to the feet is 60 studs. Feet reach 62 studs side to side and 16 front to back with JunkLeg (`FeetLow`/`FeetHigh` from the log of package 71, same body).

**Package 8**, read once, right after about 30 seconds of walking:

| Mech | Legs | Weight | Stance | Up at the end |
|---|---|---|---|---|
| Extra1 | ColossusReverseLeg | 136 | 0.38 | 1.00 |
| Extra2 | CataclysmReverseLeg | 136 | 0.38 | 1.00 |
| Extra3 | ExtinctionReverseLeg | 136 | 0.38 | **gone** |
| Extra4 | GodReverseLeg | 136 | 0.38 | 1.00 |
| Extra5 | ForbiddenReverseLeg | 136 | 0.38 | 1.00 |
| Extra6 | ExtinctionSkateLeg | 146 | 0.32 | **0.03** |
| Extra7 | GodSkateLeg | 146 | 0.32 | **0.01** |
| Extra8 to 11 | ForbiddenSkateLeg | 146 | 0.32 | 1.00 each |
| Extra12 | ForbiddenSkateLeg | 146 | 0.32 | **0.00** |
| my mech | ColossusReverseLeg | 136 | 0.38 | **0.11** |

**Packages 91 and 92**, all on 2 JunkLegs, read once, within about a minute after about 16 seconds of walking:

| Mech | Extra parts | Weight | Stance | Shield before, after | Up at the end |
|---|---|---|---|---|---|
| Extra1 | Junk Emp, 2 Blink | 211 | 0.28 | none | 1.00 |
| Extra2 | Salvage Emp, 2 Blink | 211 | 0.28 | none | **0.03**, one piece fewer |
| Extra3 | Street Emp, 2 Blink | 211 | 0.28 | none | 1.00 |
| Extra4 | Riot Emp, 2 Blink | 231 | 0.27 | none | 1.00 |
| Extra5 | Military Emp, 2 Blink | 211 | 0.28 | none | 1.00 |
| Extra6 | Siege Emp, 2 Blink | 231 | 0.27 | none | 1.00 |
| Extra7 | Junk RamPlate, 2 Shield | 221 | 0.27 | 300, 119 | 1.00 |
| Extra8 | Salvage RamPlate, 2 Shield | 205 | 0.28 | 252, 0 | 1.00 |
| Extra9 | Street RamPlate, 2 Shield | 235 | 0.27 | 281, 272 | 0.99 |
| Extra10 | Riot RamPlate, 2 Shield | 245 | 0.26 | 449, 52 | 1.00 |
| Extra11 | Military RamPlate, 2 Shield | 205 | 0.28 | 288, 0 | **-0.05**, two pieces fewer |
| Extra12 | Siege RamPlate, 2 Shield | 259 | 0.26 | 488, 0 | **0.01** |

**Also in package 71, which I did not write down then:** after 6 seconds of walking, Extra6 (WarlordShield, up 0.00, 5 hits) and Extra10 (ForbiddenShield, up 0.14) were down, both with shield 0. The other eight stood. In package 72 (13 mechs) nobody was down after 5 seconds. Filmed one by one over the next half minute, each stood at its own moment.

## 2. Where

- They started on a grid of 4 per row, 130 studs apart, from x 205 to 595 and z 1400 to 1660. My mech stood at x 595, z 1790.
- The fallen ones of package 8 lay at (224, 124, 1544), (369, 123, 1561), (598, 121, 1639) and my mech at (555, 162, 1816).
- For 91 and 92 I didn't record where they lay.
- **How steep: not measured.** In the first row the mechs stood up to 15 studs higher or lower than the next one, 130 studs away. That is about 7 degrees on average. Single slopes can be steeper.
- On the flat path at (1050, 176, -1440) none of the eight legs fell, but there one mech walked alone.

## 3. What they were doing

- Walking or skating in a circle. All got the same direction at the same moment, `(cos, 0, sin)` of the clock divided by 4, so one round takes about 25 seconds. They have no way to avoid each other or scenery.
- Their speeds differ (package 8: 55 to 78 walking, and 85 skating, read for ExtinctionSkateLeg only), so faster ones can catch up with others.
- In package 8 the seven skating mechs skated because I set the attribute `Skating`. A player asks for that with a key.
- They were not freshly placed: they had stood for a while, upright, before walking began.
- My mech was not steered in either run.

## 4. Did they get up again

- **They could not.** A fallen mech gets up when its pilot presses jump, or when a bot's own code calls `MechDrive.getUp`. The test script does neither. So "still down" here says nothing about real players or bots.
- One that fell in package 8 (Extra12) was still not upright 8 minutes later (up 0.38), after I had moved it to the flat path.
- **The mech that was gone (Extra3 of package 8):** I don't know. The code removes a mech when its health runs out, and the test script does not bring extras back. Falling out of the map would also remove it. No log line shows which.

## 5. Which code

- Package 8: `src` of db63e624. Packages 91 and 92: `src` of eeaafa46. Package 71: d337366a. The files that decide about tipping, collisions and the test mechs are the same in all three.
- The map was an older saved copy of the real map with those scripts put in.

## What I don't know

- When each mech fell, which mech hit it and how hard. I only read the state at the end.
- How steep the ground was where they fell.
- Whether the old models would give the same result. I never ran the same test with them.

## A test that would settle it

The same circle twice: once with all mechs in one `Squad`, so collisions do no damage, and once as before, with every hit and fall logged. If nobody falls in one squad, it was the collisions.

## Correction

`8/result.md` and `92/result.md` say the mechs tipped over "on hilly ground". That is where it happened, not why.

Scripts in `tipping/`: `mk2.luau` (edits `MechTest.luau`: builds, places and steers the test mechs), `loads8.txt`, `loads91.txt` (their parts), `add.luau` (adds the second package), `place.luau` and `make.sh` (make the local copy), `studio-calls.luau` (what I ran by hand).
