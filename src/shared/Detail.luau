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

-- A big map piece turns into its lighter version from `FAR_FROM` studs away, and back within `NEAR_WITHIN`. The gap
-- keeps it from flickering for someone who stands right at the edge.
local FAR_FROM, NEAR_WITHIN = 500, 450

-- Returns nothing for a mech too far away to animate at all.
function Detail.interval(distance: number): number?
	for _, step in STEPS do
		if distance < step.distance then
			return step.every
		end
	end
	return nil
end

-- Whether a big map piece shows its lighter version. A piece can have its own two distances.
function Detail.isFar(distance: number, wasFar: boolean, farFrom: unknown, nearWithin: unknown): boolean
	local from = if type(farFrom) == "number" then farFrom else FAR_FROM
	local within = math.min(from, if type(nearWithin) == "number" then nearWithin else NEAR_WITHIN)
	return if wasFar then distance >= within else distance >= from
end

-- How much of a mech's grade effect to show: "Full", "Light" or nothing. `isStill` is for players who asked for less
-- motion.
function Detail.wake(distance: number, isPhone: boolean, isStill: boolean): string?
	if isStill or distance >= 800 then
		return nil
	end
	return if isPhone or distance >= 400 then "Light" else "Full"
end

return Detail
