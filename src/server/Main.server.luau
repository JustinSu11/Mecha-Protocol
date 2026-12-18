local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage.Shared.GameConfig)

print(`{GameConfig.GameName} server started`)

local yard = workspace:FindFirstChild("SoloYard")
if yard and yard:IsA("Model") and yard:GetAttribute("SlotSize") ~= nil then
	local isStudio = game:GetService("RunService"):IsStudio()
	if yard:FindFirstChild("SpawnPoints") then
		-- One squad is enough in Studio, so a person can playtest alone.
		require(script.Parent.Match).run(yard, if isStudio then 1 else GameConfig.SoloMinReadySquads)
	else
		-- The map has no spawn points yet, so there are no matches. Studio can still walk the yard.
		require(script.Parent.ArenaRotation).prepareBreak(yard)
		if isStudio and workspace:FindFirstChild("WalkthroughStart") then
			local entry = yard:FindFirstChild("Airlock01", true)
			local gate = entry and entry:FindFirstChild("Forcefield")
			assert(gate and gate:IsA("BasePart"), "Missing walkthrough gate")
			gate.CanCollide = false
			gate.CanTouch = false
			gate.CanQuery = false
			gate.Transparency = 1
		end
	end
end
