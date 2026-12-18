local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))

print(`{GameConfig.GameName} client started`)

require(script.Parent:WaitForChild("Hud")).start()
