--!nocheck
-- The two ready-made mechs against mechs with guns and as much Power. usage: lune run final <json of buzzsaw> <runs>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local a = require("@lune/process").args
local G, L = require("./genome"), require("./sawlib")
local Damage = require("../../../src/shared/Damage")
local Duel = require("./duel")
local runs = tonumber(a[2])
if a[5] then require("../../../src/shared/Saw").REACH = tonumber(a[5]) end
local g = serde.decode("json", fs.readFile(a[1]))
local buzz = require("../../../src/shared/ReadyBuilds").find("ready-buzzsaw").build
-- The same body with four machine guns on its sides instead of blades, and cubes for the rest of the Power.
local function twin()
	local parts = {}
	for _, p in G.parts(g) do if p[1] ~= "JunkBlade" then table.insert(parts, p) end end
	local y = 2
	for _, dy in { 0, 1 } do
		for _, x in { 1, 3 } do
			local try = table.clone(parts)
			table.insert(try, { "JunkMachineGun", x, 3 + dy, -2, 4 }); table.insert(try, { "JunkMachineGun", -1 - x, 3 + dy, -2, 3, 2 })
			local ok, b = pcall(L.V.list, try)
			if ok and #require("../../../src/shared/MechLayout").problems(b) == 0 then parts = try; break end
		end
	end
	local now = L.V.list(parts)
	for y = 1, 7 do for z = -3, 2 do for _, x in { 0, -1, 1, -2, 2, -3 } do
		if L.power(now) + 15 <= L.power(buzz) then
			table.insert(parts, { "CompactJunkCube", x, y, z, 1 })
			local ok, b = pcall(L.V.list, parts)
			if ok and #require("../../../src/shared/MechLayout").problems(b) == 0 then now = b else table.remove(parts) end
		end
	end end end
	return now
end
local own = twin()
local function guns(b) local n = 0 for _, p in b do n += if p.id == "JunkMachineGun" then 1 else 0 end return n end
print("Buzzsaw", L.power(buzz), Damage.wholeHealth(Damage.new(buzz)), "twin", L.power(own), Damage.wholeHealth(Damage.new(own)), guns(own), "guns, walker", L.power(L.walker), Damage.wholeHealth(Damage.new(L.walker)))
fs.writeFile("/tmp/enemies.json", serde.encode("json", { gunCarBig = own, gunWalkerBig = L.walker, gunCar = L.builds.gunCar, gunWalker = L.builds.gunWalker }))
local function row(name, b, enemies, o)
	for _, level in { "best", "medium" } do
		local line = ""
		for _, e in enemies do
			for _, how in { { 1514 }, { 700 }, { 350 }, { 1514, true } } do
				local won, lost = 0, 0
				for r = 1, runs do
					local good = level == "best"
					local d = Duel.run(b, e[2], { miss = if good then 2 else 5, reaction = if good then 0.4 else 0.95, holds = if good then 1e9 else 2.15, chase = true, smart = true, sinks = true, cut = tonumber(a[4]), apart = how[1], cloak = how[2] }, r)
					won += if d.won then 1 else 0; lost += if d.lost then 1 else 0
				end
				line ..= string.format(" %3.0f:%-3.0f", won / runs * 100, lost / runs * 100)
			end
			line ..= " | "
		end
		print(string.format("%-9s %-7s far, 700, 350, cloaked  %s", name, level, line))
	end
end
row("Buzzsaw", buzz, { { "own", own }, { "walker", L.walker } })
if a[3] then row("Gorilla", L.builds.gorilla, { { "car", L.builds.gunCar }, { "walker", L.builds.gunWalker } }) end
