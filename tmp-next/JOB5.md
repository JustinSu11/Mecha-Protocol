# Do the bots find their way now? (local copy only, about 25 minutes)

Code: branch `tmp/bot-watch`. It is dev plus the bot fix (PR 1390), the Blueprint lines fix (PR 1385) and the recorder from JOB3. Never sync this branch into the shared place.

Rules as in JOB3: own window, own local copy, nothing saved to or published in the shared place, don't open the shared place at all, no plugin left behind. Before opening the window: at least 20 GB free on C, at least 12 GB of memory free, at most one other window in Play. If there is no room, or Justin is using the PC for something heavy, look again every few minutes for up to 40 minutes, then tell me. Stop Play if free memory falls below 5 GB. Never close a window you didn't open.

1. Newest local copy, scripts from `tmp/bot-watch`.
2. Start Play, the player's mech parked as in JOB3: cloaked, anchored, far away.
3. **Match 1** with 8 bots, up to the end. After 60 seconds read `ServerStorage.BotWatch["match1-ways-030-1"].Value` once: its first line has to say `measured ... steps in ... s`, and the next ones `way of ... studs: ... spots, ... ms busy, waited ... s`. If there is no such line, or most ways have 0 spots, stop, tell me what the log says, and don't wait for the end.
4. **Match 2** with as many bots as the window can hold, 30 if possible. This one shows whether the server keeps up, so also note the server's heartbeat about once a minute (`game:GetService("Stats").HeartbeatTimeMs` on the server, or the time between two Heartbeats averaged over 5 seconds).
5. While Play still runs, get every StringValue out of `ServerStorage.BotWatch` and write each one to a text file with its name (`match1-rows-030-1`, `match1-ways-030-1`, `match1-fine-1`, `match1-layout-1`, `match1-rows-end-1` and so on). They are the whole point.
6. If a bot has not moved for more than 20 seconds although it has movement parts, take one picture of it from about 250 studs away. The two or three clearest cases are enough.
7. **Blueprint lines (3 minutes, same window, after the matches).** Put the Blueprint look on a mech with a round shield (any of the bubble or dome kind) mounted on the side of a body block, and one with the same shield on top of a block. The lines of the block next to the shield, and the outline of the shield, should lie on the edges all around, with no line cut off or floating beside its edge. Three pictures: from the side, from above and from the front.
8. Push the files to your branch, folder `tmp-bot-watch-5/`, with the pictures. No names of people, IDs or tokens.
9. Close the window.

Report: the commit, red errors and warnings if any, how each match ended and after how many seconds, the heartbeat numbers, and which bots stood still where. I read the rows myself.
