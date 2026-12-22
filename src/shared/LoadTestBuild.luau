--!strict
-- A valid mech with as many parts as the rules allow, for measuring how many mechs a server can run.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local StarterKit = require("./StarterKit")

-- The box the cubes fill, in cells: as wide and deep as the size limit allows, from just above the starter mech's
-- legs upward.
local LOW = { x = -6, y = -1, z = -6 }
local HIGH = { x = 5, y = 5, z = 5 }

local function inside(c: MechLayout.Cell): boolean
	return c.x >= LOW.x and c.x <= HIGH.x and c.y >= LOW.y and c.y <= HIGH.y and c.z >= LOW.z and c.z <= HIGH.z
end

-- Grows the starter mech outward with Scrap Cubes, one on every free side of a cube or frame, until the part limit.
return function(limit: number?): BuildRules.Build
	local most = limit or BuildRules.MAX_PARTS
	local build = table.clone(StarterKit.build)
	local each, owner = MechLayout.cells(build)
	local queue: { MechLayout.Cell } = {}
	for index, placed in build do
		if MechLayout.holds(placed.id) then
			table.move(each[index], 1, #each[index], #queue + 1, queue)
		end
	end
	local at = 1
	while queue[at] and #build < most do
		local c = queue[at]
		for face = 1, 6 do
			local out = MechLayout.faceOut(face)
			local cell = { x = c.x + out.x, y = c.y + out.y, z = c.z + out.z }
			local key = MechLayout.cellKey(cell)
			if #build < most and inside(cell) and not owner[key] then
				table.insert(build, { id = "JunkCube", cell = cell, face = face })
				owner[key] = #build
				table.insert(queue, cell)
			end
		end
		at += 1
	end
	return (MechLayout.tidy(build))
end
