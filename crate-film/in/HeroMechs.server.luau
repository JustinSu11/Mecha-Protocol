--!nonstrict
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


if not RunService:IsStudio() then
	return
end

local folder = workspace:WaitForChild("Mechs")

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

	-- Open, flat spots, found by hand.
	local spots = { Hero1 = Vector3.new(-360, 56, -2040), Hero2 = Vector3.new(0, 56, -2040), Hero3 = Vector3.new(1080, 114, -1740) }
	local ground = CFrame.new(spots[name])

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
