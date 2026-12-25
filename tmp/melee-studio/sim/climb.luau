--!nocheck
-- Looks for a better Buzzsaw by changing one thing at a time. usage: lune run climb <seed> <seconds> <most Power>
local L = require("./sawlib")
local MechLayout = require("../../../src/shared/MechLayout")
local MechStats = require("../../../src/shared/MechStats")
local Damage = require("../../../src/shared/Damage")
local Duel = require("./duel")
local a = require("@lune/process").args
require("../../../src/shared/Saw").REACH = 3
local seed, seconds, most = tonumber(a[1]), tonumber(a[2]), tonumber(a[3])
local CF, MF, C = "CompactJunkFrame", "JunkFrame", "CompactJunkCube"
local car = L.twin(L.S["wings+side2 t2"], 2310)
-- Pairs of frames, by the right one. The middle column is its own mirror image.
local MID = { { 0, 0 }, { 0, 2 }, { 0, -2 }, { 2, -2 }, { 4, -2 }, { 2, 0 }, { 4, 0 }, { 2, 2 }, { 6, -2 } }
local SIDE = { { 1, -2 }, { 2, -2 }, { 3, -2 }, { 4, -2 }, { 5, -2 }, { 2, 0 }, { 3, 0 }, { 4, 0 } }
local function parts(g)
	local p = {}
	for k, f in MID do if g.mid[k] then table.insert(p, { if g.mid[k] == 2 then MF else CF, -1, f[1], f[2] }) end end
	for k, f in SIDE do if g.side[k] then local id = if g.side[k] == 2 then MF else CF; table.insert(p, { id, 1, f[1], f[2] }); table.insert(p, { id, -3, f[1], f[2] }) end end
	for _, z in { 2, -2 } do for _, s in { { 1, 4, 2 }, { -2, 3, -3 } } do
		table.insert(p, { C, s[1], 0, z, s[2] }); table.insert(p, { "JunkWheel", s[1], -1, z, 2 })
		if g.wheels == 8 or (g.wheels == 6 and z == g.outer) then table.insert(p, { C, s[3], 0, z, s[2] }); table.insert(p, { "JunkWheel", s[3], -1, z, 2 }) end
	end end
	for _, t in g.thr do table.insert(p, { "JunkThruster", t[1], t[2], t[3], 6 }); table.insert(p, { "JunkThruster", -1 - t[1], t[2], t[3], 6 }) end
	for _, b in g.blades do table.insert(p, { "JunkBlade", b[1], b[2], -4, 5 }); table.insert(p, { "JunkBlade", -1 - b[1], b[2], -4, 5 }) end
	return p
end
local function build(g)
	local ok, b = pcall(L.V.list, parts(g))
	if not ok or L.power(b) > most or #MechLayout.problems(b) > 0 then return nil end
	local st = MechStats.of(b)
	if st.weight + 20 > st.carry then return nil end
	return b, st
end
local function score(b, n, first)
	local all, line = 0, ""
	for _, e in { car, L.walker } do
		for _, how in { { 1514 }, { 700 }, { 350 }, { 1514, true } } do
			local won = 0
			for r = first, first + n - 1 do
				local d = Duel.run(b, e, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, smart = true, sinks = true, cut = 24, apart = how[1], cloak = how[2] }, r)
				won += if d.won then 1 elseif d.lost then 0.3 * (1 - d.other) else 0.3
			end
			all += won / n / 8; line ..= string.format("%4.0f", won / n * 100)
		end
		line ..= " |"
	end
	return all * 100, line
end
local state = seed * 977 + 12345
local function R(low, high)
	state = (state * 1103515245 + 12345) % 2147483648
	local share = math.floor(state / 65536) / 32768
	return if low then low + math.floor(share * (high - low + 1)) else share
end
local function copy(g) return { mid = table.clone(g.mid), side = table.clone(g.side), wheels = g.wheels, outer = g.outer, thr = table.clone(g.thr), blades = table.clone(g.blades) } end
local function change(g)
	local n = copy(g)
	for _ = 1, R(1, 3) do
		local k = R(1, 8)
		if k == 1 then local i = R(1, #MID); if i > 3 then n.mid[i] = ({ false, 1, 2 })[R(1, 3)] or nil else n.mid[i] = R(1, 2) end
		elseif k <= 3 then local i = R(1, #SIDE); n.side[i] = ({ false, 1, 2 })[R(1, 3)] or nil
		elseif k == 4 then n.wheels = ({ 4, 6, 8 })[R(1, 3)]; n.outer = if R() < 0.5 then 2 else -2
		elseif k == 5 then
			if #n.thr > 0 and R() < 0.5 then table.remove(n.thr, R(1, #n.thr)) else table.insert(n.thr, { R(0, 2), R(0, 6), ({ -1, 1, 3 })[R(1, 3)] }) end
		else
			if #n.blades > 1 and R() < 0.5 then table.remove(n.blades, R(2, #n.blades)) end
			if #n.blades < 6 and R() < 0.7 then table.insert(n.blades, { R(0, 2), R(1, 7) }) end
		end
	end
	return n
end
local best = { mid = { 2, 1, 1, 1, 1, 1, 1 }, side = { 1 }, wheels = 6, outer = -2, thr = { { 0, 2, 1 } }, blades = { { 0, 0 }, { 0, 5 }, { 0, 3 }, { 0, 4 }, { 1, 2 } } }
local b0 = assert(build(best))
local top, line = score(b0, 10, 1)
local start, tries, round = os.clock(), 0, 1
while os.clock() - start < seconds do
	local g = change(best)
	local b, st = build(g)
	if b then
		tries += 1
		local s = score(b, 4, 1000 + tries * 10)
		if s > top - 4 then
			local s2, l2 = score(b, 14, 1 + round * 20)
			local old = score(build(best), 14, 1 + round * 20)
			round += 1
			if s2 > old then best, top, line = g, s2, l2 else top = (top + old) / 2 end
		end
	end
end
local b, st = build(best)
local final, l = score(b, 40, 50000)
local serde = require("@lune/serde")
print(string.format("%5.1f %s Power %d health %d weight %d/%d push %d tries %d %s", final, l, L.power(b), Damage.wholeHealth(Damage.new(b)), st.weight, st.carry, -st.push.z, tries, serde.encode("json", best)))
