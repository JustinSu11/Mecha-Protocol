# The arena's ground in fine squares (local copy only, about 10 minutes)

Code: branch `tmp/bot-watch`. The recorder now also writes down the ground of the arena in squares of 20 studs at the start of each match. Never sync this branch into the shared place. Rules as in JOB3: own window, own local copy, room for it on the PC first, nothing saved to or published in the shared place, no plugin left behind.

1. The copy from JOB3 (`alpha-test48.rbxl`) with the scripts from this branch. The match starts by itself again, `Main` no longer waits for the recorder.
2. Start Play, 8 bots, the player's mech parked as before. When the fight begins, the output says `BotWatch: fine ground of match 1 written in N s`. Take `match1-fine-1`, `match1-fine-2` and so on out of `ServerStorage.BotWatch` and write each to a text file. The match doesn't have to go on after that.
3. Stop, start Play again and do the same twice more, so there are three different arenas. Name the files `roll1-fine-1.txt`, `roll2-fine-1.txt`, `roll3-fine-1.txt` and so on. If two of them are the same arena, one more.
4. Push them to your branch, folder `tmp-bot-ground/`. Close the window.

Report: the commit, how many seconds each took, and red errors if any.
