--!strict
-- Studio only. Every player drives and fires their selected mech in the arena.
-- Extra mechs walk in circles as load and targets. The BotTest attribute on Workspace adds bots that fight back.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local LoadTestBuild = require(ReplicatedStorage.Shared.LoadTestBuild)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local BotBrain = require(script.Parent.BotBrain)
local BotBuilds = require(script.Parent.BotBuilds)
local Bots = require(script.Parent.Bots)
local Collisions = require(script.Parent.Collisions)
local Ability = require(script.Parent.Remotes.Ability)
local Fire = require(script.Parent.Remotes.Fire)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)
local MoveGuard = require(script.Parent.MoveGuard)
local PlayerData = require(script.Parent.PlayerData)
local Scavenging = require(script.Parent.Scavenging)
local Skate = require(script.Parent.Remotes.Skate)

local MechTest = {}

local RESPAWN_TIME = 3
-- There is no Scrap in the test arena, so bots bring some for repairs.
local BOT_SCRAP = 200

function MechTest.run(yard: Model, extras: number)
	local points = yard:FindFirstChild("SpawnPoints")
	assert(points, "Missing SoloYard.SpawnPoints")
	local grounds: { CFrame } = {}
	for _, point in points:GetChildren() do
		local platform = point:FindFirstChild("Platform")
		assert(platform and platform:IsA("BasePart"), `Missing Platform in {point.Name}`)
		table.insert(grounds, platform.CFrame * CFrame.new(0, platform.Size.Y / 2, 0))
	end

	local folder = Instance.new("Folder")
	folder.Name = "Mechs"
	folder.Parent = workspace
	local used = 0
	local function nextGround(): CFrame
		used += 1
		return grounds[(used - 1) % #grounds + 1]
	end

	local function start(player: Player)
		local function drive(character: Model)
			local old = folder:FindFirstChild(tostring(player.UserId))
			if old then
				old:Destroy()
			end
			-- The pilot stays behind while the mech fights.
			local body = character:WaitForChild("HumanoidRootPart", 10)
			if not body or not body:IsA("BasePart") then
				return
			end
			body.Anchored = true
			local save = PlayerData.wait(player)
			if not save or player.Character ~= character then
				return
			end
			local build = save.builds[save.selected]
			local mech = MechAssembly.create(build, nextGround())
			mech.Name = tostring(player.UserId)
			mech:SetAttribute("Armed", true)
			MechHealth.add(mech, build, function()
				task.wait(RESPAWN_TIME)
				if player.Parent and player.Character == character then
					drive(character)
				end
			end)
			Collisions.add(mech)
			mech.Parent = folder
			local root = mech.PrimaryPart
			assert(root, "The mech has no root")
			root:SetNetworkOwner(player)
			player.ReplicationFocus = root
			MoveGuard.watch(mech)
			mech:SetAttribute("Piloted", true)
		end
		player.CharacterAdded:Connect(drive)
		if player.Character then
			drive(player.Character)
		end
	end
	Players.PlayerAdded:Connect(start)
	for _, player in Players:GetPlayers() do
		task.spawn(start, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		local mech = folder:FindFirstChild(tostring(player.UserId))
		if mech then
			mech:Destroy()
		end
	end)

	local function mechOf(player: Player): Model?
		local mech = folder:FindFirstChild(tostring(player.UserId))
		return if mech and mech:IsA("Model") then mech else nil
	end
	Fire.start(mechOf)
	Ability.start(mechOf)
	Skate.start(mechOf)

	local function mechs(): { Model }
		local found: { Model } = {}
		for _, mech in folder:GetChildren() do
			if mech:IsA("Model") then
				table.insert(found, mech)
			end
		end
		return found
	end
	local function addBot(index: number, skill: BotBrain.Skill)
		local coat = BotBuilds.COATS[(index - 1) % #BotBuilds.COATS + 1]
		local build = BotBuilds.painted(BotBuilds.list[(index - 1) % #BotBuilds.list + 1], coat)
		local mech = MechAssembly.create(build, nextGround())
		mech.Name = `Bot{index}`
		mech:SetAttribute("Armed", true)
		MechHealth.add(mech, build, function()
			task.wait(RESPAWN_TIME)
			addBot(index, skill)
		end)
		Collisions.add(mech)
		mech.Parent = folder
		Scavenging.add(mech, BOT_SCRAP)
		Bots.add(mech, skill, mechs)
	end
	local wanted = workspace:GetAttribute("BotTest")
	local count = if typeof(wanted) == "number" then wanted else 0
	for index = 1, count do
		-- From the easiest to the hardest.
		addBot(index, BotBrain.skill(if count > 1 then (index - 1) / (count - 1) else 0))
	end

	if workspace:GetAttribute("CrowdBench") == true then
		require(script.Parent.CrowdBench).start(folder)
		return
	end
	local walkers: { Model } = {}
	local load = LoadTestBuild()
	for index = 1, extras do
		local mech = MechAssembly.create(load, nextGround())
		mech.Name = `Extra{index}`
		mech:SetAttribute("Armed", true)
		MechHealth.add(mech, load, function() end)
		Collisions.add(mech)
		mech.Parent = folder
		local root = mech.PrimaryPart
		assert(root, "The mech has no root")
		root:SetNetworkOwner(nil)
		table.insert(walkers, mech)
	end
	RunService.PreSimulation:Connect(function(seconds)
		local angle = os.clock() / 4
		local direction = Vector3.new(math.cos(angle), 0, math.sin(angle))
		for _, mech in walkers do
			MechDrive.step(mech, direction, seconds, false)
		end
	end)
end

return MechTest
