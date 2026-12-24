# Studio job, third turn: the duels away from the arena, and one look (15 minutes, almost no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, at most one other Studio window open, 20 GB free on C, 14 GB of memory free, never touch another window.

Why again: the test floors hung over the west and east of the arena. Bots plan their way around the wrecks of the arena, and a melee bot does so until it touches its enemy. So on some floors Buzzsaw and Gorilla drove around wrecks that weren't there, and the numbers of the first two turns are worse for them than the truth. The floors are 20,000 studs away now, and your closed corners are in.

1. `git fetch origin tmp/melee-studio tmp/melee-studio-fast`, build `duels-fast.rbxl`, `duels-normal.rbxl` and `look.rbxl` as before.
2. All 40 duels fast, then normal. The lines have three new numbers: the longest time without a hit, how long the melee mech stood still in such times, and how long it was more than 250 studs away. The same table as last time, and the wins by enemy.
3. If a melee mech goes more than 15 s without a hit while you look: one picture of both mechs, and one line that says what it does.
4. **Extinction,** both sides: `ext-6-a.jpg`, `ext-6-b.jpg`. It has a closed ring of black smoke round the hem now, with green in it (`made.rings` in `src/shared/RemakeCloakExtinction.luau`). Expected: one band all the way round. If it is still gray or has gaps, up to two tries with `wide` (2.6 and 2.2) and `streaks` (5 and 4). Say which numbers are closest.

Push to your branch, `tmp/melee-studio/result3`, close your window, clean up, and write me.
