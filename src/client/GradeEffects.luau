--!strict
-- Shows the effects of high grades on this player's device: a wake on each mech's best part, and a burst where shots
-- of the top grades land. The templates are in ReplicatedStorage.GradeEffects.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Detail = require(Shared:WaitForChild("Detail"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))

local GradeEffects = {}

local CHECK_EVERY = 0.25
-- All that is left of each effect on phones and for mechs further away.
local LIGHT_WAKE: { [string]: boolean } = { Ribbon = true, Halo = true }
local LIGHT_IMPACT: { [string]: boolean } = { Flash = true, Shock = true }
local IMPACT_TIME = 0.8
local FADE_STEPS = 8
local FARTHEST_IMPACT = 1500
-- Fast guns would fill the screen otherwise.
local MOST_IMPACTS = 12

type Wake = { block: BasePart, strength: string, effect: Instance }

local wakes: { [Model]: Wake } = {}
local impacts = 0

local function template(folder: Instance, id: string, name: string): Instance?
	local grade = folder:FindFirstChild(Grades.names[Parts.list[id].grade])
	return grade and grade:FindFirstChild(name)
end

local function switch(item: Instance, on: boolean)
	if item:IsA("Beam") or item:IsA("Trail") or item:IsA("ParticleEmitter") then
		item.Enabled = on
	end
end

local function removeWake(mech: Model)
	local wake = wakes[mech]
	if not wake then
		return
	end
	wakes[mech] = nil
	-- This also removes the trails and particles that are still in the air.
	wake.effect:Destroy()
end

-- The part of the highest grade that has a wake. Out of equals, the one furthest from the middle, where it shows best.
local function bestBlock(folder: Instance, mech: Model, root: BasePart): BasePart?
	local best: BasePart? = nil
	local bestGrade, bestReach = 0, 0
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if not part or not block:IsA("BasePart") or part.grade < bestGrade then
			continue
		end
		local reach = root.CFrame:PointToObjectSpace(block.Position).Magnitude
		-- The small margin keeps two parts at the same distance from taking turns.
		if (part.grade > bestGrade or reach > bestReach + 0.1) and template(folder, block.Name, "Wake") then
			best, bestGrade, bestReach = block, part.grade, reach
		end
	end
	return best
end

-- How much of a wake a mech gets right now, or nothing for none at all.
local function strengthOf(mech: Model): string?
	local camera, root = workspace.CurrentCamera, mech.PrimaryPart
	if not camera or not root or not mech.Parent or mech:GetAttribute("Cloaked") == true then
		return nil
	end
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local distance = (root.Position - camera.CFrame.Position).Magnitude
	return Detail.wake(distance, isPhone, GuiService.ReducedMotionEnabled)
end

local function addWake(block: BasePart, source: Instance, strength: string): Wake
	local effect = source:Clone()
	effect.Parent = block
	for _, item in effect:GetChildren() do
		switch(item, strength == "Full" or LIGHT_WAKE[item.Name] == true)
	end
	return { block = block, strength = strength, effect = effect }
end

local function refreshWake(folder: Instance, mech: Model)
	local strength, root, wake = strengthOf(mech), mech.PrimaryPart, wakes[mech]
	local block = if strength and root then bestBlock(folder, mech, root) else nil
	if wake and wake.block == block and wake.strength == strength then
		return
	end
	removeWake(mech)
	local source = if block then template(folder, block.Name, "Wake") else nil
	if strength and block and source then
		wakes[mech] = addWake(block, source, strength)
	end
end

local function burst(source: Instance, position: Vector3, normal: Vector3)
	local effect = source:Clone()
	if not effect:IsA("Attachment") then
		return
	end
	local isLight = UserInputService.PreferredInput == Enum.PreferredInput.Touch or GuiService.ReducedMotionEnabled
	local up = if math.abs(normal.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	-- The effect points along its own +Z.
	effect.CFrame = CFrame.lookAlong(position, -normal, up)
	effect.Parent = workspace.Terrain
	impacts += 1
	local cracks: { Beam } = {}
	for _, item in effect:GetDescendants() do
		if isLight and not LIGHT_IMPACT[item.Name] then
			continue
		end
		local count = item:GetAttribute("Burst")
		if item:IsA("ParticleEmitter") and typeof(count) == "number" then
			item:Emit(count)
		elseif item:IsA("Beam") then
			item.Enabled = true
			table.insert(cracks, item)
		end
	end
	task.spawn(function()
		for step = 1, FADE_STEPS do
			task.wait(IMPACT_TIME / FADE_STEPS)
			for _, crack in cracks do
				crack.Transparency = NumberSequence.new(step / FADE_STEPS)
			end
		end
		effect:Destroy()
		impacts -= 1
	end)
end

local function showImpact(folder: Instance, shot: Barrel.Shot)
	local gun, camera = shot.gun, workspace.CurrentCamera
	local source = if gun and Parts.list[gun.Name] then template(folder, gun.Name, "Impact") else nil
	if not gun or not source or not camera or impacts >= MOST_IMPACTS then
		return
	end
	if (shot.to - camera.CFrame.Position).Magnitude > FARTHEST_IMPACT then
		return
	end
	-- The server only sends where the shot ended, so this finds the surface there. A shot into the sky finds nothing.
	local way = shot.to - gun.Position
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = if gun.Parent then { gun.Parent } else {}
	local hit = workspace:Raycast(shot.to - way.Unit * 5, way.Unit * 10, params)
	if hit then
		burst(source, hit.Position, hit.Normal)
	end
end

function GradeEffects.start()
	local folder = assert(ReplicatedStorage:WaitForChild("GradeEffects", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local function watch(mech: Instance)
		if not mech:IsA("Model") then
			return
		end
		local function refresh()
			refreshWake(folder, mech)
		end
		-- A cloak or a lost part can't wait for the next check.
		mech:GetAttributeChangedSignal("Cloaked"):Connect(refresh)
		mech.ChildRemoved:Connect(refresh)
	end
	mechs.ChildAdded:Connect(watch)
	mechs.ChildRemoved:Connect(function(mech)
		if mech:IsA("Model") then
			removeWake(mech)
		end
	end)
	for _, mech in mechs:GetChildren() do
		watch(mech)
	end
	task.spawn(function()
		local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
		if shown:IsA("UnreliableRemoteEvent") then
			shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
				for _, shot in shots do
					showImpact(folder, shot)
				end
			end)
		end
	end)
	while true do
		for _, mech in mechs:GetChildren() do
			if mech:IsA("Model") then
				refreshWake(folder, mech)
			end
		end
		task.wait(CHECK_EVERY)
	end
end

return GradeEffects
