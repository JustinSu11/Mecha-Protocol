--!strict
-- Runs the bridge and the lift of every dock that has them. The server only says where they should be, as attributes on
-- the dock, and each player's device moves them (src/client/DockAccess.luau).
-- - The bridge closes in front of the mech's face while someone is on the upper walkway, and opens for a mech that has a
--   pilot, so it never stands in the way out.
-- - The lift goes where a player at one of its stops sends it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DockPlan = require(ReplicatedStorage.Shared.DockPlan)

local DockAccess = {}

-- Seconds between two looks at who is where.
local EVERY = 0.25
local NAMES = { "Hangar floor", "Lower walkway", "Middle walkway", "Upper walkway" }
local KEYS = {
	{ Enum.KeyCode.E, Enum.KeyCode.ButtonX },
	{ Enum.KeyCode.R, Enum.KeyCode.ButtonY },
	{ Enum.KeyCode.F, Enum.KeyCode.DPadUp },
}

type Button = { prompt: ProximityPrompt, stop: number, to: number }

local function startLift(model: Instance, stops: Instance)
	local at, moving = 1, false
	local buttons: { Button } = {}
	model:SetAttribute("LiftFrom", at)
	model:SetAttribute("LiftTo", at)
	model:SetAttribute("LiftSince", 0)

	local function show()
		for _, button in buttons do
			button.prompt.Enabled = not moving
			button.prompt.ObjectText = if button.stop == at then "Lift" else "Call the lift"
		end
	end
	local function send(to: number)
		if moving or to == at then
			return
		end
		moving = true
		show()
		model:SetAttribute("LiftFrom", at)
		model:SetAttribute("LiftTo", to)
		model:SetAttribute("LiftSince", workspace:GetServerTimeNow())
		task.delay(DockPlan.liftTime(at, to), function()
			at, moving = to, false
			show()
		end)
	end

	for stop = 1, #DockPlan.STOPS do
		local post = stops:FindFirstChild(tostring(stop))
		assert(post and post:IsA("BasePart"), `Missing LiftStops.{stop} in {model.Name}`)
		local index = 0
		for to = #DockPlan.STOPS, 1, -1 do
			if to == stop then
				continue
			end
			index += 1
			local prompt = Instance.new("ProximityPrompt")
			prompt.Name = "LiftPrompt"
			prompt.ActionText = NAMES[to]
			prompt.KeyboardKeyCode, prompt.GamepadKeyCode = KEYS[index][1], KEYS[index][2]
			prompt.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow
			prompt.UIOffset = Vector2.new(0, (index - 2) * 80)
			-- From the back wall of the shaft to someone in front of the gate.
			prompt.MaxActivationDistance = 26
			prompt.RequiresLineOfSight = false
			prompt.Parent = post
			-- A lift that is somewhere else comes first.
			prompt.Triggered:Connect(function()
				send(if at == stop then to else stop)
			end)
			table.insert(buttons, { prompt = prompt, stop = stop, to = to })
		end
	end
	show()
end

local function rootOf(character: Model?): BasePart?
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return if character and humanoid and humanoid.Health > 0 then character.PrimaryPart else nil
end

-- Whether the bridge of the dock at `ground` should be closed now.
local function isClosed(ground: CFrame, people: { Vector3 }, mechs: { Vector3 }): boolean
	for _, at in mechs do
		if DockPlan.isNear(ground:PointToObjectSpace(at)) then
			return false
		end
	end
	for _, at in people do
		if DockPlan.isUp(ground:PointToObjectSpace(at)) then
			return true
		end
	end
	return false
end

function DockAccess.start(yard: Model)
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("Docks")
	local docks: { [Instance]: CFrame } = {}
	for _, model in if folder then folder:GetChildren() else {} do
		local spot, stops = model:FindFirstChild("MechSpot"), model:FindFirstChild("LiftStops")
		-- A dock built for other walkways keeps its lift on the floor. An error here would stop the start of the whole server.
		if stops and #stops:GetChildren() ~= #DockPlan.STOPS then
			warn(`{model.Name} is from before the docks for the biggest mechs, so its lift and bridge don't move`)
			stops = nil
		end
		if spot and spot:IsA("BasePart") and stops then
			docks[model] = spot.CFrame
			model:SetAttribute("BridgeClosed", false)
			startLift(model, stops)
		end
	end
	if not next(docks) then
		return
	end
	task.spawn(function()
		while true do
			task.wait(EVERY)
			local people: { Vector3 }, piloted: { Vector3 } = {}, {}
			for _, player in Players:GetPlayers() do
				local root = rootOf(player.Character)
				if root then
					table.insert(people, root.Position)
				end
			end
			local mechs = workspace:FindFirstChild("Mechs")
			for _, mech in if mechs then mechs:GetChildren() else {} do
				if mech:IsA("Model") and mech:GetAttribute("Piloted") == true then
					table.insert(piloted, mech:GetPivot().Position)
				end
			end
			for model, ground in docks do
				local closed = isClosed(ground, people, piloted)
				if model:GetAttribute("BridgeClosed") ~= closed then
					model:SetAttribute("BridgeClosed", closed)
				end
			end
		end
	end)
end

return DockAccess
