--!nocheck
local L = require("./sawlib")
local Duel = require("./duel")
for _, name in { "both+2x t4", "both+side3 t4", "wings+2x t4" } do
	local b = L.build(name)
	for _, how in { { 350 }, { 1514, true } } do
	local sum = { contact = 0, touching = 0, dealt = 0, t = 0, taken = 0, left = 0, other = 0 }
	for s = 1, 40 do local r = Duel.run(b, L.walker, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, apart = how[1], cloak = how[2] }, s) for k in sum do sum[k] += r[k] / 40 end end
	print(string.format("%-14s %s contact %.1f of %.1f s, touching %.1f, dealt %.0f, taken %.0f, left %.2f, other left %.2f", name, tostring(how[1]), sum.contact, sum.t, sum.touching, sum.dealt, sum.taken, sum.left, sum.other))
	end
end
Duel.run(L.build("both+side3 t4"), L.walker, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, apart = 1514, cloak = true, trace = true }, 3)
