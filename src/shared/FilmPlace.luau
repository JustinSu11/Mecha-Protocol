--!strict
-- Where the film of a crate plays: in the yard, straight out from the player's own bay, so they watch it land in front of
-- their own gate.
local FilmPlace = {}

-- The hangar's 32 bays stand in a ring around the yard. The degrees between two of them.
local STEP = 360 / 32
-- Between two gates stands a guard tower or a mast with floodlights, in turn. The film's own light of the mast is on the
-- left of the gate, which fits every second bay, counted from the one at 0 degrees.
local FIRST, EVERY = 1, 2
-- How far from the middle of the yard the crate lands, in studs. The gates are 560 studs behind it.
local FAR = 2642

-- `middle` is the middle of the yard on its floor, and `dock` any spot at the player's dock. The result looks toward the
-- middle of the yard, so its back is toward the gate: the player's own, or the one beside it.
function FilmPlace.landing(middle: Vector3, dock: Vector3): CFrame
	local away = dock - middle
	local own = math.deg(math.atan2(away.X, away.Z)) / STEP
	local bay = math.round((own - FIRST) / EVERY) * EVERY + FIRST
	return CFrame.new(middle) * CFrame.Angles(0, math.rad(bay * STEP), 0) * CFrame.new(0, 0, FAR)
end

-- The number over the gate that a crate lands at, for the result of `landing`.
function FilmPlace.number(place: CFrame): number
	local away = -place.LookVector
	return math.round(math.deg(math.atan2(away.X, away.Z)) / STEP) % 32 + 1
end

return FilmPlace
