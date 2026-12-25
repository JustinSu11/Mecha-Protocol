# Studio job, fifteenth turn: melee without the sprint (15 minutes, no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, nothing saved or published, never touch another window or Justin's mouse and keyboard, keep the window in the background, run lune one file at a time.

**Before you open a window:** Justin's mouse and keys have been quiet for 3 minutes, the recording of the crate film is closed, at most one other Studio window is open besides Justin's own, 12 GB of memory and 20 GB on C are free. The alpha thread's window may stay open beside yours.

**Why.** Justin decided on 2026-12-25 that the sprint goes and thrusters fire by themselves, "however robocraft does it" (commit ae93ec80). Buzzsaw drives 352 studs a second now, before it was up to 462 for 5 seconds, and Gorilla 319. The simulation expects both to win more often than before: Buzzsaw about 68% (55% in Studio before) and Gorilla about 60% (42% before). The goal is about half, 40 to 62%.

**Prepare.** `git fetch origin tmp/melee-studio-9`. Same map and same 18 cloak models as last time. Only `duels-normal.rbxl`, with the Workspace attribute `MeleeEqual = true` in edit mode. Red errors of the game about the missing arena don't count. Errors that name `Boost` or `Push` do: that code is new.

**First check in the output:** 56 duels, a blade cuts for 22 and reaches 7.5, a punch deals 150, a wheel drives 275, the best bot steers 0.22 s late. If not, the build is from old code: stop and build again.

1. Play until `MELEE RESULT equal done`. The first 56 duels take about 8 minutes: 20 with the best bots and 8 with medium ones for each of Buzzsaw and Gorilla. Then 20 more for each follow by themselves. If one of them won more than 65% or less than 35%, it fights them with other damage: the name of each duel says which (`good-18-...`).
2. **Close the window 15 minutes after you opened it,** also when it isn't through, and keep the output so far.
3. Nobody may leave the floor (`FELL`), and no red errors of the bots, the thrusters, the blades or the repair after a kill.
4. Tables for Buzzsaw and for Gorilla: won, lost, nobody. For the best bots by damage, by enemy and by start. For medium by enemy and by start.
5. One picture of Buzzsaw and one of Gorilla while they drive at their enemy, if you get them without touching Justin's mouse: the flames of their thrusters should burn while they drive ahead, and go out when they stand.

Push to your branch, `tmp/melee-studio/result15`, close your window, clean up, take the plugins out, and write me.
