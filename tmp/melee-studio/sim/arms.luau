--!nocheck
local L = require("./sawlib")
local Duel = require("./duel")
require("../../../src/shared/Parts").list.JunkFist.gun.damage = 128
for name, e in { walker = L.builds.gunWalker, car = L.builds.gunCar } do
	local sum = {}
	local n, thrown, landed = 0, 0, 0
	for s = 1, 20 do
		local d = Duel.run(L.builds.gorilla, e, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, smart = true, apart = 350 }, s)
		thrown += d.thrown; landed += d.landed
		n += d.armN or 0
		for k, c in d.arms or {} do sum[k] = sum[k] or { 0, 0 }; sum[k][1] += c[1]; sum[k][2] += c[2] end
	end
	local line = ""
	for k, c in sum do line ..= string.format(" arm %d: on %.2f reaches %.2f |", k, c[1] / n, c[2] / n) end
	print(name, line, "thrown", thrown, "landed", landed)
end
