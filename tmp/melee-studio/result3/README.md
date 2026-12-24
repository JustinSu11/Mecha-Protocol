# Third turn: duels away from the arena, and Hollow Shroud's smoke

Local copies only, nothing uploaded, the shared place not opened. No errors on the server or the client in either run. All 80 duels count; nobody left a floor.
Every line: `duels-fast.txt`, `duels-normal.txt`. Code versions: `commits.txt`.

## Duels

"Second turn" is won/lost/nobody/left the floor, on the old floors over the arena.

**Fast**

| Mech | Won / lost / nobody | Second turn | First hit | Won, after its first hit (median, range) | Longest time without a hit (median, most) | Stood still in such times, 10 duels together | Over 250 studs away, 10 duels together | Energy under 10 |
|---|---|---|---|---|---|---|---|---|
| Buzzsaw | 6 / 2 / 2 | 5/5/0/0 | 4.0 to 4.6 s | 15.0 s, 2.8 to 32.6 | 6.7 s, 82.9 | 94 s | 28 s | 1 of 10 |
| Buzzsaw, cloaked | 7 / 2 / 1 | 6/2/2/0 | 4.5 to 4.7 s | 4.4 s, 1.6 to 23.0 | 0.7 s, 66.7 | 87 s | 13 s | 4 of 10 |
| Gorilla | 4 / 5 / 1 | 3/7/0/0 | 3.9 to 5.1 s | 31.2 s, 12.1 to 37.4 | 12.2 s, 61.8 | 72 s | 84 s | 0 of 10 |
| Gorilla, cloaked | 5 / 3 / 2 | 6/4/0/0 | 4.4 to 4.6 s | 27.1 s, 15.1 to 32.9 | 8.8 s, 48.5 | 135 s | 131 s | 2 of 10 |

**Normal**

| Mech | Won / lost / nobody | Second turn | First hit | Won, after its first hit (median, range) | Longest time without a hit (median, most) | Stood still in such times, 10 duels together | Over 250 studs away, 10 duels together | Energy under 10 |
|---|---|---|---|---|---|---|---|---|
| Buzzsaw | 8 / 2 / 0 | 6/1/2/1 | 10.0 to 10.7 s, once 45.8 | 12.2 s, 2.3 to 32.4 | 2.9 s, 25.4 | 18 s | 0 s | 0 of 10 |
| Buzzsaw, cloaked | 9 / 1 / 0 | 8/2/0/0 | 10.8 to 11.0 s | 4.3 s, 0.9 to 47.8 | 2.0 s, 34.0 | 13 s | 0 s | 3 of 10 |
| Gorilla | 4 / 6 / 0 | 4/5/0/1 | 10.9 to 16.4 s, once never | 19.4 s, 12.0 to 27.0 | 2.9 s, 12.5 | 12 s | 2 s | 0 of 10 |
| Gorilla, cloaked | 6 / 4 / 0 | 5/3/0/2 | 11.5 to 11.9 s | 19.4 s, 14.2 to 84.2 | 4.2 s, 36.4 | 24 s | 0 s | 9 of 10 |

**Wins by enemy, both speeds** (second turn in brackets)

| Mech | guns | lopsided | starter | full | all |
|---|---|---|---|---|---|
| Buzzsaw | 3 of 6 (3 of 6) | 3 of 4 (0 of 3) | 4 of 4 (4 of 4) | 4 of 6 (4 of 6) | 14 of 20 |
| Buzzsaw, cloaked | 6 of 6 (6 of 6) | 1 of 4 (0 of 4) | 4 of 4 (4 of 4) | 5 of 6 (4 of 6) | 16 of 20 |
| Gorilla | 2 of 6 (1 of 6) | 2 of 4 (2 of 3) | 4 of 4 (4 of 4) | 0 of 6 (0 of 6) | 8 of 20 |
| Gorilla, cloaked | 5 of 6 (3 of 5) | 1 of 4 (4 of 4) | 4 of 4 (3 of 3) | 1 of 6 (1 of 6) | 11 of 20 |

With 2 or 3 runs per pairing, a difference of one or two wins can be chance.
The two duels with an odd first hit are both against `guns` at normal speed (Buzzsaw run 3, Gorilla run 2). They lost with 0 or 101 damage done. I didn't see why.

## More than 15 s without a hit: 15 of 80 duels

12 at fast speed, 3 at normal speed. 8 of the 15 are against `lopsided`, all 3 at normal speed among them.

1. **It attacks a point where nothing solid is left** (`gap-lopsided-no-legs.jpg`, `gap-normal-buzzsaw-lopsided.jpg`). `Bots.luau` drives at the enemy's `PrimaryPart`. In one normal duel I measured cloaked Buzzsaw against `lopsided`: the 7 solid parts left stood 30 to 58 studs to the side of its path, its blades are 5 studs to either side of its middle, and none touched anything for 30 s. It drove up, back and up again while the guns fired. It lost.
2. **It circles an enemy without legs** (`gap-full-no-legs.jpg`): cloaked Buzzsaw against `full`, fast. It crept round it at 6 studs a second, always 64 studs from its `PrimaryPart`, for over 50 s without a hit, with 92.5% of itself left. Nobody won. Probably the same cause, but I didn't measure the blades there.
3. **It has nothing left to drive or hit with** (`gap-normal-gorilla-lopsided.jpg`): Gorilla without legs and fists lies next to the enemy until time or guns end it. Buzzsaw without wheels stood 181 studs away for 75 s with 4 blades left (fast, `lopsided`, nobody won).
4. **Fast only: it drives past and circles** (`gap-circles.jpg`): Buzzsaw against `guns` at 220 to 275 studs a second, mostly 100 to 220 studs away. It lost both duels where this happened.

A person would aim at what is left, so 1 makes the numbers against `lopsided` worse than the truth. 3 is a real loss.

## Hollow Shroud (Extinction): still no closed ring

| `wide` / `streaks` | Pictures | What it looks like |
|---|---|---|
| 2.6 / 5 and 2.2 / 4, as delivered | `ext-6-a`, `ext-6-b` | hazy gray, black in places, green streaks, thin at the left and the front |
| 3.6 / 9 and 3 / 7 | `ext-6-try1-a`, `ext-6-try1-b` | darkest, mostly at the right, more smoke than band, thin at the left |
| 2.8 / 16 and 2.4 / 13 | `ext-6-try2-a`, `ext-6-try2-b` | breaks into dark tufts at both sides, gray haze between, front open |

**3.6 / 9 and 3 / 7 is the closest, but not one band all the way round.** More streaks didn't close it. The texture fades at both ends of every repeat (`ShowpiecePlayer.luau`, `TextureLength`), so I'd try a texture without that fade next, not other numbers.

## Changed by me

Nothing in the test's code. While it ran I added a logger and a camera in the open place, which the duels don't read.
