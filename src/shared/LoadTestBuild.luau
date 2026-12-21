--!strict
-- A valid mech with as many parts as the rules allow, for measuring how many mechs a server can run.
local BuildEdit = require("./BuildEdit")
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local StarterKit = require("./StarterKit")

-- Tries part `id` on every free side of every part that holds things, once around. Returns whether one went on.
local function grow(build: BuildRules.Build, id: string): (BuildRules.Build, boolean)
	local owned = { [id] = math.huge }
	local each = MechLayout.cells(build)
	for holder, placed in build do
		if MechLayout.holds(placed.id) then
			for _, c in each[holder] do
				for face = 1, 6 do
					local out = MechLayout.faceOut(face)
					local at = { cell = { x = c.x + out.x, y = c.y + out.y, z = c.z + out.z }, face = face }
					local steps = BuildEdit.plan(build, MechLayout.place(build), id, at, 0, false, owned)
					if not steps[1].blocked then
						local grown = BuildEdit.commit(build, id, steps)
						if #MechLayout.problems(grown) == 0 then
							return grown, true
						end
					end
				end
			end
		end
	end
	return build, false
end

-- Grows the starter mech outward on the grid with frames, then plates where frames no longer fit.
return function(): BuildRules.Build
	local build = table.clone(StarterKit.build)
	for _, id in { "JunkFrame", "JunkPlate" } do
		local grew = true
		while grew and #build < BuildRules.MAX_PARTS do
			build, grew = grow(build, id)
		end
	end
	return build
end
