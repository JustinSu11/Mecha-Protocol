--!strict
-- Studio only. Every player drives a starter mech in the arena, with extra mechs walking in circles to add load.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local LoadTestBuild = require(ReplicatedStorage.Shared.LoadTestBuild)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local StarterKit = require(ReplicatedStorage.Shared.StarterKit)
local MechAssembly = require(script.Parent.MechAssembly)

local MechTest = {}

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
			local mech = MechAssembly.create(StarterKit.build, nextGround())
			mech.Name = tostring(player.UserId)
			mech.Parent = folder
			local root = mech.PrimaryPart
			assert(root, "The mech has no root")
			root:SetNetworkOwner(player)
			player.ReplicationFocus = root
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

	local walkers: { Model } = {}
	for index = 1, extras do
		local mech = MechAssembly.create(LoadTestBuild(), nextGround())
		mech.Name = `Extra{index}`
		mech.Parent = folder
		local root = mech.PrimaryPart
		assert(root, "The mech has no root")
		root:SetNetworkOwner(nil)
		table.insert(walkers, mech)
	end
	RunService.PreSimulation:Connect(function()
		local angle = os.clock() / 4
		local direction = Vector3.new(math.cos(angle), 0, math.sin(angle))
		for _, mech in walkers do
			MechDrive.step(mech, direction)
		end
	end)
end

return MechTest
