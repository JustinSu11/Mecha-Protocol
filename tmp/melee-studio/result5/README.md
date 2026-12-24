# Fifth turn: 120 duels with two punch strengths, and Hollow Shroud's smoke

Local copies of `36fbbdb` (normal) and `6769698` (fast). 60 duels each, no red errors on the server or the client, nobody left the floor. Raw lines: `duels-fast.txt`, `duels-normal.txt`. `python stats.py duels-fast.txt duels-normal.txt` makes the numbers below. There are only 2 or 3 runs of each pairing, so a difference of one or two wins means little.

## Won / lost / nobody after 100 s

| | fast, before | fast, now | normal, before | normal, now |
|---|---|---|---|---|
| Buzzsaw | 8/2/0 | 8/2/0 | 5/4/1 | 5/5/0 |
| Buzzsaw, cloaked | 7/2/1 | 8/2/0 | 8/2/0 | 10/0/0 |
| Gorilla, punch 80 | 4/6/0 | 5/5/0 | 1/9/0 | 4/4/2 |
| Gorilla, cloaked, punch 80 | 3/7/0 | 6/1/3 | 7/3/0 | 5/2/3 |
| Gorilla, punch 100 | | 6/3/1 | | 5/3/2 |
| Gorilla, cloaked, punch 100 | | 7/0/3 | | 7/0/3 |

At punch 80, melee won 51 of 80 (before: 43). Gorilla, both kinds: 20 of 40 at 80, 25 of 40 at 100.

## Wins by enemy, both speeds together

| | guns | lopsided | starter | full |
|---|---|---|---|---|
| Buzzsaw | 5/6 | 2/4 | 2/4 | 4/6 |
| Buzzsaw, cloaked | 6/6 | 3/4 | 4/4 | 5/6 |
| Gorilla, 80 | 2/6 | 3/4 | 4/4 | 0/6 |
| Gorilla, cloaked, 80 | 5/6 | 2/4 | 4/4 | 0/6 |
| Gorilla, 100 | 2/6 | 3/4 | 3/4 | 3/6 |
| Gorilla, cloaked, 100 | 6/6 | 4/4 | 4/4 | 0/6 |

Gorilla against `full`: at 80 it lost 4 and 8 ended with nobody; at 100 it won 3, lost none, and 9 ended with nobody. Against the other three it won 20 of 28 at 80 and 22 of 28 at 100.

## Times in seconds

| | longest without a hit: median, most | won after first hit: median (range) | stood still, over 250 away (sum) |
|---|---|---|---|
| fast, Buzzsaw | 2.2, 15.6 | 7.2 (0.3-29.6) | 0.5, 15.4 |
| fast, Buzzsaw cloaked | 3.8, 36.5 | 13.6 (1.7-45.1) | 6.9, 13.8 |
| fast, Gorilla 80 | 6.6, 26.3 | 17.8 (3.9-31.2) | 29.2, 48.5 |
| fast, Gorilla cloaked 80 | 5.5, 15.5 | 22.1 (8.9-31.5) | 4.1, 36.7 |
| fast, Gorilla 100 | 6.5, 52.7 | 21.8 (10.5-95.4) | 35.4, 54.2 |
| fast, Gorilla cloaked 100 | 5.6, 24.1 | 15.0 (10.2-22.1) | 48.6, 18.0 |
| normal, Buzzsaw | 3.4, 21.8 | 12.3 (4.8-30.0) | 27.2, 15.5 |
| normal, Buzzsaw cloaked | 1.2, 6.2 | 8.1 (1.8-40.9) | 2.6, 0.0 |
| normal, Gorilla 80 | 5.3, 13.0 | 19.1 (9.3-32.1) | 4.2, 1.1 |
| normal, Gorilla cloaked 80 | 6.6, 59.4 | 12.8 (10.8-22.3) | 62.9, 57.3 |
| normal, Gorilla 100 | 4.8, 52.3 | 14.9 (7.3-78.3) | 6.1, 0.0 |
| normal, Gorilla cloaked 100 | 3.0, 37.3 | 9.9 (7.3-23.6) | 7.4, 4.9 |

## When Gorilla takes the enemy's weapons off

Seconds from the start of the duel, out of 10 duels each.

| | first weapon off: duels, median | last weapon off: duels, median |
|---|---|---|
| fast, 80 | 7, 15.3 | 6, 15.1 |
| fast, cloaked 80 | 8, 16.8 | 5, 20.1 |
| fast, 100 | 8, 15.4 | 6, 17.3 |
| fast, cloaked 100 | 10, 16.8 | 8, 18.4 |
| normal, 80 | 8, 21.6 | 6, 26.2 |
| normal, cloaked 80 | 10, 21.2 | 8, 26.4 |
| normal, 100 | 8, 19.3 | 7, 21.2 |
| normal, cloaked 100 | 10, 20.6 | 8, 23.2 |

Aiming at weapons works. `guns` lost at least one weapon in 9 of 12 duels at either punch, and all of them in 5 of 12. `full` lost its weapons in 11 of 12 at 80 and 12 of 12 at 100, after 13 to 38 s. Most of those duels then ran out of time: Gorilla kept hitting, but didn't finish the body by 100 s.

## More than 15 s without a hit: 16 of 120 duels

**With something to hit with, and both able to drive:**

- **Buzzsaw cloaked, `lopsided` run 2, fast, 36.5 s, lost.** It still circles: 85 to 125 studs from the enemy's middle at 80 to 150 studs/s, the nearest blade 47 to 76 studs from a part. It backed up for 1 s in all. `look/gap-fast-buzzsawCloak-lopsided-a.jpg`, `-b.jpg`.
- **Gorilla 100, `lopsided` run 1, normal, 52.3 s, lost.** Both walk round each other 54 studs apart. The fist that is left is about 61 studs from the nearest part; after about 33 s it loses that one too. `look/gap-normal-gorilla100-lopsided-a.jpg`, `-b.jpg`.
- **Gorilla cloaked 80, `lopsided` run 2, normal, 31.1 s, lost.** It follows with two fists, 66 to 72 studs apart at the end, the fists 45 studs short.
- **Gorilla cloaked 80, `lopsided` run 2, fast, 15.5 s, lost.** One fist left, chasing at about 200 studs/s.
- **Gorilla 100, `starter` run 2, fast, 52.7 s, lost.** For the first 40 s it chases an enemy that runs at 200 studs/s, then it has no fist left.

**Two fists, but it stands still:** Gorilla cloaked 100, `full` run 2, fast, 19.2 s. The enemy has no legs left and lies on the floor. Gorilla stands 75 studs away, the fists 28 to 35 studs from the nearest part, and doesn't move closer. It stood still for 35.4 s in that duel.

**No weapon left, or no wheels left:** the other ten. Gorilla without fists keeps walking up to, pushing or circling the enemy until the time is up or it dies. Buzzsaw lost its wheels in `guns` run 2 (fast) and in `lopsided` run 2 and `starter` run 2 (normal).

Buzzsaw never backed up again and again.

**Hardly or never got there** (the picture camera only follows after a first hit, so I can't say what they did): normal speed, Buzzsaw against `starter` run 1 never hit and died after 31 s; Gorilla 100 against `guns` run 2 never hit and died after 29 s; run 1 hit first after 46.9 s and threw no punch.

## Hollow Shroud's smoke

- `ext-8-a.jpg`, `ext-8-b.jpg`: as delivered, 3.4 and 1.3.
- `ext-8-try1-a.jpg`, `ext-8-try1-b.jpg`: 2.6 and 1.8. I didn't use the second try.

The delivered numbers are closest: the base with its studs shows best. It is a little better than `ext-7`, but not there yet. The straight vertical edges at the left and right are still there in both versions, the front left is more green than black, and the band is soft and blurred instead of having a clear edge. With 2.6 and 1.8 the base gets darker and the vertical edges stay, so these two numbers don't cause them.

## Changed by me

Nothing in the game or in the test script. The camera and the log of positions ran only in the playtest. In some normal-speed pictures the camera missed the mechs, so only the four usable ones are here.
