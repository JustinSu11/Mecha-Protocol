--!strict
-- How often a mech's moving parts are redrawn, by how far it is from the camera. Distant mechs need less.
local Detail = {}

-- Each step covers mechs up to `distance` studs away. `every` is in seconds, and 0 means every frame.
-- A pilot's own mech sits 140 to 320 studs away, so it always gets every frame.
local STEPS = {
	{ distance = 400, every = 0 },
	{ distance = 800, every = 1 / 20 },
	{ distance = 1500, every = 1 / 10 },
}

-- Returns nothing for a mech too far away to animate at all.
function Detail.interval(distance: number): number?
	for _, step in STEPS do
		if distance < step.distance then
			return step.every
		end
	end
	return nil
end

return Detail
