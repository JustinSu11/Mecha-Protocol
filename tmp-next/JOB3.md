# Why some bots stand still (local copy only, about 20 minutes)

Code: branch `tmp/bot-watch`. It is dev plus a recorder, `src/server/BotWatch.luau`, that writes down once a second what every bot does and why. It also leaves out the Scrap in the arena and with it the repairs, because Justin decided on 2026-12-24 that a match has neither. Never sync this branch into the shared place.

Rules as in JOB2: own window, own local copy, nothing saved to or published in the shared place, no plugin left behind. Before opening the window: at least 20 GB free on C, at least 12 GB of memory free, at most one other window in Play. If there is no room, wait and look again every few minutes, for up to 40 minutes, then tell me. Nothing here measures frame rate, so it can run beside another window. If Justin is using the PC for something heavy, wait.

1. Newest local copy, scripts from `tmp/bot-watch`.
2. Start Play. Park the player's mech as in match 2 of the last round: cloaked, anchored, far away, so no bot goes for it.
3. **Match 1** with 8 bots, up to the end. Don't touch anything meanwhile.
4. **Match 2** with 16 bots (or as many as fit), up to the end. The player's mech is parked again.
5. The recorder puts its rows into `ServerStorage.BotWatch`, one `StringValue` for each 30 seconds: `match1-rows-030-1`, and so on, with `match1-ground-1` (JSON) and `match1-layout-1`. **Get all of them out of Studio while Play still runs** and write each one to a text file with its name. They are the whole point. Check that a row looks right after the first 30 seconds, before you wait for the rest: name, position, target, "sees" or "blind", state, guns, movers.
6. If a bot has not moved for more than 20 seconds, take one picture of it from about 250 studs away and one from above, without stopping the match. The two or three clearest cases are enough.
7. Push the files to your branch, folder `tmp-bot-watch/`, with the pictures. No names of people, IDs or tokens.
8. **Blueprint lines (3 minutes, same window, after the matches).** The branch also holds PR 1382, new white lines for 268 parts. Put the Blueprint look on a mech with wheels, a shield, a drone and a pair of reverse legs. Every white line should lie on an edge of its part, also while the legs walk. Two pictures: standing from close by, and walking.
9. Close the window.

Report: the commit, red errors if any, and which bots stood still where. I read the rows myself.
