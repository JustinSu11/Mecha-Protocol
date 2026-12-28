--!strict
-- How often a mech's moving parts are redrawn, by how far it is from the camera. Distant mechs need less.
local Detail = {}

-- Each step covers mechs up to `distance` studs away. `every` is in seconds, and 0 means every frame.
-- A pilot's own mech sits 140 to 320 studs away, or looks that far when it is bigger, so it always gets every frame.
local STEPS = {
	{ distance = 400, every = 0 },
	{ distance = 800, every = 1 / 20 },
	{ distance = 1500, every = 1 / 10 },
}

-- A big map piece turns into its lighter version from `FAR_FROM` studs away, and back within `NEAR_WITHIN`. The gap
-- keeps it from flickering for someone who stands right at the edge.
local FAR_FROM, NEAR_WITHIN = 500, 450

-- A grade effect is full up to `WAKE_FULL` studs away and light up to `WAKE_LIGHT`. One that already shows stays for
-- `WAKE_STAYS` studs more, so it doesn't restart over and over for a mech right at the edge.
local WAKE_FULL, WAKE_LIGHT, WAKE_STAYS = 400, 800, 30
-- The effects are made for a block this high, in studs from its middle to its top.
local WAKE_HALF_HEIGHT = 6.5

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
-- motion, and `shown` is what the mech shows now.
function Detail.wake(distance: number, isPhone: boolean, isStill: boolean, shown: string?): string?
	local full = if shown == "Full" then WAKE_FULL + WAKE_STAYS else WAKE_FULL
	local light = if shown then WAKE_LIGHT + WAKE_STAYS else WAKE_LIGHT
	if isStill or distance >= light then
		return nil
	end
	return if isPhone or distance >= full then "Light" else "Full"
end

-- How far up a block its grade effect moves, in studs, so it isn't hidden inside a tall one.
function Detail.wakeLift(height: number): number
	return math.max(0, height / 2 - WAKE_HALF_HEIGHT)
end

return Detail
