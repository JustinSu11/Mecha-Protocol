--!strict
-- Puts a mech back when its pilot's device moves it faster than its parts allow, or out of the dome over the arena or the yard.
local RunService = game:GetService("RunService")
local Boost = require(game:GetService("ReplicatedStorage").Shared.Boost)
local Flight = require(game:GetService("ReplicatedStorage").Shared.Flight)
local MechDrive = require(game:GetService("ReplicatedStorage").Shared.MechDrive)
local Dome = require(script.Parent.Dome)
local RamSpeed = require(script.Parent.RamSpeed)
local SpeedLimit = require(script.Parent.SpeedLimit)

local MoveGuard = {}

-- `carried` is how fast the mech may still be going, `slowing` for how many seconds its parts have given less than that,
-- `low` the lowest it has been since it could last drive, and `stood` where it last stood on the ground.
type Watch = {
	allowance: SpeedLimit.Allowance,
	good: CFrame,
	sinceCheck: number,
	meter: Boost.Meter,
	carried: number,
	slowing: number,
	low: number,
	stood: CFrame,
}

local CHECK_EVERY = 0.25
-- How long a pilot's device takes to hear that parts are gone and to show the server that it slows down, in seconds.
local LAG = 0.75
-- The longest a mech keeps its speed for being in the air without falling, in seconds. It bounds what a cheating device
-- that hovers gets.
local MOST_AIR = 4
-- One that comes down at least this fast, in studs per second, is falling, and keeps its speed until it lands. From the
-- highest it can fly that takes more than twice as long.
local FALLING = Flight.MAX_FALL / 2
-- A mech that can't drive still gets moved a little, such as when it is knocked over, in studs per second.
local CREEP = 4
-- How far a mech can get over the highest place it can fly before it is put back, in studs. Lag and a ram can do that.
local OVER_CEILING = 100
-- A mech this close to one that can't drive can be what moves it, in studs.
local SHOVE_REACH = 40

local watched: { [Model]: Watch } = {}

-- How fast a mech's own parts take it, flat: its movement parts, on the ground or flying, and what its thrusters add.
local function speeds(mech: Model): (number, number)
	local walk, skate, push = mech:GetAttribute("Speed"), mech:GetAttribute("SkateSpeed"), mech:GetAttribute("Push")
	local air = mech:GetAttribute("AirSpeed")
	-- A mech that stops skating or lands keeps going for a moment, so the fastest always counts.
	local top = math.max(
		if typeof(walk) == "number" then walk else 0,
		if typeof(skate) == "number" then skate else 0,
		if typeof(air) == "number" then air else 0
	)
	-- Pilots can fire their thrusters at any time.
	return top, if typeof(push) == "Vector3" then push.Magnitude else 0
end

-- The fastest that a mech right next to this one could push it.
local function shoveSpeed(mech: Model): number
	local frame, size = mech:GetBoundingBox()
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local fastest = 0
	for _, part in workspace:GetPartBoundsInBox(frame, size + Vector3.one * 2 * SHOVE_REACH, params) do
		local other = part.Parent
		if other and other:IsA("Model") and typeof(other:GetAttribute("Speed")) == "number" then
			local top, boost = speeds(other)
			fastest = math.max(fastest, top * Boost.SPEED + boost)
		end
	end
	return fastest
end

-- A mech doesn't stop the moment its parts give less speed. It brakes on the ground and keeps its speed in the air,
-- so the speed it had still counts and fades as fast as the mech can lose it.
local function carry(mech: Model, root: BasePart, watch: Watch, now: number, falling: boolean)
	if now >= watch.carried then
		watch.carried, watch.slowing = now, 0
		return
	end
	watch.slowing += watch.sinceCheck
	if watch.slowing > LAG and (watch.slowing > MOST_AIR and not falling or MechDrive.grounded(mech, root)) then
		-- A boost counts on top of what it carries, so that fades this much slower, or it would outrun the brakes.
		local fade = MechDrive.braking(mech) / Boost.SPEED
		watch.carried = math.max(now, watch.carried - fade * watch.sinceCheck)
	end
end

RunService.Heartbeat:Connect(function(seconds)
	for mech, watch in watched do
		if not mech.Parent then
			watched[mech] = nil
			MechDrive.forget(mech)
			continue
		end
		watch.sinceCheck += seconds
		local root = mech.PrimaryPart
		if watch.sinceCheck < CHECK_EVERY or not root or typeof(mech:GetAttribute("Speed")) ~= "number" then
			continue
		end
		local topSpeed, boost = speeds(mech)
		local moved = root.Position - watch.good.Position
		local flat = Vector3.new(moved.X, 0, moved.Z).Magnitude
		local inMatch = mech:GetAttribute("InMatch") == true
		local ceiling, height = Dome.ceiling(), mech:GetAttribute("Height")
		local feet = root.Position.Y - (if typeof(height) == "number" then height else 0)
		local isLow = not inMatch or not ceiling or feet <= ceiling + OVER_CEILING
		local inside = isLow and Dome.holds(root.Position, inMatch)
		local stuck = topSpeed + boost == 0
		if stuck and flat > 1 then
			local shove = shoveSpeed(mech)
			if shove > watch.carried then
				watch.carried, watch.slowing = shove, 0
			end
		end
		local falling = -moved.Y >= FALLING * watch.sinceCheck
		carry(mech, root, watch, topSpeed + boost, falling)
		-- Any mech may boost, until its meter runs out.
		local walk = math.max(topSpeed, watch.carried - boost)
		local fastest = Boost.allowed(watch.meter, watch.sinceCheck, flat / watch.sinceCheck, walk, boost)
		-- Nothing slows one that falls, also if it boosted when its parts broke and its meter has run out since.
		if falling and watch.slowing > 0 then
			fastest = math.max(fastest, watch.carried * Boost.SPEED)
		end
		local travelled = flat
		if stuck then
			fastest = math.max(fastest, CREEP)
			-- It can slide down a steep side, about as far along as down. Only ground it hasn't been down counts.
			local fallen = math.clamp(watch.low - root.Position.Y, 0, Flight.MAX_FALL * watch.sinceCheck)
			travelled = math.max(0, flat - fallen)
		end
		if inside and SpeedLimit.allows(watch.allowance, travelled, moved.Y, watch.sinceCheck, fastest) then
			watch.good = root.CFrame
			watch.low = if stuck then math.min(watch.low, root.Position.Y) else root.Position.Y
			if MechDrive.grounded(mech, root) then
				watch.stood = root.CFrame
			end
		else
			if Dome.isUnder(root.Position, inMatch) then
				-- Every place it was at lately is on the way down, so it goes back up to the ground.
				watch.good = watch.stood
			end
			mech:PivotTo(watch.good)
			root.AssemblyLinearVelocity = Vector3.zero
			-- What was refused is no speed to hit anyone with.
			RamSpeed.forget(mech)
		end
		watch.sinceCheck = 0
	end
end)

-- Call before the server moves a mech itself, such as on a lift.
function MoveGuard.pause(mech: Model)
	watched[mech] = nil
end

-- Call once the mech is in the world and its pilot can move it.
-- Call it again after the server moves the mech itself.
function MoveGuard.watch(mech: Model)
	RamSpeed.moved(mech)
	-- The meter and the speed it carries stay when the server moves the mech, such as on a blink.
	local before = watched[mech]
	local good = mech:GetPivot()
	watched[mech] = {
		allowance = SpeedLimit.new(),
		good = good,
		sinceCheck = 0,
		meter = if before then before.meter else Boost.new(),
		carried = if before then before.carried else 0,
		slowing = if before then before.slowing else 0,
		low = good.Position.Y,
		stood = good,
	}
end

return MoveGuard
