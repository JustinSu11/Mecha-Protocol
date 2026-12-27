--!strict
-- The small things that people left in the arena, such as houses, buses and cranes, and what a mech does to them. The mechs
-- are the giants: a foot stamps a house flat and knocks a crane over. Looks only. Nothing collides with these things, so
-- every player's device decides for itself what lies flat.
local SmallThings = {}

-- `at` is the middle of the ground under it. `scale` stretches it along its own sides.
export type Thing = { piece: string, paint: string, at: CFrame, scale: Vector3 }
-- How models/map/wrecks.py writes one: `at` is its place and the nine numbers of its turn.
export type Entry = { piece: string, paint: string, at: { number }, scale: { number }? }

-- A thing that was stamped flat is this much of its height, and a little wider.
local FLAT, SPREAD = 0.13, 1.12
-- A thing that falls over stops this far from upright, because its own width holds it up a little.
local LIES = math.rad(84)
-- Seconds that both take.
SmallThings.STAMP_TIME, SmallThings.FALL_TIME = 0.16, 0.9
-- What already leans more than this, or lies this flat, stays as it is.
local LEANS, LOW = math.cos(math.rad(30)), 0.5
-- Of a mech's length and width, this much comes down on the ground. The rest hangs over it.
local TREADS = 0.8
-- The arena is cut into squares of this many studs, so that a mech only looks at what is near.
local CELL = 100

-- A thing of a wreck that stands at `frame`.
function SmallThings.read(entry: Entry, frame: CFrame): Thing
	local at, scale = entry.at, entry.scale
	local x, y, z = at[1], at[2], at[3]
	local here = CFrame.new(x, y, z, at[4], at[5], at[6], at[7], at[8], at[9], at[10], at[11], at[12])
	return {
		piece = entry.piece,
		paint = entry.paint,
		at = frame * here,
		scale = if scale then Vector3.new(scale[1], scale[2], scale[3]) else Vector3.one,
	}
end

-- Whether a mech can still break it: it stands upright and nobody stamped on it yet. What has the print of a foot in it from the
-- start (props.py ends its name with "_crushed") stays as it is, or its folds would become a flat sticker.
function SmallThings.stands(thing: Thing): boolean
	return thing.at.UpVector.Y > LEANS and thing.scale.Y > LOW and not thing.piece:find("_crushed$")
end

function SmallThings.cell(position: Vector3): Vector3
	return Vector3.new(position.X // CELL, 0, position.Z // CELL)
end

-- Every square that a mech with this frame and size touches.
function SmallThings.cells(mech: CFrame, size: Vector3): { Vector3 }
	local far = math.max(size.X, size.Z) / 2
	local low = SmallThings.cell(mech.Position - Vector3.new(far, 0, far))
	local high = SmallThings.cell(mech.Position + Vector3.new(far, 0, far))
	local found = {}
	for x = low.X, high.X do
		for z = low.Z, high.Z do
			table.insert(found, Vector3.new(x, 0, z))
		end
	end
	return found
end

-- Whether a mech is on it. `mech` is the frame of the middle of the mech, `size` its size, and `bottom` the height of its
-- soles. `tall` is how high the thing is. A mech that flies over it leaves it alone.
function SmallThings.isUnder(thing: Thing, tall: number, mech: CFrame, size: Vector3, bottom: number): boolean
	local ground = thing.at.Position.Y
	if bottom > ground + tall or bottom + size.Y < ground then
		return false
	end
	local from = mech:PointToObjectSpace(Vector3.new(thing.at.Position.X, mech.Position.Y, thing.at.Position.Z))
	return math.abs(from.X) < size.X / 2 * TREADS and math.abs(from.Z) < size.Z / 2 * TREADS
end

-- Where a thing is and how it is stretched once `share` of its end is over, from 0 to 1. A thin tower `falls` away from the
-- mech, which stands at `mech`. Everything else is stamped into the ground.
function SmallThings.broken(thing: Thing, falls: boolean, mech: Vector3, share: number): (CFrame, Vector3)
	if not falls then
		local wide = 1 + (SPREAD - 1) * share
		return thing.at, thing.scale * Vector3.new(wide, 1 + (FLAT - 1) * share, wide)
	end
	local away = (thing.at.Position - mech) * Vector3.new(1, 0, 1)
	away = if away.Magnitude > 0.1 then away.Unit else Vector3.xAxis
	-- It starts slowly and hits the ground fast.
	local turn = CFrame.fromAxisAngle(away:Cross(-Vector3.yAxis), LIES * share * share)
	return CFrame.new(thing.at.Position) * turn * thing.at.Rotation, thing.scale
end

return SmallThings
