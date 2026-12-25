--!nocheck
-- How far from an enemy a blade may cut: old and new builds against guns with as much Power, at several distances.
-- usage: lune run reach <reach> <runs> <old rules?>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local a = require("@lune/process").args
local G, L = require("./genome"), require("./sawlib")
local Duel = require("./duel")
local Damage = require("../../../src/shared/Damage")
require("../../../src/shared/Saw").REACH = tonumber(a[1])
require("../../../src/shared/Parts").list.JunkFist.gun.damage = 128
local runs = tonumber(a[2])
local big = serde.decode("json", fs.readFile("/tmp/enemies.json"))
local g2 = G.build(serde.decode("json", fs.readFile("/tmp/g2.json")))
local small = { L.builds.gunCar, L.builds.gunWalker }
for _, row in { { "old", L.builds.buzzsaw, small }, { "b2t", L.V.b2t, small }, { "b4t6", L.V.b4t6, small }, { "new", g2, { big.gunCarBig, big.gunWalkerBig } } } do
	for _, level in { "best", "medium" } do
		local line, good = "", level == "best"
		for _, e in row[3] do
			for _, how in { { 1514 }, { 700 }, { 350 }, { 1514, true } } do
				local won = 0
				for r = 1, runs do
					local d = Duel.run(row[2], e, { miss = if good then 2 else 5, reaction = if good then 0.4 else 0.95, holds = if good then 1e9 else 2.15, chase = a[3] == nil, smart = a[3] == nil, apart = how[1], cloak = how[2] }, r)
					won += if d.won then 1 elseif d.lost then 0 else 0.5
				end
				line ..= string.format(" %3.0f", won / runs * 100)
			end
			line ..= " |"
		end
		print(string.format("reach %4s %-5s %5d Power %-7s far 700 350 cloaked: %s", a[1], row[1], L.power(row[2]), level, line))
	end
end
