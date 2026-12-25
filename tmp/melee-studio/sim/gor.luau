--!nocheck
local fs, serde = require("@lune/fs"), require("@lune/serde")
local L = require("./sawlib")
local Duel = require("./duel")
local gun = require("../../../src/shared/Parts").list.JunkFist.gun
local a = require("@lune/process").args
gun.damage, gun.energy = tonumber(a[1]), tonumber(a[2])
require("../../../src/shared/Parts").list.JunkFist.health = tonumber(a[5] or "244")
for _, level in { "best", "medium" } do
	local line, good = "", level == "best"
	for _, e in { L.builds.gunCar, L.builds.gunWalker } do
		for _, how in { { 1514 }, { 700 }, { 350 }, { 1514, true }, { 700, true } } do
			local won, dealt, punches, t, taken = 0, 0, 0, 0, 0
			for r = 1, 40 do
				local d = Duel.run(L.builds.gorilla, e, { miss = if good then 2 else 5, reaction = if good then 0.4 else 0.95, holds = if good then 1e9 else 2.15, chase = true, smart = true, apart = how[1], cloak = how[2], arc = tonumber(a[3] or "45"), reach = tonumber(a[4] or "70") }, r)
				won += if d.won then 1 elseif d.lost then 0 else 0.5; dealt += d.dealt / 40; t += (d.t - (d.first or d.t)) / 40; taken += d.taken / 40
			end
			line ..= string.format(" %3.0f (%4.0f:%4.0f %2.0fs)", won / 0.4, dealt, taken, t)
		end
		line ..= " |"
	end
	print(table.concat(a, " "), level, line)
end
