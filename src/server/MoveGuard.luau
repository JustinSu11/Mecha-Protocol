--!strict
-- Puts a mech back when its pilot's device moves it faster than its parts allow, or out of the arena's dome.
local RunService = game:GetService("RunService")
local Boost = require(game:GetService("ReplicatedStorage").Shared.Boost)
local Dome = require(script.Parent.Dome)
local RamSpeed = require(script.Parent.RamSpeed)
local SpeedLimit = require(script.Parent.SpeedLimit)

local MoveGuard = {}

type Watch = { allowance: SpeedLimit.Allowance, good: CFrame, sinceCheck: number, meter: Boost.Meter }

local CHECK_EVERY = 0.25

local watched: { [Model]: Watch } = {}

RunService.Heartbeat:Connect(function(seconds)
	for mech, watch in watched do
		if not mech.Parent then
			watched[mech] = nil
			continue
		end
		watch.sinceCheck += seconds
		local walk, skate, push = mech:GetAttribute("Speed"), mech:GetAttribute("SkateSpeed"), mech:GetAttribute("Push")
		local root = mech.PrimaryPart
		if watch.sinceCheck < CHECK_EVERY or not root or typeof(walk) ~= "number" then
			continue
		end
		-- A mech that stops skating keeps rolling for a moment, so the faster of the two always counts.
		local topSpeed = if typeof(skate) == "number" then math.max(walk, skate) else walk
		-- Pilots can fire their thrusters at any time.
		local boost = if typeof(push) == "Vector3" then push.Magnitude else 0
		local moved = root.Position - watch.good.Position
		local flat = Vector3.new(moved.X, 0, moved.Z).Magnitude
		local inside = mech:GetAttribute("InMatch") ~= true or Dome.holds(root.Position)
		-- Any mech may boost, until its meter runs out.
		local fastest = Boost.allowed(watch.meter, watch.sinceCheck, flat / watch.sinceCheck, topSpeed, boost)
		if inside and SpeedLimit.allows(watch.allowance, flat, moved.Y, watch.sinceCheck, fastest) then
			watch.good = root.CFrame
		else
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
	-- The meter carries over when the server moves the mech, such as on a lift.
	local before = watched[mech]
	watched[mech] = {
		allowance = SpeedLimit.new(),
		good = mech:GetPivot(),
		sinceCheck = 0,
		meter = if before then before.meter else Boost.new(),
	}
end

return MoveGuard
