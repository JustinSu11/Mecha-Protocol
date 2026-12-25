--!nocheck
-- The same for bots of medium and best skill in the mechs that they drive. How long a small mech lasts from the first hit.
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local Bots = require("../../../src/server/BotBuilds")
local Duel = require("./duel")
local targets = { builds.starter, builds.guns }
for _, b in Bots.list do table.insert(targets, b) end
for _, holds in { 0.3, 2.15, 4 } do for _, name in { "buzzsaw", "gorilla" } do
	local times, n = {}, 0
	for _, t in targets do for s = 1, 15 do
		local r = Duel.run(if name == "buzzsaw" then Bots.strong[1] else builds.gorilla, t, { miss = 5, reaction = 1, holds = holds, chase = true, smart = true }, s)
		n += 1
		if r.won then table.insert(times, r.t - r.first) end
	end end
	table.sort(times)
	local under = 0 for _, t in times do under += if t < 5 then 1 else 0 end
	print("holds", holds, name, string.format("wins %3.0f%%, middle %.1f s, under 5 s %3.0f%% of its wins", #times / n * 100, times[math.max(1, math.ceil(#times / 2))] or 0, under / math.max(#times, 1) * 100))
end end
