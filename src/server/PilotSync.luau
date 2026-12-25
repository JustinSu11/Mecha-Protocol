--!strict
-- Publishes what each piloted mech is doing on its pilot's character, so every device can act it out in the rig.
-- People in the hangar often don't have the mech itself loaded. This never affects the fight.
local Players = game:GetService("Players")
local Weapons = require(script.Parent.Weapons)

local PilotSync = {}

-- Seconds between updates.
local TICK = 0.25

local function roundTo(value: number, step: number): number
	return math.round(value / step) * step
end

local function publish(character: Model, mech: Model?)
	local root = mech and mech.PrimaryPart
	if not mech or not root then
		character:SetAttribute("SyncSpeed", nil)
		character:SetAttribute("SyncAim", nil)
		character:SetAttribute("SyncPunches", nil)
		character:SetAttribute("SyncHits", nil)
		character:SetAttribute("SyncThrust", nil)
		character:SetAttribute("SyncSince", nil)
		return
	end
	-- Rounded, because only values that change are sent.
	local velocity = root.AssemblyLinearVelocity
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	character:SetAttribute("SyncSpeed", roundTo(speed, 5))
	-- When they plugged in, so devices only show them bracing into the rig right then.
	if character:GetAttribute("SyncSince") == nil then
		character:SetAttribute("SyncSince", workspace:GetServerTimeNow())
	end
	local target = Weapons.aimOf(mech)
	local aim: Vector3? = nil
	if target then
		local way = root.CFrame:PointToObjectSpace(target)
		if way.Magnitude > 1 then
			local unit = way.Unit
			aim = Vector3.new(roundTo(unit.X, 0.1), roundTo(unit.Y, 0.1), roundTo(unit.Z, 0.1))
		end
	end
	character:SetAttribute("SyncAim", aim)
	character:SetAttribute("SyncPunches", mech:GetAttribute("Punches"))
	character:SetAttribute("SyncHits", mech:GetAttribute("Hits"))
	-- They only lean into what pushes the mech ahead.
	local thrusting = mech:GetAttribute("Thrusting")
	character:SetAttribute("SyncThrust", (typeof(thrusting) == "Vector3" and thrusting.Z < 0) or nil)
end

-- A dead pilot keeps the last values, which tell devices that the rig killed them.
local function update(character: Model?, mech: Model?)
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if character and humanoid and humanoid.Health > 0 then
		publish(character, mech)
	end
end

-- `mechOf` says which mech a player is piloting, and `botPilots` which one each bot's pilot is.
function PilotSync.start(mechOf: (Player) -> Model?, botPilots: () -> { [Model]: Model })
	task.spawn(function()
		while true do
			task.wait(TICK)
			-- An error for one pilot is logged, or the rigs would stop moving for everybody.
			local function report(problem: unknown)
				warn(`Acting out a pilot failed: {debug.traceback(tostring(problem))}`)
			end
			for _, player in Players:GetPlayers() do
				xpcall(function()
					update(player.Character, mechOf(player))
				end, report)
			end
			for pilot, mech in botPilots() do
				xpcall(update, report, pilot, mech)
			end
		end
	end)
end

return PilotSync
