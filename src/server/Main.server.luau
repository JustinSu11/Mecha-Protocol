local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage.Shared.GameConfig)

print(`{GameConfig.GameName} server started`)

local yard = workspace:FindFirstChild("SoloYard")
if yard and yard:IsA("Model") and yard:GetAttribute("SlotSize") ~= nil then
	local rotation = require(script.Parent.ArenaRotation)
	rotation.prepareBreak(yard)

	-- The map gets its spawn points in Studio. Until then, only the old walkthrough works.
	local launch = require(script.Parent.Launch)
	local hasSpawnPoints = yard:FindFirstChild("SpawnPoints") ~= nil
	if hasSpawnPoints then
		launch.stow(yard)
	end

	-- The Studio walkthrough can enter the yard before a match controller exists.
	if game:GetService("RunService"):IsStudio() and workspace:FindFirstChild("WalkthroughStart") then
		local entry = yard:FindFirstChild("Airlock01", true)
		if entry and hasSpawnPoints then
			-- Standing on the first airlock's platform launches a one-person squad.
			while task.wait(1) do
				local player = game:GetService("Players"):GetPlayers()[1]
				local character = player and player.Character
				if character and character.PrimaryPart and launch.isAboard(entry, character:GetPivot().Position) then
					launch.run(yard, { { airlock = entry, mechs = { character }, players = { player } } })
				end
			end
		else
			local gate = entry and entry:FindFirstChild("Forcefield")
			assert(gate and gate:IsA("BasePart"), "Missing walkthrough gate")
			gate.CanCollide = false
			gate.CanTouch = false
			gate.CanQuery = false
			gate.Transparency = 1
		end
	end
end
