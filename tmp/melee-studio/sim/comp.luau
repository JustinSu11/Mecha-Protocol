--!nocheck
local L = require("./sawlib")
local Damage = require("../../../src/shared/Damage")
local MechStats = require("../../../src/shared/MechStats")
for _, n in { "gorilla", "gunWalker", "gunCar" } do
	local b, c = L.builds[n], {}
	for _, p in b do c[p.id] = (c[p.id] or 0) + 1 end
	local t = "" for k, v in c do t ..= k .. " x" .. v .. "  " end
	local st = MechStats.of(b)
	print(n, L.power(b), Damage.wholeHealth(Damage.new(b)), st.weight, st.carry, st.speed, t)
	if n == "gorilla" then for i, p in b do print(i, p.id, p.cell.x, p.cell.y, p.cell.z, p.face, p.parent) end end
end
for _, r in { { 1.0 }, {} } do end
