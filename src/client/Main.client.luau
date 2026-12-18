local ReplicatedStorage = game:GetService("ReplicatedStorage")

local GameConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameConfig"))

print(`{GameConfig.GameName} client started`)

-- Each one waits for something the server may never make, so they can't wait for each other.
task.spawn(require(script.Parent:WaitForChild("Hud")).start)
task.spawn(require(script.Parent:WaitForChild("Builder")).start)
task.spawn(require(script.Parent:WaitForChild("Pilot")).start)
task.spawn(require(script.Parent:WaitForChild("Trigger")).start)
task.spawn(require(script.Parent:WaitForChild("Walk")).start)
task.spawn(require(script.Parent:WaitForChild("Turrets")).start)
task.spawn(require(script.Parent:WaitForChild("Outlines")).start)
task.spawn(require(script.Parent:WaitForChild("Cloaks")).start)
task.spawn(require(script.Parent:WaitForChild("Crosshair")).start)
task.spawn(require(script.Parent:WaitForChild("Spectator")).start)
task.spawn(require(script.Parent:WaitForChild("CrateScreen")).start)
task.spawn(require(script.Parent:WaitForChild("AchievementScreen")).start)
task.spawn(require(script.Parent:WaitForChild("FuseScreen")).start)
task.spawn(require(script.Parent:WaitForChild("StoreScreen")).start)
task.spawn(require(script.Parent:WaitForChild("MarketScreen")).start)
task.spawn(require(script.Parent:WaitForChild("TravelScreen")).start)
task.spawn(require(script.Parent:WaitForChild("Tablet")).start)
