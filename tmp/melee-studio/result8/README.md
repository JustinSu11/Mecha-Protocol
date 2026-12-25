# Eighth turn: melee against guns with the same Power

Local copies, commits in `commits.txt`: normal `1ba8ab2`, fast `2bc6609`. Normal speed: all 80 duels. Fast speed: 51 of 80, then my time was up. No errors on the server. Punch 80. Raw lines: `duels-normal.txt`, `duels-fast.txt`; `python stats.py duels-normal.txt` makes the tables.

## Result

**With the same Power, guns beat melee clearly.** Won / lost / nobody against `gunCar` and `gunWalker` together:

| | normal, medium | normal, good | fast, medium | fast, good |
|---|---|---|---|---|
| Buzzsaw | 0/8/0 | 1/7/0 | 2/4/0 | 0/6/0 |
| Buzzsaw, cloaked | 1/7/0 | 3/5/0 | 1/5/0 | 4/2/0 |
| Gorilla | 0/7/1 | 0/8/0 | 0/4/1 | 1/4/0 |
| Gorilla, cloaked | 1/7/0 | 2/6/0 | 0/2/2 | 1/3/1 |
| all | 2/29/1 | 6/26/0 | 3/15/3 | 6/15/1 |

Normal: melee won 8 of 64. Fast: 9 of 43. With the cloak 13 of 53, without it 4 of 54. The guns mostly had more than half of their mech left. Each pairing ran at most 4 times, so single cells mean little; the totals are clear.

Against `full`, which has much more Power, the good Gorilla does well: at normal speed it takes its gun off after 18 to 28 s in all 8 duels, wins 4 and never loses. The other 4 run out of time with `full` disarmed and 26 to 37% of it left. Buzzsaw won 1 of 8 there.

## Normal speed

**medium**

| | enemy | won/lost/nobody | left when it won | left of the enemy when it lost | hits | left at first hit |
|---|---|---|---|---|---|---|
| buzzsaw | gunCar | 0/4/0 | - | 65% | 25% | 84% |
| buzzsaw | gunWalker | 0/4/0 | - | 87% | 19% | 99% |
| buzzsawCloak | gunCar | 1/3/0 | 85% | 49% | 17% | 100% |
| buzzsawCloak | gunWalker | 0/4/0 | - | 81% | 21% | 100% |
| gorilla | gunCar | 0/3/1 | - | 76% | 6% | 85% |
| gorilla | gunWalker | 0/4/0 | - | 93% | 5% | 88% |
| gorillaCloak | gunCar | 1/3/0 | 81% | 94% | 4% | 100% |
| gorillaCloak | gunWalker | 0/4/0 | - | 85% | 5% | 100% |

**good**

| | enemy | won/lost/nobody | left when it won | left of the enemy when it lost | hits | left at first hit |
|---|---|---|---|---|---|---|
| buzzsaw | gunCar | 1/3/0 | 37% | 85% | 54% | 58% |
| buzzsaw | gunWalker | 0/4/0 | - | 96% | 31% | 76% |
| buzzsaw | full | 0/4/0 | - | 49% | 34% | 94% |
| buzzsawCloak | gunCar | 1/3/0 | 64% | 58% | 22% | 100% |
| buzzsawCloak | gunWalker | 2/2/0 | 77% | 78% | 30% | 100% |
| buzzsawCloak | full | 1/3/0 | 76% | 60% | 50% | 100% |
| gorilla | gunCar | 0/4/0 | - | 92% | 7% | 85% |
| gorilla | gunWalker | 0/4/0 | - | 84% | 12% | 85% |
| gorilla | full | 3/0/1 | 71% | - | 19% | 91% |
| gorillaCloak | gunCar | 0/4/0 | - | 87% | 4% | 100% |
| gorillaCloak | gunWalker | 2/2/0 | 58% | 55% | 14% | 100% |
| gorillaCloak | full | 1/0/3 | 74% | - | 18% | 100% |

## Fast speed (51 of 80)

**medium**

| | enemy | won/lost/nobody | left when it won | left of the enemy when it lost | hits | left at first hit |
|---|---|---|---|---|---|---|
| buzzsaw | gunCar | 2/1/0 | 69% | 79% | 18% | 100% |
| buzzsaw | gunWalker | 0/3/0 | - | 92% | 10% | 100% |
| buzzsawCloak | gunCar | 0/3/0 | - | 72% | 6% | 100% |
| buzzsawCloak | gunWalker | 1/2/0 | 85% | 92% | 10% | 100% |
| gorilla | gunCar | 0/2/1 | - | 58% | 5% | 99% |
| gorilla | gunWalker | 0/2/0 | - | 93% | 4% | 99% |
| gorillaCloak | gunCar | 0/0/2 | - | - | 6% | 99% |
| gorillaCloak | gunWalker | 0/2/0 | - | 85% | 8% | 100% |

**good**

| | enemy | won/lost/nobody | left when it won | left of the enemy when it lost | hits | left at first hit |
|---|---|---|---|---|---|---|
| buzzsaw | gunCar | 0/3/0 | - | 35% | 22% | 95% |
| buzzsaw | gunWalker | 0/3/0 | - | 56% | 16% | 99% |
| buzzsaw | full | 0/2/0 | - | 87% | 38% | 78% |
| buzzsawCloak | gunCar | 2/1/0 | 85% | 71% | 10% | 100% |
| buzzsawCloak | gunWalker | 2/1/0 | 52% | 93% | 30% | 100% |
| buzzsawCloak | full | 1/1/0 | 55% | 68% | 50% | 100% |
| gorilla | gunCar | 1/2/0 | 46% | 77% | 8% | 90% |
| gorilla | gunWalker | 0/2/0 | - | 95% | 3% | 95% |
| gorilla | full | 1/0/1 | 84% | - | 15% | 99% |
| gorillaCloak | gunCar | 1/1/1 | 87% | 54% | 5% | 98% |
| gorillaCloak | gunWalker | 0/2/0 | - | 87% | 5% | 98% |
| gorillaCloak | full | 2/0/0 | 65% | - | 21% | 97% |

"hits" is the share of the time after the first hit in which it hits, all duels of the cell together. "left at first hit" is the median of the melee mech.

## What happens

- **They get there alive.** At the first hit the median melee mech still has 58 to 100% of itself, mostly over 80%. So the way in isn't where they lose.
- **Then they hit too little.** Against the gun mechs Gorilla hits in 3 to 14% of the time after its first hit, Buzzsaw in 6 to 54%.
- **Five good ones at normal speed never hit at all** and lost after 21 to 28 s: Buzzsaw 4 times (`gunCar` run 4, `gunWalker` runs 2 and 3, `full` run 3), Gorilla once (`gunCar` run 2). At fast speed nobody.

Duels of more than 80 s:

- **Against `full`:** `full` is without its gun after 18 to 28 s at normal speed, and Gorilla needs the rest of the time to punch the big mech apart.
- **Legs shot off:** Gorilla `gunCar` medium run 3 and cloaked `gunWalker` medium run 2 at normal speed, Gorilla `gunCar` medium run 3 and cloaked `gunCar` good run 2 at fast speed. It lies there 300 to 900 studs away while the enemy drives around with its last guns.
- **Can't catch it:** cloaked Gorilla against `gunCar`, fast, medium runs 1 and 2 and good run 1. `gunCar` has a top speed of 275, Gorilla of 205. In the medium ones the car has no guns left and just drives round it.

## The gun mechs

`gunCar.jpg`, `gunCar-side.jpg`, `gunWalker.jpg`. All four guns of both point straight forward (checked on the parts too), they fire, and nothing sticks out in a strange place. `gunWalker` shows its shoulders with two guns on each side.

## Changed by me

Nothing in the game, the builds or the test script. The camera for the pictures ran only in the playtest.
