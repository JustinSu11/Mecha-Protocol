# Twelfth turn: Buzzsaw with the fix

Local copy of `17cf7f0b`, normal speed. Checked first: 59 duels, a blade cuts for 30 and reaches 7.5, a wheel drives 275. Then the 40 duels with the best pilot again by themselves with a blade of 25; 598 s in all. **Nobody left the floor, and no red errors: `The mech has no root` didn't come back.** Raw lines: `duels-normal.txt`; `python stats.py duels-normal.txt` makes the tables.

## Result

**The fix works, and now Buzzsaw is too strong: 36 of 40 with the best pilot, 14 of 16 with the medium one. A blade of 25 instead of 30 changes nothing: 37 of 40.**

| won/lost/nobody | cloaked | 350 studs | 700 | 1500 | 3000 | all |
|---|---|---|---|---|---|---|
| Good, blade 30 | 7/1/0 | 8/0/0 | 6/2/0 | 7/1/0 | 8/0/0 | **36/4/0** |
| Good, blade 25 | 7/0/1 | 7/1/0 | 7/1/0 | 8/0/0 | 8/0/0 | **37/2/1** |
| Medium, blade 30 | 3/0/1 | 4/0/0 | 3/1/0 | 4/0/0 | - | **14/1/1** |

The simulation expects 22.1 of 40 for the good pilot and 7.6 of 16 for the medium one.

| Buzzsaw, good | turn 10 | turn 11 | now, 30 | now, 25 |
|---|---|---|---|---|
| Blade damage and reach | 24, 3 studs | 30, 3 studs | 30, 7.5 studs | 25, 7.5 studs |
| Won | 20 of 32 | 2 of 40 | 36 of 40 | 37 of 40 |
| Hits, share of the time after the first | 44% | 8% | 42% | 45% |
| Damage a second while it hits | 487 | 640 | 692 | 571 |
| Damage a second, from the first hit to the end | 212 | 52 | 289 | 258 |
| Median length of a duel | 35 s | 31 s | 25 s | 28 s |

- With 25 it still deals more a second than in turn 10, where it won 63%. So 25 isn't low enough, but these two rounds don't say which number is.
- The steering and the longer reach came together, so this test can't say how much each of them does.

## Tables

**good**

| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost | first hit after | came back | seconds of hits |
|---|---|---|---|---|---|---|---|---|
| buzzsaw | gunCarBig | cloaked | 4/0/0 | 100% | - | 4 s | 4x | 13 s |
| buzzsaw | gunCarBig | 350 | 4/0/0 | 100% | - | 2 s | 2x | 11 s |
| buzzsaw | gunCarBig | 700 | 3/1/0 | 100% | 100% | 4 s | 4x | 10 s |
| buzzsaw | gunCarBig | 1500 | 4/0/0 | 100% | - | 4 s | 1x | 11 s |
| buzzsaw | gunCarBig | 3000 | 4/0/0 | 100% | - | 6 s | 3x | 11 s |
| buzzsaw | gunWalkerBig | cloaked | 3/1/0 | 100% | 100% | 4 s | 0x | 8 s |
| buzzsaw | gunWalkerBig | 350 | 4/0/0 | 100% | - | 2 s | 3x | 11 s |
| buzzsaw | gunWalkerBig | 700 | 3/1/0 | 100% | 100% | 2 s | 2x | 9 s |
| buzzsaw | gunWalkerBig | 1500 | 3/1/0 | 100% | 100% | 4 s | 2x | 10 s |
| buzzsaw | gunWalkerBig | 3000 | 4/0/0 | 100% | - | 6 s | 3x | 10 s |

**medium**

| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost | first hit after | came back | seconds of hits |
|---|---|---|---|---|---|---|---|---|
| buzzsaw | gunCarBig | cloaked | 1/0/1 | 100% | - | 4 s | 10x | 9 s |
| buzzsaw | gunCarBig | 350 | 2/0/0 | 100% | - | 2 s | 6x | 11 s |
| buzzsaw | gunCarBig | 700 | 2/0/0 | 100% | - | 4 s | 8x | 11 s |
| buzzsaw | gunCarBig | 1500 | 2/0/0 | 100% | - | 4 s | 6x | 10 s |
| buzzsaw | gunWalkerBig | cloaked | 2/0/0 | 100% | - | 4 s | 3x | 7 s |
| buzzsaw | gunWalkerBig | 350 | 2/0/0 | 100% | - | 2 s | 5x | 8 s |
| buzzsaw | gunWalkerBig | 700 | 1/1/0 | 100% | 100% | 2 s | 4x | 7 s |
| buzzsaw | gunWalkerBig | 1500 | 2/0/0 | 100% | - | 4 s | 6x | 9 s |

**small-700, against `guns` (800 Power)**

| | won/lost/nobody | seconds from first hit to the end | left when it won |
|---|---|---|---|
| buzzsaw | 3/0/0 | 4.1, 3.1, 7.0 | 100% |

**Second round, good**

| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost | first hit after | came back | seconds of hits |
|---|---|---|---|---|---|---|---|---|
| buzzsaw | gunCarBig | cloaked | 3/0/1 | 100% | - | 4 s | 3x | 14 s |
| buzzsaw | gunCarBig | 350 | 4/0/0 | 100% | - | 2 s | 2x | 14 s |
| buzzsaw | gunCarBig | 700 | 4/0/0 | 100% | - | 4 s | 2x | 14 s |
| buzzsaw | gunCarBig | 1500 | 4/0/0 | 100% | - | 4 s | 2x | 12 s |
| buzzsaw | gunCarBig | 3000 | 4/0/0 | 100% | - | 6 s | 6x | 14 s |
| buzzsaw | gunWalkerBig | cloaked | 4/0/0 | 100% | - | 4 s | 1x | 10 s |
| buzzsaw | gunWalkerBig | 350 | 3/1/0 | 100% | 100% | 2 s | 3x | 13 s |
| buzzsaw | gunWalkerBig | 700 | 3/1/0 | 100% | 100% | 2 s | 2x | 12 s |
| buzzsaw | gunWalkerBig | 1500 | 4/0/0 | 100% | - | 4 s | 2x | 11 s |
| buzzsaw | gunWalkerBig | 3000 | 4/0/0 | 100% | - | 6 s | 4x | 15 s |

The two "left" columns say nothing, because a kill repairs the winner completely.

| after the first hit | hits | came back | seconds on its enemy | never hit at all |
|---|---|---|---|---|
| Good, blade 30 | 42% of the time | 2.9 times | 10.3 | 0 of 40 |
| Good, blade 25 | 45% | 3.1 | 12.7 | 0 of 40 |
| Medium, blade 30 | 26% | 5.9 | 8.9 | 0 of 16 |

## How it drives

Seen from above in one duel, 24 pictures in 8 seconds: it cuts, drives past, turns in one loop, comes back and cuts until the car is gone. No shaking and no endless circling in those pictures. `buzzsaw-above.jpg` is the moment it comes back. Its nose is 4° up while it turns, against 12° last turn, and its circle has a radius of about 212 studs, against 247.

## What I changed

Nothing in the game or in the duels. For the pictures I moved the camera and the player's streaming focus, and I hid the screens on the client.
