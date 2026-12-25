--!nocheck
-- The eighth Studio turn (melee won 8 of 64 against as much Power) in the simulation: old builds, numbers and bots.
local fs, serde = require("@lune/fs"), require("@lune/serde")
local runs = tonumber(require("@lune/process").args[1])
local Parts = require("../../../src/shared/Parts")
local Saw = require("../../../src/shared/Saw")
local Duel = require("./duel")
local find = require("../../../src/shared/ReadyBuilds").find
local e = serde.decode("json", fs.readFile("/tmp/enemies.json"))
local old = require("../../../src/server/BotBuilds").strong[1]
old = old.build or old
Saw.REACH, Saw.ENERGY = 2, 1.38
Parts.list.JunkFist.health = 244
for _, sinks in { false, true } do
	for _, m in { { "buzzsaw", old, 5 }, { "gorilla", find("ready-gorilla").build, 3 } } do
		for _, level in { "best", "medium" } do
			local line = ""
			for _, enemy in { "gunCar", "gunWalker" } do
				for _, cloak in { false, true } do
					local won = 0
					for r = 1, runs do
						local good = level == "best"
						local d = Duel.run(m[2], e[enemy], { sinks = sinks, room = { 375, 1225 }, cut = 32, fist = 80, bullet = 24, miss = if good then 2 else 5, reaction = if good then 0.4 else 0.95, holds = if good then 1e9 else 2.15, apart = 1500, cloak = cloak }, r)
						won += if d.won then 1 else 0
					end
					line ..= string.format(" %3.0f", won / runs * 100)
				end
			end
			print(if sinks then "sinks" else "solid", m[1], level, "car, car cloaked, walker, walker cloaked:", line, "| Studio", m[3], "of 32")
		end
	end
end
