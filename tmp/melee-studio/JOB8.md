# Studio job, sixth turn: Gorilla faces the gun it wants, and flat smoke (25 minutes, almost no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, at most one other Studio window open, 20 GB free on C, 14 GB of memory free, never touch another window.

What is new since the fifth turn, all from what you found:

- **Gorilla turns to the weapon it goes for.** An arm only reaches 45 degrees to each side. Before, the mech faced the closest part and its arms wanted a gun further round, so it stood there without punching.
- **It boosts until the closest part is 60 studs away,** no longer until the middle is 100 away, so a runner doesn't stay just out of reach.
- **It also sees an enemy whose middle is hidden** while the closest part isn't. That should end standing still beside `full` without legs.
- **Buzzsaw drives at where its enemy will be a quarter of a second later.**
- The punch stays at 80. A weaker second round isn't needed. Every pair runs 3 times now, so 48 duels for each speed.
- The script writes a `MELEE gap` line whenever a melee mech goes more than 6 s without a hit, with the numbers you logged by hand last time.
- **Hollow Shroud:** the straight edges at the left and right came from the widest of the dark ribbons, which faced the camera. It lies flat now, and the others are slimmer.

1. `git fetch origin tmp/melee-studio-4 tmp/melee-studio-fast-4` (same branches, new commits). Build `duels-fast.rbxl`, `duels-normal.rbxl` and `look.rbxl` as before.
2. Fast, then normal. The same tables, without the punch of 100.
3. The `gap` lines: say in a few words what the mechs do in those that last more than 15 s while both can drive and the melee mech still has a weapon. One picture is enough if something looks wrong.
4. **Extinction,** both sides, the same two cameras: `ext-9-a.jpg`, `ext-9-b.jpg`. Expected: a slim black band with green in it and soft wisps, no straight vertical edges. If it is too thin, one try with the `wide = { 4, 2 }` of the flat ribbon at `{ 5.5, 2.5 }`. Say if it is better than `ext-8`.

Push to your branch, `tmp/melee-studio/result6`, close your window, clean up, and write me.
