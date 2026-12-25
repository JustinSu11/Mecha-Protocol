# Tenth turn: weaker blades on a wide floor

Local copy of `aed543b4`, normal speed, all 102 duels in 699 s. Checked first: a Junk blade deals 24, a Junk punch 128. **Nobody left the floor and there were no red errors on the server.** Raw lines: `duels-normal.txt`; `python stats.py duels-normal.txt` makes the tables.

## Result

**Melee and guns are close to even with the best pilots: melee won 34 of 64.** With medium pilots it won 9 of 32. The ninth turn had 55 of 64 and 26 of 32.

| won/lost/nobody | cloaked | 350 studs | 700 | 1500 | all |
|---|---|---|---|---|---|
| Buzzsaw, good | 6/2/0 | 7/1/0 | 4/4/0 | 3/4/1 | **20/11/1** |
| Buzzsaw, medium | 2/2/0 | 1/3/0 | 0/4/0 | 2/2/0 | **5/11/0** |
| Gorilla, good | 8/0/0 | 5/3/0 | 1/7/0 | 0/8/0 | **14/18/0** |
| Gorilla, medium | 2/2/0 | 2/2/0 | 0/2/2 | 0/3/1 | **4/9/3** |

The test's own tally: Buzzsaw 20 of 32 with a blade damage of 24, which is 63% and inside 45 to 78%. So no second round started.

**The simulation fits now.** Wins it expects over the same duels, and wins in Studio:

| | simulation | Studio |
|---|---|---|
| Buzzsaw, good | 21.8 of 32 | 20 |
| Gorilla, good | 12.7 of 32 | 14 |
| Buzzsaw, medium | 7.7 of 16 | 5 |
| Gorilla, medium | 3.4 of 16 | 4 |

Single cells have only 4 duels (good) or 2 (medium), so they can be off by luck.

## Tables

**good**

| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost |
|---|---|---|---|---|---|
| buzzsaw | gunCarBig | cloaked | 3/1/0 | 91% | 26% |
| buzzsaw | gunCarBig | 350 | 4/0/0 | 72% | - |
| buzzsaw | gunCarBig | 700 | 2/2/0 | 73% | 50% |
| buzzsaw | gunCarBig | 1500 | 1/2/1 | 65% | 95% |
| buzzsaw | gunWalkerBig | cloaked | 3/1/0 | 88% | 62% |
| buzzsaw | gunWalkerBig | 350 | 3/1/0 | 66% | 26% |
| buzzsaw | gunWalkerBig | 700 | 2/2/0 | 68% | 46% |
| buzzsaw | gunWalkerBig | 1500 | 2/2/0 | 68% | 59% |
| gorilla | gunCar | cloaked | 4/0/0 | 90% | - |
| gorilla | gunCar | 350 | 3/1/0 | 83% | 100% |
| gorilla | gunCar | 700 | 0/4/0 | - | 100% |
| gorilla | gunCar | 1500 | 0/4/0 | - | 100% |
| gorilla | gunWalker | cloaked | 4/0/0 | 85% | - |
| gorilla | gunWalker | 350 | 2/2/0 | 76% | 99% |
| gorilla | gunWalker | 700 | 1/3/0 | 63% | 85% |
| gorilla | gunWalker | 1500 | 0/4/0 | - | 90% |

**medium**

| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost |
|---|---|---|---|---|---|
| buzzsaw | gunCarBig | cloaked | 2/0/0 | 93% | - |
| buzzsaw | gunCarBig | 350 | 1/1/0 | 63% | 30% |
| buzzsaw | gunCarBig | 700 | 0/2/0 | - | 30% |
| buzzsaw | gunCarBig | 1500 | 2/0/0 | 49% | - |
| buzzsaw | gunWalkerBig | cloaked | 0/2/0 | - | 49% |
| buzzsaw | gunWalkerBig | 350 | 0/2/0 | - | 47% |
| buzzsaw | gunWalkerBig | 700 | 0/2/0 | - | 53% |
| buzzsaw | gunWalkerBig | 1500 | 0/2/0 | - | 70% |
| gorilla | gunCar | cloaked | 2/0/0 | 87% | - |
| gorilla | gunCar | 350 | 1/1/0 | 84% | 59% |
| gorilla | gunCar | 700 | 0/2/0 | - | 96% |
| gorilla | gunCar | 1500 | 0/2/0 | - | 100% |
| gorilla | gunWalker | cloaked | 0/2/0 | - | 59% |
| gorilla | gunWalker | 350 | 1/1/0 | 81% | 79% |
| gorilla | gunWalker | 700 | 0/0/2 | - | - |
| gorilla | gunWalker | 1500 | 0/1/1 | - | 95% |

**small-700, against `guns` (800 Power)**

| | won/lost/nobody | seconds from first hit to the end | left when it won |
|---|---|---|---|
| buzzsaw | 3/0/0 | 4.9, 15.4, 27.7 | 76% |
| gorilla | 1/2/0 | 19.6, 18.4, 12.3 | 62% |

## Also seen

- In 13 duels melee never hit once: 12 with the Gorilla (9 good, 3 medium), 1 with Buzzsaw (good-1500 against `gunCarBig`, run 4). From 700 and 1500 studs the good Gorilla won 1 of 16.
- 4 duels ran out of time after 100 s: Buzzsaw once, the medium Gorilla three times.
- After the first hit, Buzzsaw's blades hit 44% of the time with the good pilot and 29% with the medium one. The Gorilla: 16% and 7%.
- Median length: Buzzsaw 35 s (good) and 46 s (medium), the Gorilla 23 and 39 s.

Nothing in the game or in the test was changed, except that the 18 models of the cloaking parts were copied in.
