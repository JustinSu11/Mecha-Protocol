# Studio job, fifth turn: Buzzsaw lines up, Gorilla takes the guns off (25 minutes, almost no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, at most one other Studio window open, 20 GB free on C, 14 GB of memory free, never touch another window.

What is new since the fourth turn, both from what you found:

- **Buzzsaw circles no more.** When its enemy is inside the circle it needs to turn, a melee bot on wheels backs up until it points at it within 20 degrees, and drives in again.
- **Gorilla goes for the weapons.** Within 400 studs a melee bot aims at the closest gun, blade or arm of its enemy and stays on it until it breaks off. Before, it picked another part at random every 0.7 seconds: it threw 20 punches at `guns` and all four machine guns were still on.
- **Two rounds.** All 40 duels with today's punch of 80, then the 20 Gorilla duels again with a punch of 100. The script does that by itself. Every line says `punch 80` or `punch 100`, and when the enemy's first and last weapon came off.
- Hollow Shroud's wide smoke lies flat now.

1. `git fetch origin tmp/melee-studio-4 tmp/melee-studio-fast-4` (same branches as last time, new commits). Build `duels-fast.rbxl`, `duels-normal.rbxl` and `look.rbxl` as before.
2. Fast, then normal, 60 duels each. The same tables as last time, with the punch of 80 and of 100 in rows of their own, and the wins by enemy.
3. More than 15 s without a hit while both can drive: one picture and one line that says what it does. If Buzzsaw backs up again and again without hitting, say how long.
4. **Extinction,** both sides, the same two cameras as `ext-7-a.jpg` and `ext-7-b.jpg`: `ext-8-a.jpg`, `ext-8-b.jpg`. Expected: a slim black band round the hem with a clear edge, green in it, and the base under it visible, like the first picture in the bottom row on the right half of `docs/models/cloaks.jpg`. No straight vertical edge at the left and right. Up to two tries: the 3.4 (2.6 to 4.2) and the 1.3 (0.8 to 1.8) in `made.rings`. Say which numbers are closest, and if it is better than `ext-7`.

Push to your branch, `tmp/melee-studio/result5`, close your window, clean up, and write me.
