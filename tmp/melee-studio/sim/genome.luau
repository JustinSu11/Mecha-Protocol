--!nocheck
local L = require("./sawlib")
local CF, MF, C = "CompactJunkFrame", "JunkFrame", "CompactJunkCube"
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
local function fix(t) local n = {} for k, v in t do n[tonumber(k)] = v end return n end
return { parts = parts, build = function(g) g.mid, g.side = fix(g.mid), fix(g.side); return L.V.list(parts(g)) end }
