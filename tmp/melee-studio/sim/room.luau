--!nocheck
-- The ninth Studio turn again: on endless ground, on the Studio floor with its walls, and on floors in between.
-- usage: lune run room <runs>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local runs = tonumber(require("@lune/process").args[1])
local V = require("./sawlib")
local Duel = require("./duel")
local find = require("../../../src/shared/ReadyBuilds").find
local enemies = serde.decode("json", fs.readFile("/tmp/enemies.json"))
local E = { { "Buzzsaw", find("ready-buzzsaw").build, { enemies.gunCarBig, enemies.gunWalkerBig } }, { "Gorilla", find("ready-gorilla").build, { enemies.gunCar, enemies.gunWalker } } }
for _, room in { { "endless" }, { "Studio 690 x 2,370", { 375, 1225 } }, { "1,400 x 2,400", { 730, 1240 } }, { "2,400 x 2,400", { 1230, 1240 } }, { "5,000 x 5,000", { 2530, 2540 } } } do
	for _, m in E do
		for _, level in { "best", "medium" } do
			local line = ""
			for _, e in m[3] do
				for _, how in { { 1500, true }, { 350 }, { 700 }, { 1500 } } do
					local won, lost, whole, n = 0, 0, 0, 0
					for r = 1, runs do
						local good = level == "best"
						local d = Duel.run(m[2], e, { room = room[2], miss = if good then 2 else 5, reaction = if good then 0.4 else 0.95, holds = if good then 1e9 else 2.15, chase = true, smart = true, apart = how[1], cloak = how[2] }, r)
						won += if d.won then 1 else 0; lost += if d.lost then 1 else 0
						if d.whole then whole += d.whole; n += 1 end
					end
					line ..= string.format(" %3.0f:%-3.0f(%3.0f)", won / runs * 100, lost / runs * 100, whole / math.max(n, 1) * 100)
				end
				line ..= " | "
			end
			print(string.format("%-20s %-8s %-7s cloak,350,700,1500 %s", room[1], m[1], level, line))
		end
	end
end
