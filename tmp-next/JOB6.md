# One more bot match with the last fix (local copy only, about 12 minutes)

Code: branch `tmp/bot-watch`, newest commit. New since JOB5: a bot that sees its enemy and doesn't get 40 studs away in 6 seconds goes straight toward it (Mad Ferret stood 28 seconds), and the bots' map adapts to the arena's width. Rules, start and recorder as in JOB5.

1. Own window, the same local copy, scripts from `tmp/bot-watch`. Before opening it: 20 GB free on C, 12 GB of memory free, at most one other window in Play.
2. One match with 30 bots, up to the end. **Park the player's mech as before, but take it out of the match once at most two bots are left** (destroy it on the server), so the last bot has nobody to look for and the match ends by itself. Note after how many seconds it ends and that the results come up and the hangar comes back.
3. Get every StringValue out of `ServerStorage.BotWatch` while Play still runs, folder `tmp-bot-watch-6/`.
4. A picture of any bot that hasn't moved for more than 12 seconds although it has movement parts and a target.
5. Push, close the window.

Report: the commit, red errors and warnings that are new, how the match ended, and which bots stood still where.
