# Seventh turn: what made Buzzsaw worse, and which way a beam lies

Local copies. Commits: normal `e11faf8`, fast `83ed7ee` (`commits.txt`). Studio updated itself when I opened my first window, so this turn ran on a newer Studio (`version-f5b76192db064e09`) than the sixth.

## 1. Which change made Buzzsaw worse

40 duels of Buzzsaw and cloaked Buzzsaw against `full`, 8 for each version, normal speed, no errors on the server. All lines with the traces: `arms.txt`.

| | won / lost / nobody | hits, share of the time after the first hit | straight ahead: itself, `full` (sum) | took the gun off `full` | damage, median |
|---|---|---|---|---|---|
| `before` | 1/6/1 | 29% | 6, 45 | 2 of 8 | 5,738 |
| `fixed` | 0/8/0 | 27% | 0, 0 | 0 of 8 | 4,951 |
| `before-nolead` | 1/7/0 | 34% | 0, 40 | 1 of 8 | 5,221 |
| `fixed-nolead` | 0/8/0 | 34% | 0, 0 | 0 of 8 | 5,476 |
| `fifth-turn` | **4/3/1** | **40%** | 0, 0 | 5 of 8 | 8,229 |

- **The bots are the cause.** The bots of the fifth turn won 4 of 8, all four versions of the new ones together 2 of 32.
- **Neither suspect explains it.** The fix stops the going straight ahead completely (45 times to 0), but wins nothing. Driving without the lead wins nothing either. So it is another change between the two versions.
- **Part 3 is skipped,** as `JOB9.md` says: `fixed` isn't better than `before`.

What the traces show (`python trace.py arms.txt`, 4 traced duels a version, so only a hint): with the fifth turn's bots Buzzsaw stays closer and points better at `full`. From 15 to 20 s it is 88 studs from its middle and 5 degrees off, the four others 114 to 125 studs and 10 to 12 degrees. From 20 to 25 s 83 studs and 8 degrees, the others 107 to 115 and 12 to 16. It had dealt 3,443 damage by 20 s, the others 2,564 to 2,985.

**What this test can't tell:** in `fifth-turn` both mechs drive with the old bots, `full` too. So it can be Buzzsaw that got worse or `full` that got better. Old Buzzsaw against new `full`, and the other way round, would show it. Changes that are left, from comparing `BotsOld` with `Bots`: a bot now also sees and shoots a part when the middle of its enemy is hidden (this helps `full`), and how a melee bot picks the weapon it goes for.

Also seen: a Buzzsaw without blades pushes `full` for a long time and hits nothing (`fixed`, 31 s and 52 s). And in `before`, cloaked run 2, it stands without wheels 57 studs from a `full` that has no legs and no gun, for 39 s, until time runs out.

## 2. The beams

**A beam that doesn't face the camera is as wide as the y axis of its attachments.** `probe-front.jpg` shows the red band, 20 by 6 studs. `probe-top.jpg` shows only the green ball, no red at all.

New = without the attribute, old = with `FlatByZ`.

- **Hollow Shroud: new is clearly better.** `ext-10-a.jpg`, `ext-10-b.jpg`: a slim dark band with green in it lies round the hem, soft at its ends, and the straight vertical edges are gone in both views. In `ext-9b-a.jpg` and `ext-9b-b.jpg` they are there on both sides. The studs of the base also show better in the new one.
- **God cloak: no difference that I can pin on the beams.** Both show a thin gold rim round the black disc and a bright spot that travels round it. I see no full corona in either. The spot was at the left in the new pictures and at the top in the old ones, because they were taken at different moments: `god-10-above-9b-below.jpg` shows 5 moments 0.6 s apart, new above, old below.
- **Railgun: nearly the same.** The purple disc round the black ball looks a bit thinner and more streaked in the new one, fuller and cloudier in the old one. Part of that can be the moment. I don't think Justin would notice.
- **Seeker: no difference seen.** Only its moving head stands elsewhere.

## 3. All duels again

Skipped, see part 1.

## Changed by me

Nothing in the game or in the test script. `stats.py` makes `arms.txt` from Studio's log file, `trace.py` reads the traces.
