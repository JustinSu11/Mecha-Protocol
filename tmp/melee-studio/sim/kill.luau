--!nocheck
-- How much damage each mech takes until it explodes, and how fast it loses its weapons and movement, from one side.
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local MechLayout = require("../../../src/shared/MechLayout")
local MechStats = require("../../../src/shared/MechStats")
local Damage = require("../../../src/shared/Damage")
local Duel = require("./duel")
local V = require("./variants")(builds, MechLayout)
for _, name in string.split(require("@lune/process").args[1], ",") do
	local b = V[name] or builds[name]
	for _, enemy in { "gunCar", "gunWalker" } do
		local taken, n, dealt, m, t1 = 0, 0, 0, 0, 0
		for k = 1, 60 do
			local r = Duel.run(b, builds[enemy], { miss = 2, reaction = 0.4, holds = 1e9, chase = true, sinks = true, apart = 350, cut = 42 }, k)
			if r.lost then taken += r.taken; n += 1; t1 += r.t end
			if r.won then dealt += r.dealt; m += 1 end
		end
		print(name, enemy, string.format("lost %d after taking %.0f in %.1f s; won %d after dealing %.0f", n, taken / math.max(n, 1), t1 / math.max(n, 1), m, dealt / math.max(m, 1)))
	end
end
