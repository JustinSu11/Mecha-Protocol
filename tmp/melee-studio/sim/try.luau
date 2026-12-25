--!nocheck
-- usage: lune run try <runs> <room|open> <variant,...>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local MechLayout = require("../../../src/shared/MechLayout")
local MechStats = require("../../../src/shared/MechStats")
local Damage = require("../../../src/shared/Damage")
local Duel = require("./duel")
local V = require("./variants")(builds, MechLayout)
local a = require("@lune/process").args
local runs = tonumber(a[1])
local names = if a[3] then string.split(a[3], ",") else V.order
local rules = if a[4] then string.split(a[4], ",") else { "chase" }
for _, name in names do
	local build = assert(V[name] or builds[name], name)
	local problems = MechLayout.problems(build)
	local stats, whole = MechStats.of(build), Damage.new(build)
	print(string.format("%s: %d parts, Power %d, health %d, weight %d/%d, push %.0f, turn %.1f %s", name, #build, whole.power, Damage.wholeHealth(whole), stats.weight, stats.carry, -stats.push.z, stats.turnRate, table.concat(problems, ", ")))
	for _, rule in rules do
	for _, apart in string.split(a[5] or "1514,700,350", ",") do
	for _, cloak in { false, true } do
		if cloak and tonumber(apart) < 1500 then continue end
		if cloak and not (V.cloaked[name] or string.find(name, "Cloak")) then continue end
		local line = string.format("  %-14s %4s %-8s", rule, apart, if cloak then "cloaked" else "seen")
		local all = 0
		for _, enemy in string.split(a[6] or "gunCar,gunWalker", ",") do
			for _, level in { "medium", "good" } do
				local o = { cloak = cloak, apart = tonumber(apart), miss = if level == "good" then 2 else 5, reaction = if level == "good" then 0.4 else 0.95, holds = if level == "good" then 1e9 else 2.15, chase = rule ~= "old", runs = string.find(rule, "runs") ~= nil, room = if a[2] == "room" then { 345, 1185 } else nil }
				if string.find(rule, "hold") then o.holds = 1e9 end
				o.sinks = string.find(rule, "sink") ~= nil
				local won, lost, dealt, contact, tn = 0, 0, 0, 0, 0
				for k = 1, runs do
					local r = Duel.run(build, builds[enemy], o, k)
					won += if r.won then 1 else 0; lost += if r.lost then 1 else 0; dealt += r.dealt / runs; contact += r.contact / runs; tn += r.touching / runs
				end
				all += won / runs * 50 / #string.split(a[6] or "gunCar,gunWalker", ",")
				line ..= string.format("| %s %s %3.0f/%3.0f %4.1fs %4.0f %.1f ", string.sub(enemy, 4, 6), string.sub(level, 1, 3), won / runs * 100, lost / runs * 100, contact, dealt, tn)
			end
		end
		print(line .. string.format("|| %3.0f%%", all))
	end
	end
	end
end
