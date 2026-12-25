# Thirteenth turn: Buzzsaw with a pilot's reaction time

Local copy of `c3749c74`, normal speed. Checked first: 92 duels, a blade cuts for 30 and reaches 7.5, a wheel drives 275, the best bot steers 0.22 s late. All 92 ran, in 684 s. The 20 extra duels didn't start, because the test only adds them when less than 570 s have passed. **Nobody left the floor and there were no red errors.** Raw lines: `duels-normal.txt`; `python stats.py duels-normal.txt` makes the tables.

## Result

**The delay makes Buzzsaw weaker, but not enough: it won 46 of 60 with the best bots (77%), and the goal is about half. Which of the three delays hardly matters for the wins.**

| delay | won/lost/nobody | won | simulation |
|---|---|---|---|
| 0.16 s | 15/4/1 | 75% | 71% |
| 0.22 s | 17/1/2 | 85% | 47% |
| 0.28 s | 14/3/3 | 70% | 28% |
| medium bots | 12/1/3 | 75% | 34% |

- With 20 duels for each delay, 14, 15 and 17 wins are too close to tell apart. One duel is 5 points.
- The damage does fall with the delay: 199, 170 and 151 a second from the first hit to the end. Last turn, without any delay, it was 289, and it won 36 of 40.
- In turn 10 it was 212 a second, and Buzzsaw won 20 of 32. Now it wins more with less damage. This test doesn't say why. A lot changed since: speed, blade damage and reach, the steering, and the enemy car now gets the same delay as Buzzsaw.
- `match`, the smaller Buzzsaw that bots drive: 12 of 16. It wins every duel against `starter` and `botOne`, and half against `guns` and `botTwo`. Against `starter` a duel is over 5 to 7 seconds after the first hit.

## Tables

| | duels | won/lost/nobody | won | hits, share of the time after the first | came back | seconds of hits | damage a second after the first hit | never hit | median length |
|---|---|---|---|---|---|---|---|---|---|
| good-0.16 | 20 | 15/4/1 | 75% | 30% | 4.5 | 10.4 | 199 | 0 | 34 s |
| good-0.22 | 20 | 17/1/2 | 85% | 24% | 6.8 | 10.0 | 170 | 0 | 41 s |
| good-0.28 | 20 | 14/3/3 | 70% | 22% | 5.2 | 9.7 | 151 | 0 | 39 s |
| medium | 16 | 12/1/3 | 75% | 19% | 7.4 | 9.2 | 145 | 0 | 44 s |
| match | 16 | 12/4/0 | 75% | 21% | 1.1 | 2.1 | 167 | 0 | 11 s |

| | enemy | cloaked | 350 studs | 700 | 1500 | 3000 | all |
|---|---|---|---|---|---|---|---|
| good-0.16 | gunCarBig | 2/0/0 | 2/0/0 | 2/0/0 | 1/1/0 | 1/0/1 | 8/1/1 |
| good-0.16 | gunWalkerBig | 2/0/0 | 1/1/0 | 1/1/0 | 2/0/0 | 1/1/0 | 7/3/0 |
| good-0.16 | both | 4/0/0 | 3/1/0 | 3/1/0 | 3/1/0 | 2/1/1 | 15/4/1 |
| good-0.22 | gunCarBig | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 1/1/0 | 9/1/0 |
| good-0.22 | gunWalkerBig | 2/0/0 | 2/0/0 | 2/0/0 | 0/0/2 | 2/0/0 | 8/0/2 |
| good-0.22 | both | 4/0/0 | 4/0/0 | 4/0/0 | 2/0/2 | 3/1/0 | 17/1/2 |
| good-0.28 | gunCarBig | 1/0/1 | 0/1/1 | 2/0/0 | 1/0/1 | 1/1/0 | 5/2/3 |
| good-0.28 | gunWalkerBig | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | 1/1/0 | 9/1/0 |
| good-0.28 | both | 3/0/1 | 2/1/1 | 4/0/0 | 3/0/1 | 2/2/0 | 14/3/3 |
| medium | gunCarBig | 1/0/1 | 1/0/1 | 2/0/0 | 0/1/1 | - | 4/1/3 |
| medium | gunWalkerBig | 2/0/0 | 2/0/0 | 2/0/0 | 2/0/0 | - | 8/0/0 |
| medium | both | 3/0/1 | 3/0/1 | 4/0/0 | 2/1/1 | - | 12/1/3 |

| match, against | 700 studs | 1500 | all | seconds from the first hit to the end |
|---|---|---|---|---|
| starter | 2/0/0 | 2/0/0 | 4/0/0 | 4.8 (WON), 6.4 (WON), 5.3 (WON), 6.6 (WON) |
| guns | 1/1/0 | 1/1/0 | 2/2/0 | 15.9 (WON), 8.3 (WON), 14.2 (lost), 27.9 (lost) |
| botOne | 2/0/0 | 2/0/0 | 4/0/0 | 3.9 (WON), 9.5 (WON), 2.4 (WON), 10.5 (WON) |
| botTwo | 1/1/0 | 1/1/0 | 2/2/0 | 15.5 (WON), 13.3 (lost), 14.8 (lost), 3.3 (WON) |

FELL 0 []

## What I changed

Nothing in the game or in the duels. The window ran minimized; I measured 60 steps a second at the start.
