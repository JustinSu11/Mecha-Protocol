--!nocheck
-- Prints a build of `climb` as a picture in letters, as lines for ReadyBuilds, and what it can do. usage: lune run emit <json file>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local G = require("./genome")
local MechLayout = require("../../../src/shared/MechLayout")
local MechStats = require("../../../src/shared/MechStats")
local Damage = require("../../../src/shared/Damage")
local Parts = require("../../../src/shared/Parts")
local g = serde.decode("json", fs.readFile(require("@lune/process").args[1]))
local b = G.build(g)
local st = MechStats.of(b)
local spots = MechLayout.place(b)
local box = MechLayout.bounds(b, spots)
local n = 0 for _, p in b do n += Parts.list[p.id].power end
print("Power", n, "health", Damage.wholeHealth(Damage.new(b)), "weight", st.weight, "of", st.carry, "speed", st.speed, "push", -st.push.z, "turn", st.turnRate)
print("problems", table.concat(MechLayout.problems(b), ", "))
for k, v in box do print(k, v) end
-- What the loss of one part takes along.
local links = MechLayout.links(b)
local function isBlade(i) return Parts.jobs[b[i].id] == "Blade" end
for gone in b do
	local seen, most = { [gone] = true }, 0
	for start in b do if not seen[start] then
		seen[start] = true
		local piece, k, blades, size = { start }, 1, 0, 0
		while piece[k] do
			blades += if isBlade(piece[k]) then 1 else 0; size += 1
			for _, o in links[piece[k]] do if not seen[o] then seen[o] = true; table.insert(piece, o) end end
			k += 1
		end
		if size > most then most = size; blades_ = blades end
	end end
	local all = 0 for i in b do all += if isBlade(i) then 1 else 0 end
	if all - blades_ > 1 or #b - most > 3 then print("without", b[gone].id, b[gone].cell.x, b[gone].cell.y, b[gone].cell.z, "it loses", all - blades_, "of", all, "blades and", #b - most, "parts") end
end
for i, p in b do
	print(string.format('\t\t\t{ id = "%s"%s, cell = { x = %d, y = %d, z = %d }, face = %d%s%s },', p.id, if p.parent then ", parent = " .. p.parent else "", p.cell.x, p.cell.y, p.cell.z, p.face, if p.turn then ", turn = " .. p.turn else "", if p.grid then ", grid = 10" else ""))
end
