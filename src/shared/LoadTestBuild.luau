--!strict
-- A valid mech with as many parts as the rules allow, for measuring how many mechs a server can run.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local Parts = require("./Parts")
local StarterKit = require("./StarterKit")

-- Grows the starter mech outward, with frames where they fit and plates on the ends.
return function(): BuildRules.Build
	local build = table.clone(StarterKit.build)
	local taken: { [string]: boolean } = {}
	for _, placed in build do
		taken[`{placed.parent}:{placed.snap}`] = true
	end
	local parent = 1
	while parent <= #build and #build < BuildRules.MAX_PARTS do
		for snap in Parts.list[build[parent].id].snaps do
			if #build < BuildRules.MAX_PARTS and not taken[`{parent}:{snap}`] then
				local spots = MechLayout.place(build)
				for _, id in { "JunkFrame", "JunkPlate" } do
					if MechLayout.overlaps(build, spots, id, MechLayout.spotFor(build, spots, id, parent, snap)) then
						continue
					end
					table.insert(build, { id = id, parent = parent, snap = snap })
					if #MechLayout.problems(build) == 0 then
						break
					end
					table.remove(build)
				end
			end
		end
		parent += 1
	end
	return build
end
