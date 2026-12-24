# Sixth turn: 96 duels with the new aim, and Hollow Shroud's smoke

Local copies. The duels ran on the newer commits with PR 1390 in them: normal `6a7a771`, fast `ae6579d`. The smoke pictures are from `be96d6a`; its file is the same in the newer commit. 48 duels each, punch 80, no red errors on the server or the client, nobody left the floor. Raw lines with all `gap` lines: `duels-fast.txt`, `duels-normal.txt`. `python stats.py duels-fast.txt duels-normal.txt` makes the numbers.

"Before" is the fifth turn at punch 80: 10 duels a row there, 12 here, because `lopsided` and `starter` run 3 times now. Each pairing ran 3 times a speed, so one or two wins mean little.

## Won / lost / nobody after 100 s

| | fast, before | fast, now | normal, before | normal, now |
|---|---|---|---|---|
| Buzzsaw | 8/2/0 | 7/5/0 | 5/5/0 | 6/6/0 |
| Buzzsaw, cloaked | 8/2/0 | 9/2/1 | 10/0/0 | 7/5/0 |
| Gorilla | 5/5/0 | 4/7/1 | 4/4/2 | 7/3/2 |
| Gorilla, cloaked | 6/1/3 | 6/3/3 | 5/2/3 | 6/5/1 |

Melee won 52 of 96 (54%). Before: 51 of 80 (64%).

## Wins by enemy, both speeds together (before in brackets)

| | guns | lopsided | starter | full |
|---|---|---|---|---|
| Buzzsaw | 3/6 (5/6) | 4/6 (2/4) | 6/6 (2/4) | **0/6 (4/6)** |
| Buzzsaw, cloaked | 5/6 (6/6) | 4/6 (3/4) | 6/6 (4/4) | **1/6 (5/6)** |
| Gorilla | 4/6 (2/6) | 1/6 (3/4) | 6/6 (4/4) | 0/6 (0/6) |
| Gorilla, cloaked | 3/6 (5/6) | 4/6 (2/4) | 5/6 (4/4) | 0/6 (0/6) |

**Nearly the whole drop is Buzzsaw against `full`: 1 of 12, before 9 of 12.** Buzzsaw took the gun of `full` off in 2 of 12 duels, before in 9 of 12. It now dies first, mostly after 29 to 53 s, with `full` at 35 to 78%. Two things changed at once, Buzzsaw driving ahead of its enemy and PR 1390, so this test can't say which one did it. Without `full`, Buzzsaw won 28 of 36 (before 22 of 28) and Gorilla 23 of 36 (before 20 of 28): about the same.

## Times in seconds

| | longest without a hit: median, most | won after first hit: median (range) | stood still, over 250 away (sum) |
|---|---|---|---|
| fast, Buzzsaw | 4.1, 24.4 | 4.4 (1.8-10.1) | 6.5, 35.8 |
| fast, Buzzsaw cloaked | 3.4, 20.6 | 6.8 (2.4-71.6) | 26.1, 45.5 |
| fast, Gorilla | 5.2, 32.2 | 10.4 (8.4-17.2) | 47.1, 60.8 |
| fast, Gorilla cloaked | 10.7, 34.1 | 16.1 (6.3-41.8) | 28.4, 51.1 |
| normal, Buzzsaw | 5.3, 13.5 | 14.4 (6.5-20.6) | 10.0, 2.3 |
| normal, Buzzsaw cloaked | 4.0, 23.5 | 7.4 (2.7-16.3) | 8.2, 1.5 |
| normal, Gorilla | 3.9, 18.4 | 12.3 (8.2-21.7) | 11.8, 9.1 |
| normal, Gorilla cloaked | 4.6, 71.3 | 14.6 (9.5-28.9) | 1.3, 38.9 |

When Gorilla wins, it mostly wins faster than before: medians 10.4 and 16.1 s at fast speed (17.8 and 22.1), 12.3 and 14.6 s at normal (19.1 and 12.8).

## When Gorilla takes the enemy's weapons off

Seconds from the start, out of 12 duels each.

| | first weapon off: duels, median | last weapon off: duels, median |
|---|---|---|
| fast, Gorilla | 9, 13.6 | 7, 12.8 |
| fast, cloaked | 11, 15.9 | 8, 17.8 |
| normal, Gorilla | 9, 21.1 | 8, 24.4 |
| normal, cloaked | 10, 27.1 | 9, 27.3 |

`guns` lost at least one weapon in 12 of 12 (before 9 of 12) and all of them in 7 of 12 (before 5). `full` lost its gun in 11 of 12, as before. Against `full` Gorilla lost 5 and 7 ended with nobody.

## More than 15 s without a hit: 15 of 96 duels (before 9 of 80 at punch 80)

**It still has a weapon and both can drive:**

- **Buzzsaw circles beside a runner.** `lopsided` run 1 (24.4 s) and `guns` run 3 (19.9 s), fast, both lost: 119 to 260 studs apart, 24 to 44 degrees off, for the whole time. It never lines up. `look/gap-fast-buzzsaw-lopsided.jpg`
- **Gorilla flies past sideways.** `lopsided` run 1 (17.3 s) and run 3 (17.7 s), cloaked `guns` run 2 (16.5 s) and cloaked `lopsided` run 3 (22.6 s), all fast and all lost. In run 1 it is 81 to 83 degrees off its enemy while it moves at 280 to 355 studs/s, more than its 205; most of the others also have a moment 84 to 95 degrees off. `look/gap-fast-gorilla-lopsided.jpg`
- **Gorilla can't catch a runner of its own speed.** Cloaked, `starter` run 1, normal, 71.3 s, lost: 183 to 300 studs apart, 2 to 11 degrees off, so it does face it. Both have a top speed of about 82. The enemy holds 81, Gorilla only 20 to 80. `look/gap-normal-gorillaCloak-starter.jpg`. The same at fast speed in `starter` run 3 (25.8 s), which it won in the end.
- **Gorilla with broken legs.** Cloaked, `lopsided` run 2, normal, 16.2 s, lost: top speed down to 27, the enemy walks away at 72 to 82. `lopsided` run 3, normal, 18.4 s: it loses its legs after about 12 s.

**The enemy has no legs and can't move, and Buzzsaw still doesn't go in:** new, both cloaked against `guns`.

- Run 3, normal, 23.5 s, **lost**: it stands about 60 studs away, its middle 41 studs from the closest part, 4 to 14 degrees off, and moves at 2 to 4 of 100 studs/s, while `guns` shoots it with its last two guns.
- Run 1, fast, 20.6 s, won: the distance grows from 86 to 166 to 243 studs, although it faces the enemy within 7 degrees and moves at 134 to 192 studs/s.

**It can't fight any more:** Buzzsaw without blades against `full` run 3; Gorilla without fists and legs against `guns` run 2; cloaked Gorilla without legs against `full` run 2, 40 to 57 studs away with its last fist, but 80 to 103 degrees off, so it can't turn to it.

Gone since last turn: Gorilla standing still beside a `full` without legs while it has legs and fists. Every melee mech landed a hit this time.

## Hollow Shroud's smoke

- `ext-9-a.jpg`, `ext-9-b.jpg`: as delivered. I didn't use the try with 5.5 and 2.5, because it isn't too thin.
- A little slimmer than `ext-8` and the base shows a bit better. **The straight vertical edges at the left and right are still there.** The front left is still more green than black.
- **They come from the flat ribbons.** I hid the ribbons group by group in the playtest: `ext-9-ribbons-hidden.jpg`, from left to right without the ribbons with a big curve (all the rings), without the flat ones (4.0/2.0 and the rings of 3.4), and with only the flat ones. Without the flat ones the edges are gone; with only them they are clearest. I didn't separate the 4.0/2.0 from the 3.4 ones at first hand, but the left picture has no 3.4 rings and still shows a short edge at the left and right.

## Changed by me

Nothing in the game or in the test script. The camera ran only in the playtest. It lost the mechs in some pictures.
