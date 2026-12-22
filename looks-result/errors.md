# Output during the local test, 2026-12-22

I found no script error from the two looks in the output of `looks-test2.rbxl`. I read the output as text, which doesn't show which lines are red.

Every problem line that the game wrote. The first two are expected in a local file:

- The archive and the clans can't reach their data stores: "You must publish this place to the web to access DataStore."
- "Couldn't look up 238398814's weekly reward: ServerScriptService.Server.Showcase:59: The archive's data stores couldn't be opened"
- Once: "The launch failed: ServerScriptService.Server.ArenaLaunch:119: Still looking for places for the lifts". I had started the next match by command right after ending one.

In the first Play on the older map the two new pictures failed to load three times each ("No asset content representation found"). They loaded in the later sessions.
