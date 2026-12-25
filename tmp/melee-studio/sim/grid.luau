--!nocheck
-- Cars from a few choices, each against the same body with four machine guns. usage: lune run grid <part> <of> <runs>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local MechLayout = require("../../../src/shared/MechLayout")
local MechStats = require("../../../src/shared/MechStats")
local Damage = require("../../../src/shared/Damage")
local Parts = require("../../../src/shared/Parts")
local Duel = require("./duel")
local V = require("./variants")(builds, MechLayout)
local a = require("@lune/process").args
local CF, MF = "CompactJunkFrame", "JunkFrame"
local function power(b) local n = 0 for _, p in b do n += Parts.list[p.id].power end return n end
local BLADES = {
	six = { { 0, 1 }, { -1, 1 }, { 0, 3 }, { -1, 3 }, { 0, 5 }, { -1, 5 } },
	eightwide = { { 0, 1 }, { -1, 1 }, { 1, 2 }, { -2, 2 }, { 0, 3 }, { -1, 3 }, { 0, 5 }, { -1, 5 } },
	tenwide = { { 0, 1 }, { -1, 1 }, { 1, 2 }, { -2, 2 }, { 0, 3 }, { -1, 3 }, { 1, 4 }, { -2, 4 }, { 0, 5 }, { -1, 5 } },
	twelve = { { 0, 1 }, { -1, 1 }, { 1, 2 }, { -2, 2 }, { 0, 3 }, { -1, 3 }, { 1, 4 }, { -2, 4 }, { 0, 5 }, { -1, 5 }, { 2, 3 }, { -3, 3 } },
}
local function body(o)
	local H, W = o.hull, o.wall
	local p = { { H, -1, 0, 0 }, { H, -1, 0, 2 }, { H, -1, 0, -2 }, { W, -1, 2, -2 }, { W, -1, 4, -2 }, { W, 1, 2, -2 }, { W, -3, 2, -2 } }
	if o.shoulders then table.insert(p, { W, 1, 4, -2 }); table.insert(p, { W, -3, 4, -2 }) end
	table.insert(p, { H, -1, 2, 0 })
	if o.deep then table.insert(p, { H, -1, 4, 0 }) end
	for _, z in { 2, -2 } do
		for _, side in { { 1, 4, 2 }, { -2, 3, -3 } } do
			table.insert(p, { "CompactJunkCube", side[1], 0, z, side[2] })
			table.insert(p, { "JunkWheel", side[1], -1, z, 2 })
			if o.wheels == 8 then
				table.insert(p, { "CompactJunkCube", side[3], 0, z, side[2] })
				table.insert(p, { "JunkWheel", side[3], -1, z, 2 })
			end
		end
	end
	for k = 1, o.thrusters do
		local at = ({ { -1, 2, 1 }, { 0, 2, 1 }, { -1, 3, 1 }, { 0, 3, 1 } })[k]
		table.insert(p, { "JunkThruster", at[1], at[2], at[3], 6 })
	end
	return p
end
local all = {}
for _, blades in { "six", "eightwide", "tenwide", "twelve" } do
	for _, hull in { CF, MF } do
		for _, wall in { CF, MF } do
			for _, shoulders in { false, true } do
				for _, deep in { false, true } do
					for _, wheels in { 4, 8 } do
						for _, thrusters in { 2, 4 } do
							table.insert(all, { blades = blades, hull = hull, wall = wall, shoulders = shoulders, deep = deep, wheels = wheels, thrusters = thrusters })
						end
					end
				end
			end
		end
	end
end
local FILL = { { -1, 4, 0 }, { 1, 2, 0 }, { -3, 2, 0 }, { 1, 4, 0 }, { -3, 4, 0 }, { 1, 4, -2 }, { -3, 4, -2 } }
for k, o in all do
	if k % tonumber(a[2]) ~= tonumber(a[1]) then continue end
	local mine = body(o)
	for _, c in BLADES[o.blades] do table.insert(mine, { "JunkBlade", c[1], c[2], -4, 5 }) end
	local ok, build = pcall(V.list, mine)
	if not ok or #MechLayout.problems(build) > 0 then continue end
	local pw, stats = power(build), MechStats.of(build)
	if pw > 2390 or stats.weight + 20 > stats.carry then continue end
	local theirs = body(o)
	for _, y in { 2, 3 } do table.insert(theirs, { "JunkMachineGun", 3, y, -2, 4 }); table.insert(theirs, { "JunkMachineGun", -4, y, -2, 3, 2 }) end
	-- As much Power as the blades cost, in cubes.
	local cubes = math.floor((pw - power(V.list(theirs))) / 15)
	local enemy = nil
	do
		local free = {}
		for y = 2, 7 do for z = -3, 2 do for _, x in { 0, -1, 1, -2 } do table.insert(free, { x, y, z }) end end end
		local current = V.list(theirs)
		for _, c in free do
			if cubes <= 0 then break end
			local parts = table.clone(theirs); table.insert(parts, { "CompactJunkCube", c[1], c[2], c[3], 1 })
			local good, b = pcall(V.list, parts)
			if good and #MechLayout.problems(b) == 0 then theirs, enemy = parts, b; cubes -= 1 end
		end
		enemy = enemy or current
	end
	local res = {}
	for _, e in { enemy } do
		for _, apart in { 1514, 700 } do
			local won = 0
			for s = 1, tonumber(a[3]) do
				local r = Duel.run(build, e, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, apart = apart }, s)
				won += if r.won then 1 else 0
			end
			table.insert(res, won / tonumber(a[3]) * 100)
		end
		local won = 0
		for s = 1, tonumber(a[3]) do
			won += if Duel.run(build, e, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, cloak = true }, s).won then 1 else 0
		end
		table.insert(res, won / tonumber(a[3]) * 100)
	end
	print(string.format("%5.1f  open %3.0f near %3.0f cloak %3.0f | %-9s hull %s wall %s shoulders %-5s deep %-5s wheels %d thr %d | Power %d enemy %d health %d weight %d/%d push %d", (res[1] + res[2] + res[3]) / 3, res[1], res[2], res[3], o.blades, string.sub(o.hull, 1, 1), string.sub(o.wall, 1, 1), tostring(o.shoulders), tostring(o.deep), o.wheels, o.thrusters, pw, power(enemy), Damage.wholeHealth(Damage.new(build)), stats.weight, stats.carry, -stats.push.z))
end
