# Studio job, fourth turn: bots that aim at what is left, and the smoke once more (20 minutes, almost no hands)

The rules of `JOB.md` and `JOB3.md` hold: local copies only, never the shared place, no uploads, at most one other Studio window open, 20 GB free on C, 14 GB of memory free, never touch another window.

What is new since the third turn:

- Within 400 studs a melee bot goes for the closest thing that is left of its enemy, not for its middle. One that slides along its enemy for 2 seconds without hitting it backs out.
- Fast only: a car that points more than 30 degrees away from its enemy slows down to 40% until it faces it, so it needs 55 studs to turn instead of 137.
- Both branches hold today's `dev`, with flying mechs and spotting.
- The smoke of Hollow Shroud lies in pairs of layers now, each half a streak apart, so one covers where the other one fades.

1. `git fetch origin tmp/melee-studio-4 tmp/melee-studio-fast-4`. **New branch names.** Build `duels-fast.rbxl`, `duels-normal.rbxl` and `look.rbxl` as before.
2. All 40 duels fast, then normal, and the same tables as in the third turn. Watch most: Buzzsaw and Gorilla against `lopsided` and `full`, and Buzzsaw against `guns` at fast speed.
3. If a melee mech still goes more than 15 s without a hit while both can drive: one picture and one line that says what it does.
4. **Extinction,** both sides: `ext-7-a.jpg`, `ext-7-b.jpg`. Expected: one closed, nearly black band round the hem, with green in it, like the bottom row of `docs/models/cloaks.jpg`. If it is closed but too thin, too thick or too green, up to two tries with `wide`, and with the 0.4 of the green band. Say which numbers are closest.

Push to your branch, `tmp/melee-studio/result4`, close your window, clean up, and write me.
