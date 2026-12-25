--!nocheck
-- usage: lune run check <old|new numbers> <runs> <chase 0|1> <runs away 0|1>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local Duel = require("./duel")
local a = require("@lune/process").args
local old, runs, chase, away = a[1] == "old", tonumber(a[2]), a[3] == "1", a[4] == "1"
local names = if a[5] then string.split(a[5], ",") else { "buzzsaw", "buzzsawCloak", "gorilla", "gorillaCloak" }
for _, name in names do
	for _, enemy in { "gunCar", "gunWalker" } do
		for _, level in { "medium", "good" } do
			local o = { cloak = string.find(name, "Cloak") ~= nil, miss = if level == "good" then 2 else 5, reaction = if level == "good" then 0.4 else 0.95, holds = if level == "good" then 1e9 else 2.15, chase = chase, runs = away, room = if a[6] == "room" then { 345, 1185 } else nil }
			if old then o.cut, o.fist, o.bullet = 32, 80, 24 end
			local won, lost, sum, n = 0, 0, { t = 0, contact = 0, dealt = 0, first = 0, whole = 0 }, 0
			for k = 1, runs do
				local r = Duel.run(builds[name], builds[enemy], o, k)
				won += if r.won then 1 else 0; lost += if r.lost then 1 else 0
				sum.t += r.t / runs; sum.contact += r.contact / runs; sum.dealt += r.dealt / runs
				if r.first then n += 1; sum.first += r.first; sum.whole += r.whole end
			end
			print(string.format("%-13s %-10s %-7s won %3.0f%% lost %3.0f%% | %4.1f s | first hit %4.1f s with %3.0f%%, never %2.0f%% | in contact %4.1f s, dealt %5.0f", name, enemy, level, won / runs * 100, lost / runs * 100, sum.t, sum.first / n, sum.whole / n * 100, (runs - n) / runs * 100, sum.contact, sum.dealt))
		end
	end
end
