--!strict
-- How fast a mech may count as moving when it hits another. A player's device says how fast its mech moves and spins,
-- and a cheating one can say anything. So a mech is never faster than the server itself saw it move a moment ago.
local RamSpeed = {}

type Seen = { time: number, place: CFrame }
type History = { seen: { Seen }, moved: boolean }

-- How far back it looks, and the shortest time that tells a speed, in seconds. A device's positions arrive in steps, so
-- two samples close together can show no movement at all, or twice as much.
local LOOKS_BACK = 0.5
local SHORTEST = 0.1
-- Room for lag and for a mech that is speeding up. A mech that stands still gets only the spare, which is too slow to
-- hurt anyone, also 100 studs out on a spinning one.
local ROOM = 1.25
local SPARE_SPEED = 12
local SPARE_SPIN = 0.05

local histories: { [Model]: History } = {}

-- Call once for every physics step with where the mech is.
function RamSpeed.record(mech: Model, place: CFrame, now: number)
	local history = histories[mech] or { seen = {}, moved = false }
	histories[mech] = history
	local seen = history.seen
	local last = seen[#seen]
	if history.moved and last then
		-- The server moved it. The older places move along, so the jump is no speed and the speed it had stays.
		local jump = place * last.place:Inverse()
		for _, sample in seen do
			sample.place = jump * sample.place
		end
	end
	history.moved = false
	table.insert(seen, { time = now, place = place })
	-- The one before stays even after a long hitch, so there is always something to compare with.
	while #seen > 2 and now - seen[1].time > LOOKS_BACK do
		table.remove(seen, 1)
	end
end

-- Call when the server has just moved the mech itself.
function RamSpeed.moved(mech: Model)
	local history = histories[mech]
	if history then
		history.moved = true
	end
end

-- Call when the mech is gone, or when the server didn't accept how it moved.
function RamSpeed.forget(mech: Model)
	histories[mech] = nil
end

-- The angle between two ways of facing.
local function turned(from: CFrame, to: CFrame): number
	local same = from.RightVector:Dot(to.RightVector)
		+ from.UpVector:Dot(to.UpVector)
		+ from.LookVector:Dot(to.LookVector)
	return math.acos(math.clamp((same - 1) / 2, -1, 1))
end

local function atMost(claimed: Vector3, most: number): Vector3
	return if claimed.Magnitude > most then claimed.Unit * most else claimed
end

-- What the device says the mech does, cut down to what the server saw.
function RamSpeed.limit(mech: Model, velocity: Vector3, spin: Vector3): (Vector3, Vector3)
	local history = histories[mech]
	local speed, turning = 0, 0
	local seen: { Seen } = if history then history.seen else {}
	local newest = seen[#seen]
	for _, sample in seen do
		local took = newest.time - sample.time
		if took >= SHORTEST then
			speed = math.max(speed, (newest.place.Position - sample.place.Position).Magnitude / took)
			turning = math.max(turning, turned(sample.place, newest.place) / took)
		end
	end
	return atMost(velocity, speed * ROOM + SPARE_SPEED), atMost(spin, turning * ROOM + SPARE_SPIN)
end

return RamSpeed
