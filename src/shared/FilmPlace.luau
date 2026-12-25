--!strict
-- Where the film of a crate plays: in the yard, straight out from the player's own bay, so they watch it land in front of
-- their own gate.
local FilmPlace = {}

-- The hangar's 32 bays stand in a ring around the yard. The degrees between two of them.
local STEP = 360 / 32
-- How far from the middle of the yard the crate lands, in studs. The gates are 560 studs behind it.
local FAR = 2642

-- `middle` is the middle of the yard on its floor, and `dock` any spot at the player's dock. The result looks toward the
-- middle of the yard, so its back is toward the gate.
function FilmPlace.landing(middle: Vector3, dock: Vector3): CFrame
	local away = dock - middle
	local angle = math.rad(math.round(math.deg(math.atan2(away.X, away.Z)) / STEP) * STEP)
	return CFrame.new(middle) * CFrame.Angles(0, angle, 0) * CFrame.new(0, 0, FAR)
end

return FilmPlace
