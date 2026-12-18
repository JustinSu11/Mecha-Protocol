local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage.Shared.GameConfig)

print(`{GameConfig.GameName} server started`)

local yard = workspace:FindFirstChild("SoloYard")
if yard and yard:IsA("Model") and yard:GetAttribute("SlotSize") ~= nil then
	local rotation = require(script.Parent.ArenaRotation)
	rotation.prepareBreak(yard)

	-- The Studio walkthrough can enter the yard before a match controller exists.
	if game:GetService("RunService"):IsStudio() and workspace:FindFirstChild("WalkthroughStart") then
		local entry = yard:FindFirstChild("Airlock01", true)
		local gate = entry and entry:FindFirstChild("Forcefield")
		assert(gate and gate:IsA("BasePart"), "Missing walkthrough gate")
		gate.CanCollide = false
		gate.CanTouch = false
		gate.CanQuery = false
		gate.Transparency = 1
	end
end
