# Ninth turn: melee against guns with the same Power, with the new Buzzsaw

Local copies of `a6eadf49`, normal speed, all 102 duels. No errors on the server. Checked first: a Junk blade deals 42, a Junk punch 128. Raw lines: `duels-normal.txt`; `python stats.py duels-normal.txt` makes the tables.

## Result

**With the same Power, melee now beats guns clearly: 81 of 96.** In the eighth turn it was 8 of 64. The simulation has the direction right but is far too low for the Gorilla and for long starts.

| won/lost/nobody | cloaked | 350 studs | 700 | 1500 | all |
|---|---|---|---|---|---|
| Buzzsaw, good | 8/0/0 | 8/0/0 | 8/0/0 | 7/1/0 | **31/1/0** |
| Buzzsaw, medium | 4/0/0 | 3/1/0 | 4/0/0 | 2/0/2 | **13/1/2** |
| Gorilla, good | 6/2/0 | 6/1/1 | 6/2/0 | 6/2/0 | **24/7/1** |
| Gorilla, medium | 4/0/0 | 4/0/0 | 2/2/0 | 3/1/0 | **13/3/0** |

Simulation against Studio, best pilot, against the car and the walker. Studio has only 4 duels in each cell:

| | Buzzsaw, simulation | Buzzsaw, Studio | Gorilla, simulation | Gorilla, Studio |
|---|---|---|---|---|
| cloaked | 100% and 99% | 4/4 and 4/4 | 55% and 84% | 3/4 and 3/4 |
| 350 | 94% and 95% | 4/4 and 4/4 | 18% and 56% | 4/4 and 2/4 |
| 700 | 57% and 77% | 4/4 and 4/4 | 2% and 26% | 2/4 and 4/4 |
| 1500 | 13% and 48% | 3/4 and 4/4 | 0% and 10% | 3/4 and 3/4 |

Taken together, the simulation expects about 23 wins of 32 for Buzzsaw (Studio 31) and about 10 of 32 for the Gorilla (Studio 24). I didn't look into why.

## Tables

**good**

| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost |
|---|---|---|---|---|---|
| buzzsaw | gunCarBig | cloaked | 4/0/0 | 82% | - |
| buzzsaw | gunCarBig | 350 | 4/0/0 | 83% | - |
| buzzsaw | gunCarBig | 700 | 4/0/0 | 83% | - |
| buzzsaw | gunCarBig | 1500 | 3/1/0 | 80% | 92% |
| buzzsaw | gunWalkerBig | cloaked | 4/0/0 | 100% | - |
| buzzsaw | gunWalkerBig | 350 | 4/0/0 | 96% | - |
| buzzsaw | gunWalkerBig | 700 | 4/0/0 | 90% | - |
| buzzsaw | gunWalkerBig | 1500 | 4/0/0 | 83% | - |
| gorilla | gunCar | cloaked | 3/1/0 | 84% | 80% |
| gorilla | gunCar | 350 | 4/0/0 | 82% | - |
| gorilla | gunCar | 700 | 2/2/0 | 77% | 79% |
| gorilla | gunCar | 1500 | 3/1/0 | 63% | 94% |
| gorilla | gunWalker | cloaked | 3/1/0 | 71% | 60% |
| gorilla | gunWalker | 350 | 2/1/1 | 88% | 77% |
| gorilla | gunWalker | 700 | 4/0/0 | 90% | - |
| gorilla | gunWalker | 1500 | 3/1/0 | 65% | 99% |

**medium**

| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost |
|---|---|---|---|---|---|
| buzzsaw | gunCarBig | cloaked | 2/0/0 | 100% | - |
| buzzsaw | gunCarBig | 350 | 1/1/0 | 91% | 96% |
| buzzsaw | gunCarBig | 700 | 2/0/0 | 95% | - |
| buzzsaw | gunCarBig | 1500 | 1/0/1 | 86% | - |
| buzzsaw | gunWalkerBig | cloaked | 2/0/0 | 93% | - |
| buzzsaw | gunWalkerBig | 350 | 2/0/0 | 77% | - |
| buzzsaw | gunWalkerBig | 700 | 2/0/0 | 88% | - |
| buzzsaw | gunWalkerBig | 1500 | 1/0/1 | 86% | - |
| gorilla | gunCar | cloaked | 2/0/0 | 92% | - |
| gorilla | gunCar | 350 | 2/0/0 | 84% | - |
| gorilla | gunCar | 700 | 2/0/0 | 78% | - |
| gorilla | gunCar | 1500 | 2/0/0 | 75% | - |
| gorilla | gunWalker | cloaked | 2/0/0 | 79% | - |
| gorilla | gunWalker | 350 | 2/0/0 | 66% | - |
| gorilla | gunWalker | 700 | 0/2/0 | - | 88% |
| gorilla | gunWalker | 1500 | 1/1/0 | 72% | 67% |

**small-700, against `guns` (800 Power)**

| | won/lost/nobody | seconds from first hit to the end | left when it won |
|---|---|---|---|
| buzzsaw | 3/0/0 | 2.7, 7.0, 2.3 | 100% |
| gorilla | 2/1/0 | 10.0, 2.6, 7.9 | 81% |

Buzzsaw's blades hit 55% of the time after the first hit with the good pilot, 33% with the medium one. The Gorilla: 16% and 13%. Median length 19 to 30 s. Three duels ran out of time. In three, melee never hit: Gorilla against `gunCar`, good-700 run 3 (lost); Gorilla against `gunWalker`, medium-700 run 1 (lost); Buzzsaw against `gunWalkerBig`, medium-1500 run 2 (nobody).

## How it looks

- **Buzzsaw** (`look/buzzsaw-front.jpg`, `-side.jpg`, `-back.jpg`, `-close.jpg`): stands level, nothing sticks out in a strange place. The thrusters sit high at the back and their flames are free behind it. `buzzsaw-front` and `-back` are from the duels, `-back` with parts already shot off.
- **Tipping:** I watched the tilt of the melee mechs with blades from 209 s on, 31 mechs. Two went past 30 degrees, for 1.4 and 0.4 s, and none past 60 (highest 43).
- **`gunCarBig` and `gunWalkerBig`** (`look/buzzsaw-against-gunCarBig.jpg`, `look/gunWalkerBig*.jpg`): guns point forward, nothing strange. The picture of the car is from the middle of a fight.
- `CompactJunkCube` and `CompactJunkFrame` have no model in this older map, so they show as plain blocks.

## Driving Buzzsaw in `play.rbxl`

Copied from the archive with real clicks (Power 2,400 with the cloaking part), then a match with 4 bots. About 85 s with the keys held, not the full two minutes: the rest of the match went into the test of the 5 studs. A helper of mine turned the camera.

- **Straight:** 183 studs per second with boost, 110 without. **Turns:** both ways, never tipped over.
- **Slopes:** climbed one with its nose 33 degrees up. On rough ground it tilted up to 42 degrees and rode on its back wheels for a moment (`look/buzzsaw-tilted.jpg`), then came down by itself.
- **Obstacles:** it got stuck twice on the wreckage and ground next to its start, and boost didn't free it. Turning did. At 170 studs per second something stopped it within about a second; it stayed upright.
- **Fight:** against Rusty Sprocket (Power 1,610) it won in about 17 s with 74% left. I had put the bot 313 studs away. It lost 4 of 6 wheels and both thrusters on the way, and after that made only 27 studs per second. So a win can leave it nearly unable to drive.
- **Sparks** (`look/buzzsaw-cutting.jpg`): yes, on the enemy, also across the gap. With both mechs held still, there was no cut at 5.5 studs and the first one came between 5.0 and 4.5.
- **Camera** (`look/buzzsaw-pilot-camera.jpg`): sees past the tall prow. Only the tips of the top blades stand in front of the view.

## Seen on the way

In the builder's numbers, "FIREPOWER" and its value 1044.4 overlap.

## What I changed in the test

Nothing in the game or in `duels-normal.rbxl` except the 18 models of the cloaking parts. In `play.rbxl` I used the admin tools: gave myself the parts, called bots, repaired once, and couldn't be hurt outside the fight with Rusty Sprocket. I moved bots next to me by script.
