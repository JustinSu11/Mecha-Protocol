-- Test only, never in the repo's src. ServerScriptService.ArmsFps, in the local copy, with the Workspace attribute MechTest = 0.
-- Puts 32 mechs in the same spots three ways, twice: without arms, with two machine guns instead, and with two punching arms.
-- ArmsFps.client.luau measures each one and prints it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Server = game:GetService("ServerScriptService"):WaitForChild("Server")
local BotBuilds = require(Server.BotBuilds)
local Collisions = require(Server.Collisions)
local MechAssembly = require(Server.MechAssembly)
local MechHealth = require(Server.MechHealth)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local Parts = require(ReplicatedStorage.Shared.Parts)

local GRADES = { "Junk", "Salvage", "Street", "Riot", "Military", "Siege", "Warlord", "Colossus", "Cataclysm", "Extinction", "God", "Forbidden" }
-- The middle of the group: a flat, open place in the arena. Set it to the spot of the earlier runs.
local CENTER = workspace:GetAttribute("ArmsFpsCenter") or Vector3.new(0, 0, 0)
local APART, SETTLE, MEASURE = 160, 12, 20
local ORDER = { "none", "guns", "arms", "none", "guns", "arms" }

local folder = workspace:WaitForChild("Mechs")
local base
for _, build in BotBuilds.list do
	for _, placed in build do
		if placed.id == "JunkFist" then
			base = build
		end
	end
end
assert(base, "No bot has fists")

local function buildFor(index: number, way: string)
	local grade, build = GRADES[(index - 1) % #GRADES + 1], {}
	for _, placed in base do
		local job = string.sub(placed.id, 5)
		if job == "Fist" and way == "none" then
			continue
		end
		local copy = table.clone(placed)
		if job == "Fist" and way == "guns" then
			job = "MachineGun"
			copy.turn = if placed.face == 3 then 2 else nil
		end
		copy.id = if Parts.list[grade .. job] then grade .. job else "Junk" .. job
		table.insert(build, copy)
	end
	return build
end

local walkers = {}
RunService.PreSimulation:Connect(function(seconds)
	local angle = os.clock() / 4
	for _, mech in walkers do
		if mech.Parent then
			MechDrive.step(mech, Vector3.new(math.cos(angle), 0, math.sin(angle)), seconds, false)
		end
	end
end)
-- Every arm punches once a second, left and right in turns.
task.spawn(function()
	while true do
		for _, side in { 0, 1 } do
			for _, mech in walkers do
				local arms = {}
				for _, block in mech:GetChildren() do
					if Parts.jobs[block.Name] == "Fist" then
						table.insert(arms, block)
					end
				end
				if arms[side + 1] then
					arms[side + 1]:SetAttribute("PunchLands", workspace:GetServerTimeNow() + 0.3)
				end
			end
			task.wait(0.5)
		end
	end
end)

task.wait(15)
for run, way in ORDER do
	workspace:SetAttribute("ArmsFps", nil)
	for _, mech in walkers do
		mech:Destroy()
	end
	table.clear(walkers)
	task.wait(3)
	for index = 1, 32 do
		local at = CENTER + Vector3.new((index - 1) % 8 - 3.5, 0, (index - 1) // 8 - 1.5) * APART
		local down = workspace:Raycast(at + Vector3.yAxis * 600, -Vector3.yAxis * 2000)
		local mech = MechAssembly.create(buildFor(index, way), CFrame.new(if down then down.Position else at))
		mech.Name = `Fps{index}`
		mech:SetAttribute("Armed", true)
		MechHealth.add(mech, buildFor(index, way), function() end)
		Collisions.add(mech)
		mech.Parent = folder
		mech.PrimaryPart:SetNetworkOwner(nil)
		table.insert(walkers, mech)
	end
	task.wait(SETTLE)
	workspace:SetAttribute("ArmsFps", `{run} {way}`)
	task.wait(MEASURE)
	print(`ARMSFPS server {run} {way}: physics {math.round(workspace:GetRealPhysicsFPS())}, mechs {#walkers}`)
end
workspace:SetAttribute("ArmsFps", "done")
