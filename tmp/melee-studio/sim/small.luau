--!nocheck
-- How fast small mechs die, from the first hit on them, to each attacker. The small one is the target of `Duel`.
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local Bots = require("../../../src/server/BotBuilds")
local V = require("./variants")(builds, require("../../../src/shared/MechLayout"))
local Duel = require("./duel")
local targets = { builds.starter, builds.guns }
for _, b in Bots.list do table.insert(targets, b) end
V.new = require("./genome").build(serde.decode("json", fs.readFile("/tmp/g3.json")))
builds.gunCarBig = serde.decode("json", fs.readFile("/tmp/enemies.json")).gunCarBig
local a = require("@lune/process").args

local function show(name, times)
	table.sort(times)
	local function under(s) local n = 0 for _, t in times do n += if t < s then 1 else 0 end return n / #times * 100 end
	print(string.format("%-22s middle %4.1f s, under 3 s %3.0f%%, under 5 s %3.0f%%, under 8 s %3.0f%%  (%d kills)", name, times[math.ceil(#times / 2)], under(3), under(5), under(8), #times))
end
if a[2] then require("../../../src/shared/Saw").REACH = tonumber(a[2]) end
for _, c in { { "buzzsaw" }, { "new" }, { "gorilla" } } do
	local times = {}
	for _, target in targets do
		for s = 1, 25 do
			local r = Duel.run(V[c[1]] or builds[c[1]], target, { miss = 5, reaction = 1, holds = 1e9, chase = true, smart = true, cloak = true, fist = tonumber(a[3]), lead = if c[1] == "gorilla" then 1 else nil, sinks = true, cut = tonumber(a[1]) }, s)
			if r.won then table.insert(times, r.t - r.first) end
		end
	end
	show(c[1], times)
end
-- The gun mechs against them, by swapping the sides: the small mech drives up to them without a weapon that reaches.
for _, gun in { "gunCar", "gunCarBig" } do for _, miss in { 2, 5 } do
	local times = {}
	for _, target in targets do
		for s = 1, 25 do
			local r = Duel.run(target, builds[gun], { miss = miss, reaction = 0.4, holds = 1e9, apart = 500 }, s)
			if r.lost then table.insert(times, r.t - 0.4) end
		end
	end
	show(gun .. " miss " .. miss, times)
end end
