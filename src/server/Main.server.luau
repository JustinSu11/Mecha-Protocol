--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
print(`{GameConfig.GameName} server started`)

local yard = workspace:FindFirstChild("SoloYard")
if yard and yard:IsA("Model") and yard:FindFirstChild("SpawnPoints") then
	-- One squad is enough in Studio, so a person can playtest alone.
	local isStudio = game:GetService("RunService"):IsStudio()
	require(script.Parent.Match).run(yard, if isStudio then 1 else GameConfig.SoloMinReadySquads)
end
