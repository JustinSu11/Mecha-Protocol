# Fourth turn: bots that aim at what is left, and Hollow Shroud's smoke

Local copies only, nothing uploaded, the shared place not opened. No errors on the server or the client in the duels. All 80 duels count; nobody left a floor.
Every line: `duels-fast.txt`, `duels-normal.txt`. Code versions: `commits.txt`.

## Duels

**Fast**

| Mech | Won / lost / nobody | Third turn | First hit | Won, after its first hit (median, range) | Longest time without a hit (median, most) | Stood still in such times, 10 duels together | Over 250 studs away, 10 duels together | Energy under 10 |
|---|---|---|---|---|---|---|---|---|
| Buzzsaw | 8 / 2 / 0 | 6/2/2 | 4.2 to 4.9 s | 16.1 s, 3.5 to 61.6 | 2.9 s, 13.8 | 3 s | 7 s | 1 of 10 |
| Buzzsaw, cloaked | 7 / 2 / 1 | 7/2/1 | 4.5 to 4.7 s | 4.6 s, 1.1 to 50.4 | 3.9 s, 94.9 | 13 s | 13 s | 3 of 10 |
| Gorilla | 4 / 6 / 0 | 4/5/1 | 3.9 to 4.4 s, once 13.2 | 16.9 s, 14.7 to 26.7 | 6.1 s, 22.6 | 19 s | 43 s | 1 of 10 |
| Gorilla, cloaked | 3 / 7 / 0 | 5/3/2 | 4.4 to 4.6 s | 15.6 s, 15.0 to 25.8 | 5.7 s, 42.2 | 27 s | 54 s | 1 of 10 |

**Normal**

| Mech | Won / lost / nobody | Third turn | First hit | Won, after its first hit (median, range) | Longest time without a hit (median, most) | Stood still in such times, 10 duels together | Over 250 studs away, 10 duels together | Energy under 10 |
|---|---|---|---|---|---|---|---|---|
| Buzzsaw | 5 / 4 / 1 | 8/2/0 | 10.1 to 10.8 s | 8.4 s, 3.1 to 18.6 | 4.6 s, 86.3 | 3 s | 0 s | 1 of 10 |
| Buzzsaw, cloaked | 8 / 2 / 0 | 9/1/0 | 10.7 to 11.1 s | 3.7 s, 1.7 to 44.1 | 0.0 s, 8.8 | 1 s | 0 s | 2 of 10 |
| Gorilla | 1 / 9 / 0 | 4/6/0 | 10.9 to 29.0 s, 4 of 10 after 14 s | 13.1 s, one win | 5.8 s, 18.0 | 17 s | 0 s | 0 of 10 |
| Gorilla, cloaked | 7 / 3 / 0 | 6/4/0 | 11.6 to 11.9 s | 14.4 s, 12.1 to 25.2 | 3.8 s, 8.4 | 7 s | 0 s | 7 of 10 |

**Wins by enemy, both speeds** (third turn in brackets)

| Mech | guns | lopsided | starter | full | all |
|---|---|---|---|---|---|
| Buzzsaw | 4 of 6 (3) | 3 of 4 (3) | 3 of 4 (4) | 3 of 6 (4) | 13 of 20 (14) |
| Buzzsaw, cloaked | 5 of 6 (6) | 3 of 4 (1) | 4 of 4 (4) | 3 of 6 (5) | 15 of 20 (16) |
| Gorilla | 1 of 6 (2) | 2 of 4 (2) | 2 of 4 (4) | 0 of 6 (0) | 5 of 20 (8) |
| Gorilla, cloaked | 3 of 6 (5) | 4 of 4 (1) | 3 of 4 (4) | 0 of 6 (1) | 10 of 20 (11) |

43 wins of 80, 49 in the third turn. With 2 or 3 runs per pairing, one or two wins more or less can be chance, so I wouldn't call it worse. It isn't better overall either.

- **Better:** `lopsided` together 12 of 16, before 7 of 16. More than 15 s without a hit: 10 duels, before 15. Standing still in such times: 90 s in all 80 duels, before 454 s. Buzzsaw against `guns`, fast: 2 of 3, before 1 of 3, and no circling at high speed any more.
- **Not better:** Gorilla against `full`: 0 of 12, with and without the cloak. It is taken apart in 28 to 78 s after its first hit, and `full` still has 54% to 84% of itself.
- **Gorilla without the cloak at normal speed** won 1 of 10. In 4 duels it hit first after 14 to 29 s, with 75% to 89% of itself left. I didn't see why it needed so long.

## More than 15 s without a hit: 10 of 80 duels

1. **Buzzsaw circles its enemy for good** (`gap-normal-buzzsaw-circles.jpg`, `-2.jpg`). Three duels, both can drive, no win in any:
   - normal, `starter` run 1: 86 s, nobody won
   - normal, `lopsided` run 2: 55 s, lost. It began with all 8 blades and 4 wheels
   - fast, cloaked, `lopsided` run 1: 95 s, nobody won

   It drives 90 to 110 studs a second round an enemy that moves itself, 80 to 110 studs from its middle (60 to 95 in the fast one), with the closest blade 30 to 50 studs from the closest part. That distance hardly changes for a minute. My reading: at 110 studs a second it needs 55 studs to turn (your number), so the enemy stays inside its turning circle. 110 is also what the new slow-down gives in the fast version, so it can't break the circle.
   The new back-out doesn't start either: in `Bots.luau` the clock for "stuck" starts again whenever the bot has moved 8 studs and doesn't touch its enemy, and a circling one always has.
   There is no usable picture of the fast one: my camera looked past the mechs.
2. **Buzzsaw, cloaked, against `guns` without legs** (fast, run 3): 59 s, lost. It drives up and back on one line and stops with its closest blade 11 studs from the middle of the closest part. That was already so when `guns` had 4 parts left, lying on the floor. Probably the blades pass over it; I didn't measure the direction.
3. **Gorilla at the end of its strength** (`gap-fast-gorilla-starter.jpg`), 6 duels: 0 to 3 of its 4 fists left, and it drives or jumps past enemies that move at 200 studs a second in the fast version.

## Hollow Shroud (Extinction)

| Numbers | Pictures | What it looks like |
|---|---|---|
| As delivered: `wide` 2.2 and 3, green 0.9 wide, `clear` 0.4 | `ext-7-a`, `ext-7-b` | closed for the first time, nearly black at the sides and the back; softer and thicker than the approved picture, and at the front left more green haze than black |
| 1.6 and 2.1, green 0.7, `clear` 0.55 | `ext-7-try1-a`, `ext-7-try1-b` | slimmer, closer to the approved shape, but thin at the front left again |
| 2.8 and 2.8, green 0.9, `clear` 0.65 | `ext-7-try2-a`, `ext-7-try2-b` | more black haze, no clearer band, the front left still green |

**The delivered numbers are the closest.** Two things stay different from `docs/models/cloaks.jpg`: the band there is slim with a clear edge, and black at the front too. At the outer left and right the black ends in a straight vertical edge from some sides (`ext-7-b`, `ext-7-try2-b`), as if a flat strip were seen from its side.

## Changed by me

Nothing in the test's code. While it ran I added a logger and a camera in the open place, which the duels don't read. The two tries with the smoke were only in the open place.
