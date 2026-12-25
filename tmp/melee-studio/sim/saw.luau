--!nocheck
-- Choices for the new Buzzsaw. usage: lune run saw <part> <of> <runs>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local MechLayout = require("../../../src/shared/MechLayout")
local MechStats = require("../../../src/shared/MechStats")
local Damage = require("../../../src/shared/Damage")
local Parts = require("../../../src/shared/Parts")
local Duel = require("./duel")
local V = require("./variants")(builds, MechLayout)
local a = require("@lune/process").args
local CF, C = "CompactJunkFrame", "CompactJunkCube"
local function power(b) local n = 0 for _, p in b do n += Parts.list[p.id].power end return n end
local function wheels(p, out)
	for _, z in { 2, -2 } do for _, side in { { 1, 4, 2 }, { -2, 3, -3 } } do
		table.insert(p, { C, side[1], 0, z, side[2] }); table.insert(p, { "JunkWheel", side[1], -1, z, 2 })
		if out then table.insert(p, { C, side[3], 0, z, side[2] }); table.insert(p, { "JunkWheel", side[3], -1, z, 2 }) end
	end end
end
local function thr(p, n, y) for k = 1, n do local at = ({ { -1, 0 }, { 0, 0 }, { -1, 1 }, { 0, 1 } })[k]; table.insert(p, { "JunkThruster", at[1], y + at[2], 1, 6 }) end end
local S = {}
local function shape(name, frames, blades, n, out) S[name] = { frames = frames, blades = blades, n = n, out = out } end
local base = { { -1, 0, 0 }, { -1, 0, 2 }, { -1, 0, -2 }, { -1, 2, -2 }, { -1, 4, -2 }, { -1, 2, 0 } }
local function with(...) local t = table.clone(base) for _, f in { ... } do table.insert(t, f) end return t end
local wings = with({ 1, 2, -2 }, { -3, 2, -2 })
local high = with({ 1, 3, -2 }, { -3, 3, -2 })
local both = with({ 1, 2, -2 }, { -3, 2, -2 }, { 1, 4, -2 }, { -3, 4, -2 })
local tail = with({ 1, 2, -2 }, { -3, 2, -2 }, { -1, 2, 2 })
local mid = { { 0, 0 }, { -1, 0 }, { 0, 2 }, { -1, 2 }, { 0, 4 }, { -1, 4 } }
local function blades(...) local t = table.clone(mid) for _, f in { ... } do table.insert(t, f); table.insert(t, { -1 - f[1], f[2] }) end return t end
for _, n in { 2, 3, 4 } do
	shape("wings+side3 t" .. n, wings, blades({ 1, 3 }), n, true)
	shape("wings+side2 t" .. n, wings, blades({ 1, 2 }), n, true)
	shape("wings+out3 t" .. n, wings, blades({ 2, 3 }), n, true)
	shape("wings+2x t" .. n, wings, blades({ 1, 2 }, { 2, 3 }), n, true)
	shape("high+side4 t" .. n, high, blades({ 1, 4 }), n, true)
	shape("high+side3 t" .. n, high, blades({ 1, 3 }), n, true)
	shape("both+side3 t" .. n, both, blades({ 1, 3 }), n, true)
	shape("both+2x t" .. n, both, blades({ 1, 3 }, { 1, 5 }), n, true)
	shape("wings4w t" .. n, wings, blades({ 1, 3 }), n, false)
	shape("base+6 t" .. n, base, blades(), n, true)
end
local FREE = {}
for y = 2, 7 do for z = -3, 2 do for _, x in { 0, -1, 1, -2, 2, -3 } do table.insert(FREE, { x, y, z }) end end end
-- The same body with four machine guns on its sides and cubes for the rest.
local function twin(s, goal)
	local p = {}
	for _, f in s.frames do table.insert(p, { CF, f[1], f[2], f[3] }) end
	wheels(p, s.out); thr(p, s.n, 2)
	local edge = if #s.frames > 6 then 3 else 1
	for _, y in { s.frames[7] and s.frames[7][2] or 2, (s.frames[7] and s.frames[7][2] or 2) + 1 } do
		table.insert(p, { "JunkMachineGun", edge, y, -2, 4 }); table.insert(p, { "JunkMachineGun", -1 - edge, y, -2, 3, 2 })
	end
	local now = V.list(p)
	for _, c in FREE do
		if power(now) + 15 > goal then break end
		table.insert(p, { C, c[1], c[2], c[3], 1 })
		local ok, b = pcall(V.list, p)
		if ok and #MechLayout.problems(b) == 0 then now = b else table.remove(p) end
	end
	return now
end
V.twin, V.shapes = twin, S
local names = {} for name in S do table.insert(names, name) end table.sort(names)
-- A walker with as much Power: four machine guns on broad shoulders, legs and armor.
local walker
do
	local p = { { CF, -1, 0, 0 }, { CF, 1, 0, 0 }, { CF, -3, 0, 0 }, { CF, -1, 2, 0 }, { CF, 1, 2, 0 }, { CF, -3, 2, 0 }, { "JunkLeg", 1, -1, 0, 2 }, { "JunkLeg", -2, -1, 0, 2 }, { CF, -1, 2, -2 }, { CF, -1, 0, -2 }, { CF, 1, 2, -2 }, { CF, -3, 2, -2 }, { CF, -1, 4, 0 }, { CF, -1, 2, 2 }, { CF, 1, 0, -2 }, { CF, -3, 0, -2 }, { "JunkThruster", 1, 2, 1, 6 }, { "JunkThruster", -2, 2, 1, 6 } }
	for _, y in { 2, 3 } do table.insert(p, { "JunkMachineGun", 3, y, 0, 4 }); table.insert(p, { "JunkMachineGun", -4, y, 0, 3, 2 }) end
	walker = V.list(p)
	local pr = MechLayout.problems(walker)
	if a[1] == "0" then local st = MechStats.of(walker) print("0 walker", power(walker), st.weight, st.carry, table.concat(pr, ", ")) end
end
for k, name in names do
	if k % tonumber(a[2]) ~= tonumber(a[1]) then continue end
	local s = S[name]
	local p = {}
	for _, f in s.frames do table.insert(p, { CF, f[1], f[2], f[3] }) end
	wheels(p, s.out); thr(p, s.n, 2)
	for _, c in s.blades do table.insert(p, { "JunkBlade", c[1], c[2], -4, 5 }) end
	local ok, build = pcall(V.list, p)
	if not ok then print("0 bad", name, build) continue end
	local problems = MechLayout.problems(build)
	if #problems > 0 then print("0 problem", name, problems[1]) continue end
	local st, pw = MechStats.of(build), power(build)
	local ok2, enemy = pcall(twin, s, pw)
	if not ok2 then print("0 no twin", name, enemy) continue end
	local line, sum = "", 0
	for _, e in { enemy, walker } do
		for _, how in { { 1514 }, { 700 }, { 350 }, { 1514, true } } do
			local won = 0
			for r = 1, tonumber(a[3]) do won += if Duel.run(build, e, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, apart = how[1], cloak = how[2] }, r).won then 1 else 0 end
			line ..= string.format("%4.0f", won / tonumber(a[3]) * 100); sum += won / tonumber(a[3]) * 100
		end
		line ..= " |"
	end
	print(string.format("%5.1f %s %-16s Power %d enemy %d health %d weight %d/%d push %d", sum / 8, line, name, pw, power(enemy), Damage.wholeHealth(Damage.new(build)), st.weight, st.carry, -st.push.z))
end
