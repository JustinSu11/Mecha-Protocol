--!nocheck
local fs, serde = require("@lune/fs"), require("@lune/serde")
local G, L = require("./genome"), require("./sawlib")
local Duel = require("./duel")
local Saw = require("../../../src/shared/Saw")
local g2 = G.build(serde.decode("json", fs.readFile("/tmp/g2.json")))
local walker = serde.decode("json", fs.readFile("/tmp/enemies.json")).gunWalkerBig
local a = require("@lune/process").args
if a[1] then
	for _, e in { { 2, 1.38 }, { 5, 1.38 }, { 5, 0.92 }, { 5, 0.69 }, { 8, 1.38 }, { 8, 0.69 } } do
		Saw.REACH, Saw.ENERGY = e[1], e[2]
		local line = ""
		for _, how in { { 1514 }, { 700 }, { 350 }, { 1514, true } } do
			local won, dealt, hit, t, first = 0, 0, 0, 0, 0
			for r = 1, 40 do local d = Duel.run(g2, walker, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, apart = how[1], cloak = how[2] }, r); won += d.won and 1 or 0; dealt += d.dealt / 40; hit += d.contact / 40; t += d.t / 40; first += (d.first or 0) / 40 end
			line ..= string.format(" | won %3.0f dealt %5.0f contact %4.1f of %4.1f s", won / 0.4, dealt, hit, t - first)
		end
		print(e[1], e[2], line)
	end
else
	Saw.REACH = 5
	for s = 1, 12 do local d = Duel.run(g2, walker, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, apart = 1514, cloak = true }, s); if not d.won then Duel.run(g2, walker, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, apart = 1514, cloak = true, trace = true }, s); break end end
end
