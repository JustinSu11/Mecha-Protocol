--!nocheck
-- Gorillas from a few choices, each against the same body with four machine guns. usage: lune run ape <part> <of> <runs>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local MechLayout = require("../../../src/shared/MechLayout")
local MechStats = require("../../../src/shared/MechStats")
local Damage = require("../../../src/shared/Damage")
local Parts = require("../../../src/shared/Parts")
local Duel = require("./duel")
local V = require("./variants")(builds, MechLayout)
local a = require("@lune/process").args
local CF = "CompactJunkFrame"
local function power(b) local n = 0 for _, p in b do n += Parts.list[p.id].power end return n end
local function body(o)
	-- Hips, belly, chest and two broad shoulders. The legs stand under the hips' sides.
	local p = { { CF, -1, 0, 0 }, { CF, 1, 0, 0 }, { CF, -3, 0, 0 }, { CF, -1, 2, 0 }, { CF, 1, 2, 0 }, { CF, -3, 2, 0 }, { "JunkLeg", 1, -1, 0, 2 }, { "JunkLeg", -2, -1, 0, 2 } }
	if o.chest then table.insert(p, { CF, -1, 2, -2 }); table.insert(p, { CF, -1, 0, -2 }) end
	if o.back then table.insert(p, { CF, -1, 2, 2 }) end
	if o.breast then table.insert(p, { CF, 1, 2, -2 }); table.insert(p, { CF, -3, 2, -2 }) end
	if o.head then table.insert(p, { CF, -1, 4, 0 }) end
	local z = if o.back then 3 else 1
	local spots = if o.back then { { -1, 2, 3 }, { 0, 2, 3 }, { 1, 2, 1 }, { -2, 2, 1 }, { 2, 2, 1 }, { -3, 2, 1 } } else { { -1, 2, 1 }, { 0, 2, 1 }, { 1, 2, 1 }, { -2, 2, 1 }, { -1, 3, 1 }, { 0, 3, 1 } }
	for k = 1, o.thrusters do local s = spots[k]; table.insert(p, { "JunkThruster", s[1], s[2], s[3], 6 }) end
	return p
end
local all = {}
for _, chest in { true, false } do for _, back in { true, false } do for _, breast in { true, false } do for _, head in { true, false } do for _, thrusters in { 2, 4, 6 } do
	table.insert(all, { chest = chest, back = back, breast = breast, head = head, thrusters = thrusters })
end end end end end
for k, o in all do
	if k % tonumber(a[2]) ~= tonumber(a[1]) then continue end
	local mine, theirs = body(o), body(o)
	for _, z in { -2, 1 } do table.insert(mine, { "JunkFist", 3, 2, z, 4 }); table.insert(mine, { "JunkFist", -4, 2, z, 3 }) end
	local ok, build = pcall(V.list, mine)
	if not ok then
		mine = body(o)
		for _, z in { -1, 1 } do table.insert(mine, { "JunkFist", 3, 2, z, 4 }); table.insert(mine, { "JunkFist", -4, 2, z, 3 }) end
		ok, build = pcall(V.list, mine)
	end
	if not ok then if k < 5 then print("bad", build) end continue end
	local problems = MechLayout.problems(build)
	if #problems > 0 then if k < 9 then print("problem", problems[1]) end continue end
	local pw, stats = power(build), MechStats.of(build)
	if pw > 2390 or stats.weight + 20 > stats.carry then if k < 9 then print("heavy", pw, stats.weight) end continue end
	for _, y in { 2, 3 } do table.insert(theirs, { "JunkMachineGun", 3, y, 0, 4 }); table.insert(theirs, { "JunkMachineGun", -4, y, 0, 3, 2 }) end
	local enemy = V.list(theirs)
	local line, sum = "", 0
	for _, fist in { 107, 128, 149 } do
		line ..= string.format("| %d ", fist)
		for _, e in { enemy, builds.gunCar } do
		for _, how in { { 1514 }, { 700 }, { 1514, true } } do
			local won = 0
			for s = 1, tonumber(a[3]) do
				won += if Duel.run(build, e, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, apart = how[1], cloak = how[2], fist = fist }, s).won then 1 else 0
			end
			line ..= string.format("%3.0f ", won / tonumber(a[3]) * 100); sum += won
		end
		line ..= "/ "
		end
	end
	print(string.format("%4d %s| chest %-5s back %-5s breast %-5s head %-5s thr %d | Power %d enemy %d health %d weight %d/%d push %d", sum, line, tostring(o.chest), tostring(o.back), tostring(o.breast), tostring(o.head), o.thrusters, pw, power(enemy), Damage.wholeHealth(Damage.new(build)), stats.weight, stats.carry, -stats.push.z))
end
