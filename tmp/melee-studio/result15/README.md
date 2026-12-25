# Fifteenth turn: melee without the sprint

Local copy of `89c5adc2`, normal speed, with the thrusters firing by themselves and the steering fix for a mech that lost them on one side. Checked first: 56 duels, a blade cuts for 22 and reaches 7.5, a punch deals 150, a wheel drives 275, the best bot steers 0.22 s late. The first 56 duels took 459 s. Both mechs were between 35 and 65%, so the 40 extra ones ran with the same damage. 95 of the 96 ran before the window had to close; the missing one is Gorilla against the walker. **Nobody left the floor and there were no red errors.** Raw lines: `duels-normal.txt`; `python stats.py duels-normal.txt` makes the tables.

## Result

**Both are at the goal of 40 to 62% without the sprint: Buzzsaw won 20 of 40 (50%) and Gorilla 21 of 39 (54%) with the best bots.**

| | won/lost/nobody | won | simulation | before, in Studio |
|---|---|---|---|---|
| Buzzsaw, best bots, 22 | 20/17/3 | 50% | 68% | 33 of 60 (55%) |
| Gorilla, best bots, 150 | 21/17/1 | 54% | 60% | 17 of 40 (42%) |
| Buzzsaw, medium | 4/2/2 | 50% | - | 8 of 16 |
| Gorilla, medium | 3/4/1 | 38% | - | - |

With 40 duels the true share is probably within about 15 points of these numbers, so neither change is proven.

- **Gorilla's average hides two very different fights:** it won 15 of 19 against the walker, but 6 of 20 against the car.
- **Buzzsaw from cloak won 8 of 8.** Together with last turn it lost none of 20. From 350 studs it won 2 of 8.

## Tables

| | duels | won/lost/nobody | won | hits, share of the time after the first | came back | seconds of hits | damage a second after the first hit | never hit | median length |
|---|---|---|---|---|---|---|---|---|---|
| buzzsaw good-22 | 40 | 20/17/3 | 50% | 33% | 3.8 | 12.2 | 152 | 0 | 38 s |
| buzzsaw medium-22 | 8 | 4/2/2 | 50% | 19% | 5.5 | 10.6 | 101 | 0 | 60 s |
| gorilla good-150 | 39 | 21/17/1 | 54% | 8% | 4.5 | 2.5 | 98 | 3 | 29 s |
| gorilla medium-150 | 8 | 3/4/1 | 38% | 4% | 5.4 | 2.4 | 48 | 0 | 64 s |

| | enemy | cloaked | 350 studs | 700 | 1500 | 3000 | all |
|---|---|---|---|---|---|---|---|
| buzzsaw good-22 | gunCarBig | 4/0/0 | 1/3/0 | 1/3/0 | 0/1/3 | 2/2/0 | 8/9/3 |
| buzzsaw good-22 | gunWalkerBig | 4/0/0 | 1/3/0 | 3/1/0 | 2/2/0 | 2/2/0 | 12/8/0 |
| buzzsaw good-22 | both | 8/0/0 | 2/6/0 | 4/4/0 | 2/3/3 | 4/4/0 | 20/17/3 |
| buzzsaw medium-22 | gunCarBig | 0/0/1 | 0/0/1 | 0/1/0 | 1/0/0 | - | 1/1/2 |
| buzzsaw medium-22 | gunWalkerBig | 1/0/0 | 0/1/0 | 1/0/0 | 1/0/0 | - | 3/1/0 |
| buzzsaw medium-22 | both | 1/0/1 | 0/1/1 | 1/1/0 | 2/0/0 | - | 4/2/2 |
| gorilla good-150 | gunCar | 3/1/0 | 1/3/0 | 1/3/0 | 1/3/0 | 0/3/1 | 6/13/1 |
| gorilla good-150 | gunWalker | 2/1/0 | 3/1/0 | 4/0/0 | 3/1/0 | 3/1/0 | 15/4/0 |
| gorilla good-150 | both | 5/2/0 | 4/4/0 | 5/3/0 | 4/4/0 | 3/4/1 | 21/17/1 |
| gorilla medium-150 | gunCar | 1/0/0 | 0/1/0 | 0/1/0 | 0/1/0 | - | 1/3/0 |
| gorilla medium-150 | gunWalker | 1/0/0 | 1/0/0 | 0/0/1 | 0/1/0 | - | 2/1/1 |
| gorilla medium-150 | both | 2/0/0 | 1/1/0 | 0/1/1 | 0/2/0 | - | 3/4/1 |

FELL 0 []

## The flames

`buzzsaw-drives.jpg` and `gorilla-runs.jpg`: the flames burn while they go at their enemy. `gorilla-stands.jpg`: they are out while it stands (it had lost both legs). Four times a second I also counted the lit thrusters of the mechs near the camera:

| | going ahead fast | standing (under 15 studs a second) |
|---|---|---|
| Buzzsaw | 60 of 60 lit | not seen |
| Gorilla | 232 of 235 lit | 3 of 30 lit |
| Mechs with guns | 10 of 11 lit | 2 of 12 lit |

The few that don't fit are probably moments of starting and stopping; I didn't look at them one by one.

## What I changed

Nothing in the game or in the duels. For the pictures I moved the camera and the player's streaming focus, and hid the screens on the client. The window ran minimized; I measured 60 steps a second at the start.
