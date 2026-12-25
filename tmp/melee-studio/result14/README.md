# Fourteenth turn: Buzzsaw with 22 damage

Local copy of `bdcec2a7`, normal speed. Checked first: 64 duels, a blade cuts for 22 and reaches 7.5, a wheel drives 275, the best bot steers 0.22 s late. The first 64 duels took 539 s, then the 20 extra ones ran with 22 again, because the first 40 were 22 won (55%). All 84 ran. **Nobody left the floor and there were no red errors.** Raw lines: `duels-normal.txt`; `python stats.py duels-normal.txt` makes the tables.

## Result

**With 22 damage Buzzsaw is close to the goal of about half: it won 33 of 60 with the best bots (55%).** The simulation expected 57%. With 60 duels the true share is probably between 42 and 67%.

| | won/lost/nobody | won | simulation | damage a second after the first hit |
|---|---|---|---|---|
| Best bots, 22 | 33/22/5 | 55% | 57% | 136 |
| Medium bots, 22 | 8/5/3 | 50% | 30 to 40% | 125 |
| `match`, 22 | 4/4/0 | 50% | - | 71 |
| Last turn: best bots, 30, 0.22 s | 17/1/2 | 85% | - | 170 |

- The half is an average of very different starts. Cloaked it lost none of 12. From 350 studs against the walker it won 1 of 6. Each of these cells has only 6 duels.
- The five duels that nobody won were all against the car.
- `match`: it won all 4 against `starter` and `botOne` and lost all 4 against `guns` and `botTwo`. `starter` is still gone 4 to 5 seconds after the first hit, as with 30.

## Tables

| | duels | won/lost/nobody | won | hits, share of the time after the first | came back | seconds of hits | damage a second after the first hit | never hit | median length |
|---|---|---|---|---|---|---|---|---|---|
| good-22 | 60 | 33/22/5 | 55% | 26% | 6.6 | 11.8 | 136 | 0 | 44 s |
| medium | 16 | 8/5/3 | 50% | 22% | 7.5 | 11.5 | 125 | 0 | 47 s |
| match | 8 | 4/4/0 | 50% | 11% | 1.4 | 2.5 | 71 | 0 | 19 s |

| | enemy | cloaked | 350 studs | 700 | 1500 | 3000 | all |
|---|---|---|---|---|---|---|---|
| good-22 | gunCarBig | 3/0/3 | 3/1/2 | 4/2/0 | 4/2/0 | 3/3/0 | 17/8/5 |
| good-22 | gunWalkerBig | 6/0/0 | 1/5/0 | 3/3/0 | 4/2/0 | 2/4/0 | 16/14/0 |
| good-22 | both | 9/0/3 | 4/6/2 | 7/5/0 | 8/4/0 | 5/7/0 | 33/22/5 |
| medium | gunCarBig | 1/0/1 | 2/0/0 | 2/0/0 | 0/1/1 | - | 5/1/2 |
| medium | gunWalkerBig | 2/0/0 | 1/1/0 | 0/2/0 | 0/1/1 | - | 3/4/1 |
| medium | both | 3/0/1 | 3/1/0 | 2/2/0 | 0/2/2 | - | 8/5/3 |

| match, against | 700 studs | 1500 | all | seconds from the first hit to the end |
|---|---|---|---|---|
| starter | 1/0/0 | 1/0/0 | 2/0/0 | 4.6 (WON), 4.1 (WON) |
| guns | 0/1/0 | 0/1/0 | 0/2/0 | 15.0 (lost), 16.8 (lost) |
| botOne | 1/0/0 | 1/0/0 | 2/0/0 | 5.9 (WON), 84.5 (WON) |
| botTwo | 0/1/0 | 0/1/0 | 0/2/0 | 16.2 (lost), 37.6 (lost) |

FELL 0 []

## What I changed

Nothing in the game or in the duels. The window ran minimized; I measured 60 steps a second at the start.
