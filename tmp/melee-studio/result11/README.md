# Eleventh turn: mechs 2.5 times as fast

Local copy of `91dde8d1`, normal speed. Checked first: a blade cuts for 30, a punch deals 150, a wheel drives 275. 118 duels, then Buzzsaw's 40 again by themselves with a blade of 36; 1,187 s in all. **Nobody left the floor.** Raw lines: `duels-normal.txt`; `python stats.py duels-normal.txt` makes the tables, `python turn.py duels-normal.txt` the turning circles.

## Result

**Buzzsaw hardly wins at this speed: 2 of 40 with the best pilot, 0 of 16 with the medium one. More damage doesn't help: with 36 it won 5 of 40, all five from a cloaked start. The Gorilla is fine: 17 of 40 and 8 of 16.**

| won/lost/nobody | cloaked | 350 studs | 700 | 1500 | 3000 | all |
|---|---|---|---|---|---|---|
| Buzzsaw, good, blade 30 | 2/4/2 | 0/8/0 | 0/8/0 | 0/8/0 | 0/8/0 | **2/36/2** |
| Buzzsaw, good, blade 36 | 5/1/2 | 0/8/0 | 0/8/0 | 0/8/0 | 0/8/0 | **5/33/2** |
| Buzzsaw, medium | 0/3/1 | 0/4/0 | 0/3/1 | 0/4/0 | - | **0/14/2** |
| Gorilla, good | 7/1/0 | 4/3/1 | 2/5/1 | 3/5/0 | 1/7/0 | **17/21/2** |
| Gorilla, medium | 2/1/1 | 3/1/0 | 1/2/1 | 2/1/1 | - | **8/5/3** |

| wins | simulation expects | Studio |
|---|---|---|
| Buzzsaw, good | 19.0 of 40 | 2 |
| Gorilla, good | 8.2 of 40 | 17 |
| Buzzsaw, medium | 7.1 of 16 | 0 |
| Gorilla, medium | 6.7 of 16 | 8 |

## Why Buzzsaw loses

It doesn't reach its enemy. Measured from the traces of every first run:

| while turning | turn 10 | turn 11 |
|---|---|---|
| Buzzsaw, radius of its circle | 158 studs | 247 studs |
| Buzzsaw, nose up | 4° | 12° |
| Gorilla, radius of its circle | 123 studs | 154 studs |
| Gorilla, nose up | 4° | 1° |

- Radius is speed divided by turning speed, the median over all moments in which it turned. The simulation has 137 studs for a car.
- In a chase the car drives circles at 275, and Buzzsaw drives about 300 and follows 150 to 250 studs behind until the guns took it apart. `good-1500` run 1 against `gunCarBig` in the raw lines shows it: 937 damage in the first pass within 5.6 s, then nothing for 27 s.
- Against the walker it landed no hit at all in the 32 uncloaked duels of the two rounds from 350, 700, 1500 and 3000 studs.
- In the pictures it drives with its nose in the air, up to about 20° (`buzzsaw-fight.jpg`). **My guess, not tested:** the thruster at the back lifts the front wheels, so it steers worse than the simulation thinks.

## Tables

**good**

| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost | first hit after | came back | seconds of hits |
|---|---|---|---|---|---|---|---|---|
| buzzsaw | gunCarBig | cloaked | 0/2/2 | - | 100% | 4 s | 2x | 1 s |
| buzzsaw | gunCarBig | 350 | 0/4/0 | - | 100% | 3 s | 0x | 1 s |
| buzzsaw | gunCarBig | 700 | 0/4/0 | - | 100% | 4 s | 0x | 0 s |
| buzzsaw | gunCarBig | 1500 | 0/4/0 | - | 100% | 4 s | 0x | 1 s |
| buzzsaw | gunCarBig | 3000 | 0/4/0 | - | 100% | 6 s | 0x | 0 s |
| buzzsaw | gunWalkerBig | cloaked | 2/2/0 | 100% | 100% | 4 s | 4x | 13 s |
| buzzsaw | gunWalkerBig | 350 | 0/4/0 | - | 100% | - | - | - |
| buzzsaw | gunWalkerBig | 700 | 0/4/0 | - | 100% | - | - | - |
| buzzsaw | gunWalkerBig | 1500 | 0/4/0 | - | 100% | - | - | - |
| buzzsaw | gunWalkerBig | 3000 | 0/4/0 | - | 100% | - | - | - |
| gorilla | gunCar | cloaked | 3/1/0 | 100% | 100% | 4 s | 3x | 3 s |
| gorilla | gunCar | 350 | 1/3/0 | 100% | 100% | 3 s | 0x | 1 s |
| gorilla | gunCar | 700 | 1/3/0 | 100% | 100% | 7 s | 2x | 1 s |
| gorilla | gunCar | 1500 | 1/3/0 | 100% | 100% | 5 s | 2x | 0 s |
| gorilla | gunCar | 3000 | 0/4/0 | - | 100% | 12 s | 1x | 0 s |
| gorilla | gunWalker | cloaked | 4/0/0 | 100% | - | 5 s | 6x | 4 s |
| gorilla | gunWalker | 350 | 3/0/1 | 100% | - | 3 s | 6x | 4 s |
| gorilla | gunWalker | 700 | 1/2/1 | 100% | 100% | 3 s | 3x | 2 s |
| gorilla | gunWalker | 1500 | 2/2/0 | 90% | 100% | 4 s | 4x | 3 s |
| gorilla | gunWalker | 3000 | 1/3/0 | 100% | 100% | 8 s | 5x | 2 s |

**medium**

| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost | first hit after | came back | seconds of hits |
|---|---|---|---|---|---|---|---|---|
| buzzsaw | gunCarBig | cloaked | 0/1/1 | - | 100% | 4 s | 0x | 0 s |
| buzzsaw | gunCarBig | 350 | 0/2/0 | - | 100% | 3 s | 0x | 1 s |
| buzzsaw | gunCarBig | 700 | 0/1/1 | - | 100% | 4 s | 0x | 0 s |
| buzzsaw | gunCarBig | 1500 | 0/2/0 | - | 100% | 4 s | 0x | 1 s |
| buzzsaw | gunWalkerBig | cloaked | 0/2/0 | - | 100% | 4 s | 3x | 4 s |
| buzzsaw | gunWalkerBig | 350 | 0/2/0 | - | 100% | - | - | - |
| buzzsaw | gunWalkerBig | 700 | 0/2/0 | - | 100% | 26 s | 0x | 0 s |
| buzzsaw | gunWalkerBig | 1500 | 0/2/0 | - | 100% | - | - | - |
| gorilla | gunCar | cloaked | 1/1/0 | 100% | 100% | 5 s | 4x | 2 s |
| gorilla | gunCar | 350 | 1/1/0 | 100% | 100% | 3 s | 6x | 3 s |
| gorilla | gunCar | 700 | 1/1/0 | 100% | 100% | 5 s | 1x | 1 s |
| gorilla | gunCar | 1500 | 2/0/0 | 96% | - | 5 s | 0x | 3 s |
| gorilla | gunWalker | cloaked | 1/0/1 | 100% | - | 5 s | 2x | 2 s |
| gorilla | gunWalker | 350 | 2/0/0 | 100% | - | 2 s | 4x | 4 s |
| gorilla | gunWalker | 700 | 0/1/1 | - | 100% | 3 s | 4x | 2 s |
| gorilla | gunWalker | 1500 | 0/1/1 | - | 100% | 4 s | 3x | 3 s |

**small-700, against `guns` (800 Power)**

| | won/lost/nobody | seconds from first hit to the end | left when it won |
|---|---|---|---|
| buzzsaw | 0/3/0 | 19.7, 21.7, None | - |
| gorilla | 1/2/0 | 71.0, 5.6, 15.1 | 100% |

**Second round, good**

| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost | first hit after | came back | seconds of hits |
|---|---|---|---|---|---|---|---|---|
| buzzsaw | gunCarBig | cloaked | 1/1/2 | 100% | 100% | 4 s | 9x | 6 s |
| buzzsaw | gunCarBig | 350 | 0/4/0 | - | 100% | 3 s | 0x | 1 s |
| buzzsaw | gunCarBig | 700 | 0/4/0 | - | 100% | 4 s | 0x | 0 s |
| buzzsaw | gunCarBig | 1500 | 0/4/0 | - | 100% | 4 s | 0x | 1 s |
| buzzsaw | gunCarBig | 3000 | 0/4/0 | - | 100% | 6 s | 0x | 0 s |
| buzzsaw | gunWalkerBig | cloaked | 4/0/0 | 100% | - | 4 s | 0x | 9 s |
| buzzsaw | gunWalkerBig | 350 | 0/4/0 | - | 100% | - | - | - |
| buzzsaw | gunWalkerBig | 700 | 0/4/0 | - | 100% | - | - | - |
| buzzsaw | gunWalkerBig | 1500 | 0/4/0 | - | 100% | - | - | - |
| buzzsaw | gunWalkerBig | 3000 | 0/4/0 | - | 100% | - | - | - |

**The two "left" columns say nothing this time.** A kill now repairs the winner completely, so they show 100% nearly everywhere.

| after the first hit | hits | came back | seconds on its enemy | never hit at all |
|---|---|---|---|---|
| Buzzsaw, good, blade 30 | 8% of the time | 1.7 times | 3.4 | 17 of 40 |
| Buzzsaw, good, blade 36 | 9% | 1.9 | 3.5 | 19 of 40 |
| Buzzsaw, medium | 2% | 0.6 | 1.4 | 5 of 16 |
| Gorilla, good | 8% | 3.3 | 2.3 | 3 of 40 |
| Gorilla, medium | 6% | 3.0 | 2.5 | 0 of 16 |

## Errors

Two red ones of the game, none of the bots, blades or fists: `MechAssembly:166` and `:228: The mech has no root`, at 04:03:42 and 04:10:08 UTC. Both come from `MechHealth.repair`, called at line 323 (the full repair after a kill). The test removes both mechs as soon as a duel ends, so the winner is probably gone when its repair starts. I didn't check whether that can happen in a match. No error about the missing arena.

## Pictures

- `gorilla-fight.jpg`, `buzzsaw-fight.jpg`: nothing sticks out and no part hangs loose. The Gorilla's arm reaches the car when it punches. I saw no shaking, but from single pictures, about two a second, not from a video.
- `cloak-front.jpg`, `cloak-above.jpg`: see below.

## Dry run of the cloak swap

`tmp/cloaks-swap` (`f8afc6fe`) in a local copy with the code of `tmp/everything` (`95f3507b`), nothing saved:

```
CLOAK before: 783 models, 5592 meshes, 19230 descendants
Built 18, failed 0:
CLOAK after: 801 models, 5694 meshes, 19558 descendants
CLOAK ok: 18 of 18 models
second swap: CataclysmCloak has a model already, stop and report
CLOAK undone: 783 models, 5592 meshes, 19230 descendants
```

18 models and 102 meshes more, and after the undo the same counts as before. For the second swap I ran only its first part, up to the check that stops it.

`ExtinctionCloak` (left) and `ExtinctionCloakFull` (right) have all 6 meshes each, with the two new ones from today. Nothing is missing or in the wrong place. The black figure with the green edge inside is meant to be black: `docs/models/cloaks-game.jpg` shows the same. The green mist and the dark trail are missing in these pictures because the game's code makes them, and that doesn't run in edit mode.

## What I changed

Nothing in the game or in the duels. For the pictures I moved the camera and the player's streaming focus, and I hid the screens on the client.
