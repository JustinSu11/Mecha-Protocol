--!strict
-- Studio test only: stands the three cutscene mechs on free spawn grounds. Goes in ServerScriptService.Server,
-- with HeroBuilds next to it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local Collisions = require(script.Parent.Collisions)
local HeroBuilds = require(script.Parent.HeroBuilds)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)

-- A spawn ground with a mech this near, in studs, is taken.
local TAKEN = 130

if not RunService:IsStudio() then
	return
end

local yard = workspace:WaitForChild("SoloYard")
local points = yard:WaitForChild("SpawnPoints")
local folder = workspace:WaitForChild("Mechs")

local function isFree(ground: CFrame): boolean
	for _, mech in folder:GetChildren() do
		local root = if mech:IsA("Model") then mech.PrimaryPart else nil
		if root and ((root.Position - ground.Position) * Vector3.new(1, 0, 1)).Magnitude < TAKEN then
			return false
		end
	end
	return true
end

-- MechTest hands out the grounds from the first one on, so these come from the last one back.
local grounds: { CFrame } = {}
local all = points:GetChildren()
for index = #all, 1, -1 do
	local platform = all[index]:FindFirstChild("Platform")
	if platform and platform:IsA("BasePart") then
		table.insert(grounds, platform.CFrame * CFrame.new(0, platform.Size.Y / 2, 0))
	end
end

local mechs: { Model } = {}
local function add(name: string, build: BuildRules.Build)
	local owned: { [string]: number } = {}
	for _, placed in build do
		owned[placed.id] = (owned[placed.id] or 0) + 1
	end
	local problems = BuildRules.problems(build, owned)
	for _, problem in MechLayout.problems(build) do
		table.insert(problems, problem)
	end
	assert(#problems == 0, `{name}: {table.concat(problems, ", ")}`)

	local ground: CFrame? = nil
	for _, spot in grounds do
		if isFree(spot) then
			ground = spot
			break
		end
	end
	assert(ground, `No free spawn ground for {name}`)

	local mech = MechAssembly.create(build, ground)
	mech.Name = name
	mech:SetAttribute("Armed", true)
	MechHealth.add(mech, build, function() end)
	Collisions.add(mech)
	mech.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	mech.Parent = folder
	local root = mech.PrimaryPart
	assert(root, "The mech has no root")
	root:SetNetworkOwner(nil)
	table.insert(mechs, mech)
end

add("Hero1", HeroBuilds.Hero1)
add("Hero2", HeroBuilds.Hero2)
add("Hero3", HeroBuilds.Hero3)

-- They stand where they are until something else moves them.
RunService.PreSimulation:Connect(function(seconds)
	for _, mech in mechs do
		if mech.Parent == folder then
			MechDrive.step(mech, Vector3.zero, seconds, false)
		end
	end
end)
