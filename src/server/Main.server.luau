--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
print(`{GameConfig.GameName} server started`)

local yard = workspace:FindFirstChild("SoloYard")
if yard and yard:IsA("Model") and yard:FindFirstChild("SpawnPoints") then
	local rotation = require(script.Parent.ArenaRotation)
	rotation.prepareBreak(yard)

	-- Studio-only lift walkthrough until the match controller supplies ready squads.
	if game:GetService("RunService"):IsStudio() and workspace:FindFirstChild("WalkthroughStart") then
		local launch = require(script.Parent.ArenaLaunch)
		local lock = yard:FindFirstChild("Airlock01", true)
		assert(lock and lock:IsA("Model"), "Missing test airlock")
		local platform = lock:FindFirstChild("Platform")
		assert(platform and platform:IsA("BasePart"), "Missing test platform")
		local handle = Instance.new("Attachment")
		handle.Name = "PreviewControl"
		handle.Position = Vector3.new(0, 9, 0)
		handle.Parent = platform
		local prompt = Instance.new("ProximityPrompt")
		prompt.ObjectText = "Airlock 01"
		prompt.ActionText = "Test arena lift"
		prompt.MaxActivationDistance = 18
		prompt.RequiresLineOfSight = false
		prompt.Parent = handle
		prompt.Triggered:Connect(function(player)
			local character = player.Character
			if not prompt.Enabled or not character or not character.PrimaryPart then
				return
			end
			if (character:GetPivot().Position - platform.Position).Magnitude > 20 then
				return
			end
			prompt.Enabled = false
			local success, message = pcall(function()
				if yard:GetAttribute("LiftState") == "Raised" then
					if #game:GetService("Players"):GetPlayers() > 1 then
						return
					end
					rotation.prepareBreak(yard)
				end
				launch.launch(yard, { { airlock = lock, riders = { { model = character, player = player } } } })
			end)
			if not success then
				warn("Studio lift preview failed", message)
			end
			prompt.Enabled = true
		end)
	end
end
