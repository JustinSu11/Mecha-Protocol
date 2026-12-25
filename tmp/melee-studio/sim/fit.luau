--!nocheck
-- How far the simulated Buzzsaw gets from the real one within some seconds, for each delay and lag.
local fs, serde = require("@lune/fs"), require("@lune/serde")
local Duel = require("./duel")
local find = require("../../../src/shared/ReadyBuilds").find
local enemies = serde.decode("json", fs.readFile("/tmp/enemies.json"))
local paths = serde.decode("json", fs.readFile("/tmp/r11/paths.json"))
for _, delay in { 1, 2, 3, 4, 6 } do
	for _, tau in { 0.2, 0.25, 0.3, 0.35, 0.4, 0.5 } do
		local angles, spots, n = 0, 0, 0
		for i, path in paths do
			local first = nil
			for _, row in path.rows do
				if math.sqrt((row[2] - row[7]) ^ 2 + (row[3] - row[8]) ^ 2) < 250 then first = row[1] break end
			end
			local errors = {}
			Duel.run(find("ready-buzzsaw").build, enemies.gunCarBig, { sinks = true, miss = 2, reaction = 999, holds = 1e9, chase = true, smart = true, apart = 2 * path.rows[1][3], follow = path.rows, delay = delay, tau = tau, errors = errors, untilT = first + 2 }, 1)
			for _, e in errors do
				if e[1] > first - 2 then
					angles += e[2] ^ 2; spots += e[3] ^ 2; n += 1
				end
			end
		end
		print(string.format("delay %.2f s lag %.2f s: turned %4.0f degrees off, %4.0f studs off (%d)", delay / 30, tau, math.sqrt(angles / n), math.sqrt(spots / n), n))
	end
end
