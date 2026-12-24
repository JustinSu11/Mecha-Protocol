--!nocheck
-- Builds the whole hangar ring of docs/maps/giant-bay.md: all 32 bays with their docks, and the eight practice arenas.
--
-- Run it in Studio: `require(giant_ring)(workspace.SoloYard, tools)`. `tools` has the other scripts of this folder and what they
-- need: `bay` is giant_bay.luau, `practice` is giant_practice.luau, `dock` is dock.luau, and `meshes`, `ids` and `plan` are what
-- dock.luau wants. `dress`, if there is one, gets (yard, slot, side of the bay with a way into a practice arena, or nil) once
-- each bay stands, for the modeled pieces in front of the plain ones.
-- Running it again replaces only what it made.

local BAYS = 32
-- Each practice arena lies between this bay and the next one, close to where it was in the old ring.
local PRACTICE = { 3, 8, 11, 15, 20, 25, 28, 31 }

return function(yard, tools)
	local ring = yard.HangarRing
	local sides = {}
	for _, slot in PRACTICE do
		sides[slot], sides[slot % BAYS + 1] = "Right", "Left"
	end
	local said = {}
	for slot = 1, BAYS do
		local dock = ring.Docks[string.format("Dock%02d", slot)]
		table.insert(said, tools.bay(yard, slot, { practice = sides[slot] }))
		table.insert(said, tools.dock(dock, tools.meshes, tools.ids, tools.plan, { practice = sides[slot] }))
		if tools.dress then
			tools.dress(yard, slot, sides[slot])
		end
	end
	for index, slot in PRACTICE do
		table.insert(said, tools.practice(yard, slot, string.format("Practice%02d", index)))
	end
	return table.concat(said, "\n")
end
